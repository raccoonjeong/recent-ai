"""Markdown wiki rendering (PRD §4.2, §7). Pages are rendered entirely from the store."""

from __future__ import annotations

import os
import tempfile
from collections import defaultdict
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta
from pathlib import Path

from .config import OTHER_TOPIC_SLUG, Config, Topic
from .store import Article, Store


def atomic_write(path: Path, text: str) -> None:
    """Write via a temp file in the same directory, then replace, so a crash never leaves a half-written page."""
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=f".{path.name}.", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)
        os.replace(tmp, path)
    except BaseException:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise


def local_date(iso: str) -> date:
    dt = datetime.fromisoformat(iso)
    return dt.astimezone().date() if dt.tzinfo else dt.date()


def _esc(text: str) -> str:
    return text.replace("[", "\\[").replace("]", "\\]").replace("\n", " ")


def _entry(a: Article, dups: list[Article]) -> list[str]:
    lines = [f"- **[{_esc(a.title)}]({a.url})** — {_esc(a.feed_name)}"]
    for line in (a.summary or "").strip().splitlines():
        if line.strip():
            lines.append(f"  {line.strip()}")
    if dups:
        links = ", ".join(f"[{_esc(d.feed_name)}]({d.url})" for d in dups)
        lines.append(f"  (같은 소식을 다룬 다른 글: {links})")
    return lines


def _timeline(articles: list[Article], store: Store) -> list[str]:
    by_day: dict[date, list[Article]] = defaultdict(list)
    for a in articles:
        by_day[local_date(a.published)].append(a)
    out: list[str] = []
    for day in sorted(by_day, reverse=True):
        out += [f"### {day.isoformat()}", ""]
        for a in by_day[day]:
            out += _entry(a, store.duplicates_of(a.id))
        out.append("")
    return out


@dataclass
class TopicPages:
    main: str
    archives: dict[str, str] = field(default_factory=dict)  # "YYYY-MM" -> markdown


def render_topic(store: Store, topic: Topic, today: date, timeline_days: int) -> TopicPages:
    articles = store.topic_articles(topic.slug)
    summary, trends, updated_on = store.get_topic_state(topic.slug)
    cutoff = today - timedelta(days=timeline_days)
    recent = [a for a in articles if local_date(a.published) > cutoff]
    old_by_month: dict[str, list[Article]] = defaultdict(list)
    for a in articles:
        if local_date(a.published) <= cutoff:
            old_by_month[local_date(a.published).strftime("%Y-%m")].append(a)

    lines = [f"# {topic.name}", "",
             f"> 마지막 갱신: {updated_on or today.isoformat()} · 누적 글 {len(articles)}개", ""]
    if topic.description:
        lines += [f"_{topic.description}_", ""]
    lines += ["## 현재 요약", "", summary or "_아직 요약이 없습니다._", "", "## 주요 흐름", ""]
    lines += [f"- {t}" for t in trends] or ["_아직 없습니다._"]
    lines += ["", "## 타임라인", ""]
    lines += _timeline(recent, store) or [f"_최근 {timeline_days}일 동안 새 소식이 없습니다._", ""]
    if old_by_month:
        lines += ["## 아카이브", ""]
        lines += [f"- [{m}](../archive/{topic.slug}/{m}.md)" for m in sorted(old_by_month, reverse=True)]
        lines.append("")

    archives = {}
    for month, items in old_by_month.items():
        body = [f"# {topic.name} — {month} 아카이브", "", f"[← {topic.name}](../../topics/{topic.slug}.md)", ""]
        archives[month] = "\n".join(body + _timeline(items, store)).rstrip() + "\n"
    return TopicPages("\n".join(lines).rstrip() + "\n", archives)


@dataclass
class IndexInfo:
    updated_today: list[str] = field(default_factory=list)  # topic slugs
    inactive_feeds: list[str] = field(default_factory=list)
    open_failures: int = 0
    suggest_topics: bool = False
    deferred: int = 0


def render_index(store: Store, cfg: Config, today: date, info: IndexInfo) -> str:
    week_ago = datetime.combine(today - timedelta(days=7), datetime.min.time()).astimezone().isoformat()
    lines = ["# RSS Wiki", "", f"> 생성: {today.isoformat()}", ""]

    lines += ["## 오늘 업데이트된 주제", ""]
    updated = [cfg.topic_by_slug(s) for s in info.updated_today if cfg.topic_by_slug(s)]
    lines += [f"- [{t.name}](topics/{t.slug}.md)" for t in updated] or ["_오늘은 새 소식이 없습니다._"]
    lines += ["", "## 전체 주제", "", "| 주제 | 누적 | 최근 7일 | 마지막 갱신 |", "|---|---:|---:|---|"]
    for t in cfg.all_topics():
        total = len(store.topic_articles(t.slug))
        if t.slug == OTHER_TOPIC_SLUG and total == 0:
            continue
        _, _, updated_on = store.get_topic_state(t.slug)
        recent = store.count_topic_since(t.slug, week_ago)
        lines.append(f"| [{t.name}](topics/{t.slug}.md) | {total} | {recent} | {updated_on or '-'} |")
    lines.append("")

    notices = []
    if info.inactive_feeds:
        notices.append("비활성 의심 피드: " + ", ".join(info.inactive_feeds))
    if info.open_failures:
        notices.append(f"미해결 실패 {info.open_failures}건 — `rss-wiki status`로 확인")
    if info.deferred:
        notices.append(f"한도 초과로 다음 실행으로 넘긴 글 {info.deferred}개")
    if info.suggest_topics:
        notices.append("'기타'에 글이 많이 쌓였습니다 — `rss-wiki topics suggest`로 새 주제 후보를 확인하세요")
    if notices:
        lines += ["## 알림", ""] + [f"- {n}" for n in notices] + [""]
    return "\n".join(lines).rstrip() + "\n"


def write_wiki(store: Store, cfg: Config, today: date, info: IndexInfo) -> list[Path]:
    """Render every topic page, its archives and the index. Returns written paths."""
    written: list[Path] = []
    for topic in cfg.all_topics():
        if topic.slug == OTHER_TOPIC_SLUG and not store.topic_articles(topic.slug):
            continue
        pages = render_topic(store, topic, today, cfg.settings.timeline_days)
        path = cfg.wiki_dir / "topics" / f"{topic.slug}.md"
        atomic_write(path, pages.main)
        written.append(path)
        for month, text in pages.archives.items():
            apath = cfg.wiki_dir / "archive" / topic.slug / f"{month}.md"
            atomic_write(apath, text)
            written.append(apath)
    index = cfg.wiki_dir / "index.md"
    atomic_write(index, render_index(store, cfg, today, info))
    written.append(index)
    return written
