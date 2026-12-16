"""The `run` pipeline: collect → dedupe → body → LLM → wiki (PRD §3, §4.5, §4.6)."""

from __future__ import annotations

import os
import time
from collections import defaultdict
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Callable

import httpx

from .config import OTHER_TOPIC_SLUG, Config
from .dedup import find_similar_title, normalize_url
from .extract import get_body
from .fetcher import FeedEntry, fetch_and_record, guid_key
from .llm import BudgetExceeded, LLMClient, LLMError, Processor, TokenBudget
from .store import DUPLICATE, FAILED, PENDING, SKIPPED, Article, Store
from .wiki import IndexInfo, write_wiki

LOCK_STALE_SECONDS = 3 * 60 * 60
MAX_ARTICLE_ATTEMPTS = 10  # an article that keeps failing eventually stops being retried automatically


class AlreadyRunning(RuntimeError):
    pass


class RunLock:
    """Exclusive lock file so two runs never overlap. A lock older than LOCK_STALE_SECONDS is taken over."""

    def __init__(self, path: Path):
        self.path = path
        self.held = False

    def __enter__(self) -> "RunLock":
        self.path.parent.mkdir(parents=True, exist_ok=True)
        for _ in range(2):
            try:
                fd = os.open(self.path, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            except FileExistsError:
                try:
                    age = time.time() - self.path.stat().st_mtime
                except FileNotFoundError:
                    continue
                if age < LOCK_STALE_SECONDS:
                    raise AlreadyRunning(f"다른 실행이 진행 중입니다 (잠금 파일: {self.path})")
                self.path.unlink(missing_ok=True)
                continue
            with os.fdopen(fd, "w") as fh:
                fh.write(f"{os.getpid()} {datetime.now(timezone.utc).isoformat()}\n")
            self.held = True
            return self
        raise AlreadyRunning(f"잠금을 얻지 못했습니다: {self.path}")

    def __exit__(self, *exc) -> None:
        if self.held:
            self.path.unlink(missing_ok=True)
            self.held = False


@dataclass
class RunReport:
    fetched: int = 0           # new canonical articles collected
    duplicates: int = 0
    skipped_old: int = 0
    processed: int = 0
    failed: int = 0
    deferred: int = 0
    body_fallbacks: int = 0
    feed_errors: dict[str, str] = field(default_factory=dict)
    inactive_feeds: list[str] = field(default_factory=list)
    topics_updated: list[str] = field(default_factory=list)
    topic_errors: dict[str, str] = field(default_factory=dict)
    budget_exhausted: bool = False
    input_tokens: int = 0
    output_tokens: int = 0

    def summary_line(self) -> str:
        return (f"수집 {self.fetched} · 중복 {self.duplicates} · 처리 {self.processed} · 실패 {self.failed} · "
                f"이월 {self.deferred} · 피드 오류 {len(self.feed_errors)} · 갱신 주제 {len(self.topics_updated)} · "
                f"토큰 {self.input_tokens:,}/{self.output_tokens:,}")


def _start_of_local_day(today: date) -> str:
    return datetime.combine(today, datetime.min.time()).astimezone().isoformat(timespec="seconds")


def _collect(cfg: Config, store: Store, client: httpx.Client, report: RunReport, now: datetime,
             sleep: Callable[[float], None]) -> None:
    recent_window = (now - timedelta(days=3)).isoformat(timespec="seconds")
    for feed in cfg.feeds:
        prior = store.get_feed(feed.url)
        first_time = prior is None or prior.last_success is None
        outcome = fetch_and_record(client, store, feed.url, feed.name, cfg.settings, sleep=sleep)
        if not outcome.ok:
            report.feed_errors[feed.url] = outcome.error or "unknown"
            continue
        lookback = (now - timedelta(days=cfg.settings.initial_lookback_days)).isoformat(timespec="seconds")
        for entry in outcome.entries:
            _ingest(cfg, store, client, feed.url, feed.name, entry, first_time, lookback, recent_window, report)


def _ingest(cfg: Config, store: Store, client: httpx.Client, feed_url: str, feed_name: str, entry: FeedEntry,
            first_time: bool, lookback: str, recent_window: str, report: RunReport) -> None:
    key = guid_key(feed_url, entry.guid)
    if store.has_guid(key):
        return
    norm = normalize_url(entry.url)
    article = Article(guid=key, url=entry.url, norm_url=norm, feed_url=feed_url, feed_name=feed_name,
                      title=entry.title, published=entry.published)
    if first_time and entry.published < lookback:
        article.status = SKIPPED
        store.insert_article(article)
        report.skipped_old += 1
        return
    canonical = store.find_by_norm_url(norm) or find_similar_title(entry.title, store.recent_articles(recent_window))
    if canonical is not None:
        article.status = DUPLICATE
        article.duplicate_of = canonical.duplicate_of or canonical.id
        store.insert_article(article)
        report.duplicates += 1
        return
    body = get_body(client, entry.url, entry.body, cfg.settings)
    if body.error:
        report.body_fallbacks += 1
    article.body = body.text
    store.insert_article(article)
    report.fetched += 1


def _process(cfg: Config, store: Store, processor: Processor, report: RunReport) -> dict[str, list[tuple[str, str]]]:
    queue = [a for a in store.articles_by_status(FAILED, PENDING) if a.attempts < MAX_ARTICLE_ATTEMPTS]
    limit = cfg.settings.max_articles_per_run
    report.deferred += max(0, len(queue) - limit)
    new_by_topic: dict[str, list[tuple[str, str]]] = defaultdict(list)
    for i, article in enumerate(queue[:limit]):
        try:
            result = processor.analyze_article(article.title, article.body, article.feed_name, cfg.topics)
        except BudgetExceeded:
            report.budget_exhausted = True
            report.deferred += len(queue[:limit]) - i
            break
        except LLMError as exc:
            store.mark_failed(article.id, str(exc))
            store.add_failure("llm", str(article.id), f"{article.title}: {exc}")
            report.failed += 1
            continue
        store.mark_processed(article.id, result.summary, result.keywords, result.topic)
        store.resolve_failures("llm", str(article.id))
        new_by_topic[result.topic].append((article.title, result.summary))
        report.processed += 1
    return new_by_topic


def _update_topics(cfg: Config, store: Store, processor: Processor, new_by_topic, today: date,
                   report: RunReport) -> None:
    for slug, items in new_by_topic.items():
        topic = cfg.topic_by_slug(slug)
        if topic is None:
            continue
        old_summary, old_trends, _ = store.get_topic_state(slug)
        try:
            summary, trends = processor.update_topic(topic, old_summary, old_trends, items)
        except BudgetExceeded:
            report.budget_exhausted = True
            report.topic_errors[slug] = "토큰 한도 초과"
            continue
        except LLMError as exc:
            report.topic_errors[slug] = str(exc)
            store.add_failure("topic", slug, str(exc))
            continue
        store.set_topic_state(slug, summary, trends, today.isoformat())
        store.resolve_failures("topic", slug)
        report.topics_updated.append(slug)


def index_info(cfg: Config, store: Store, today: date, updated: list[str], deferred: int = 0) -> IndexInfo:
    configured = {f.url for f in cfg.feeds}
    inactive = [f.url for f in store.list_feeds()
                if f.url in configured and f.consecutive_failures >= cfg.settings.inactive_after_failures]
    week_ago = _start_of_local_day(today - timedelta(days=7))
    other_recent = store.count_topic_since(OTHER_TOPIC_SLUG, week_ago)
    return IndexInfo(updated_today=updated, inactive_feeds=inactive, open_failures=len(store.open_failures()),
                     suggest_topics=other_recent >= cfg.settings.other_suggest_threshold, deferred=deferred)


def _write_log(cfg: Config, today: date, report: RunReport, status: str) -> None:
    cfg.logs_dir.mkdir(parents=True, exist_ok=True)
    lines = [f"[{datetime.now().isoformat(timespec='seconds')}] {status}: {report.summary_line()}"]
    lines += [f"  피드 오류 {url}: {err}" for url, err in report.feed_errors.items()]
    lines += [f"  비활성 의심: {url}" for url in report.inactive_feeds]
    lines += [f"  주제 갱신 실패 {slug}: {err}" for slug, err in report.topic_errors.items()]
    with open(cfg.logs_dir / f"run-{today.isoformat()}.log", "a", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")


def run_pipeline(
    cfg: Config,
    store: Store,
    client: httpx.Client,
    llm: LLMClient,
    *,
    fetch: bool = True,
    today: date | None = None,
    now: datetime | None = None,
    sleep: Callable[[float], None] = time.sleep,
) -> RunReport:
    """Run one full pass. With fetch=False only the retry queue / pending articles are processed."""
    now = now or datetime.now(timezone.utc)
    today = today or now.astimezone().date()
    report = RunReport()
    with RunLock(cfg.lock_path):
        run_id = store.start_run()
        budget = TokenBudget(cfg.settings.max_tokens_per_day, store.tokens_used_since(_start_of_local_day(today)))
        processor = Processor(llm, cfg.settings, budget)
        status = "error"
        try:
            if fetch:
                _collect(cfg, store, client, report, now, sleep)
            new_by_topic = _process(cfg, store, processor, report)
            _update_topics(cfg, store, processor, new_by_topic, today, report)
            info = index_info(cfg, store, today, report.topics_updated, report.deferred)
            report.inactive_feeds = info.inactive_feeds
            write_wiki(store, cfg, today, info)
            status = "partial" if (report.failed or report.feed_errors or report.topic_errors
                                   or report.budget_exhausted) else "ok"
        finally:
            report.input_tokens, report.output_tokens = budget.input_tokens, budget.output_tokens
            store.finish_run(run_id, status, fetched=report.fetched, processed=report.processed,
                             failed=report.failed, deferred=report.deferred, input_tokens=budget.input_tokens,
                             output_tokens=budget.output_tokens, note=report.summary_line())
            _write_log(cfg, today, report, status)
    return report
