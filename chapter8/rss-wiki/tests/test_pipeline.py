import os
import time
from datetime import date, datetime, timezone

import httpx
import pytest

from fakes import FakeLLM, auto_llm
from rss_wiki.config import Config, Feed, Settings, Topic
from rss_wiki.llm import LLMError
from rss_wiki.pipeline import AlreadyRunning, RunLock, run_pipeline
from rss_wiki.store import DUPLICATE, FAILED, PENDING, PROCESSED, SKIPPED, Store

NOW = datetime(2026, 12, 16, 0, 0, tzinfo=timezone.utc)
TODAY = date(2026, 12, 16)
LONG = "본문 내용이 충분히 깁니다. " * 60


def item(guid, title, link, pub="Tue, 15 Dec 2026 10:00:00 GMT"):
    return (f"<item><title>{title}</title><link>{link}</link><guid>{guid}</guid>"
            f"<pubDate>{pub}</pubDate><description>{LONG}</description></item>")


def rss(*items):
    return f'<?xml version="1.0"?><rss version="2.0"><channel><title>T</title>{"".join(items)}</channel></rss>'


FEED_A = rss(
    item("a1", "Claude 6 released with new tools", "https://a.com/1?utm_source=rss"),
    item("a2", "Old news", "https://a.com/old", pub="Mon, 01 Dec 2026 10:00:00 GMT"),
)
FEED_B = rss(
    item("b1", "Claude 6 released with new tools!", "https://b.com/claude6"),  # similar title → dup
    item("b2", "Same url different feed", "http://www.a.com/1"),  # same normalized URL → dup
    item("b3", "Browser engines news", "https://b.com/web"),
)


class Feeds:
    def __init__(self):
        self.bodies = {"https://a.com/rss": FEED_A, "https://b.com/rss": FEED_B}
        self.status = {}

    def __call__(self, req):
        url = str(req.url)
        if url in self.status:
            return httpx.Response(self.status[url])
        return httpx.Response(200, text=self.bodies[url])


@pytest.fixture
def env(tmp_path):
    cfg = Config(root=tmp_path, feeds=[Feed("https://a.com/rss", "A"), Feed("https://b.com/rss", "B")],
                 topics=[Topic("ai", "인공지능"), Topic("web", "웹")],
                 settings=Settings(inactive_after_failures=2))
    store = Store(cfg.db_path)
    feeds = Feeds()
    client = httpx.Client(transport=httpx.MockTransport(feeds))
    yield cfg, store, client, feeds
    store.close()


def run(cfg, store, client, llm, **kw):
    return run_pipeline(cfg, store, client, llm, today=TODAY, now=NOW, sleep=lambda s: None, **kw)


def statuses(store):
    rows = store.conn.execute("SELECT title, status FROM articles ORDER BY id").fetchall()
    return {r["title"]: r["status"] for r in rows}


def topic_llm():
    def answer(model, system, user, schema):
        if "topic" in schema["properties"]:
            topic = "web" if "Browser" in user else "ai"
            return {"summary": "요약", "keywords": ["k"], "topic": topic}
        return {"summary": "주제 요약", "trends": ["흐름"]}
    return FakeLLM(default=answer)


def test_full_run(env):
    cfg, store, client, _ = env
    report = run(cfg, store, client, topic_llm())
    assert statuses(store) == {
        "Claude 6 released with new tools": PROCESSED,
        "Old news": SKIPPED,
        "Claude 6 released with new tools!": DUPLICATE,
        "Same url different feed": DUPLICATE,
        "Browser engines news": PROCESSED,
    }
    assert (report.fetched, report.duplicates, report.skipped_old, report.processed) == (2, 2, 1, 2)
    assert sorted(report.topics_updated) == ["ai", "web"]
    ai_page = (cfg.wiki_dir / "topics" / "ai.md").read_text(encoding="utf-8")
    assert "주제 요약" in ai_page and "같은 소식을 다룬 다른 글" in ai_page
    assert (cfg.wiki_dir / "index.md").exists()
    assert store.recent_runs()[0]["status"] == "ok"
    assert (cfg.logs_dir / "run-2026-12-16.log").exists()
    assert not cfg.lock_path.exists()


def test_rerun_is_idempotent(env):
    cfg, store, client, _ = env
    run(cfg, store, client, topic_llm())
    llm = topic_llm()
    report = run(cfg, store, client, llm)
    assert (report.fetched, report.processed, report.duplicates) == (0, 0, 0)
    assert llm.calls == []
    assert store.conn.execute("SELECT COUNT(*) FROM articles").fetchone()[0] == 5


def test_llm_failure_goes_to_retry_queue(env):
    cfg, store, client, _ = env
    cfg.feeds = cfg.feeds[:1]
    report = run(cfg, store, client, FakeLLM(default=LLMError("down")))
    assert report.failed == 1 and store.recent_runs()[0]["status"] == "partial"
    assert statuses(store)["Claude 6 released with new tools"] == FAILED
    assert len(store.open_failures()) == 1

    report = run(cfg, store, client, auto_llm(), fetch=False)
    assert report.processed == 1
    assert statuses(store)["Claude 6 released with new tools"] == PROCESSED
    assert store.open_failures() == []


def test_budget_exceeded_defers(env):
    cfg, store, client, _ = env
    cfg.settings.max_tokens_per_day = 150  # exactly one call
    report = run(cfg, store, client, topic_llm())
    assert report.processed == 1 and report.deferred == 1 and report.budget_exhausted
    assert list(statuses(store).values()).count(PENDING) == 1
    assert "넘긴 글 1개" in (cfg.wiki_dir / "index.md").read_text(encoding="utf-8")


def test_max_articles_per_run(env):
    cfg, store, client, _ = env
    cfg.settings.max_articles_per_run = 1
    report = run(cfg, store, client, topic_llm())
    assert report.processed == 1 and report.deferred == 1


def test_feed_failures_and_inactive(env):
    cfg, store, client, feeds = env
    feeds.status["https://b.com/rss"] = 404
    run(cfg, store, client, topic_llm())
    report = run(cfg, store, client, topic_llm())
    assert "https://b.com/rss" in report.feed_errors
    assert report.inactive_feeds == ["https://b.com/rss"]
    assert "비활성 의심 피드" in (cfg.wiki_dir / "index.md").read_text(encoding="utf-8")


def test_topic_update_failure_keeps_timeline(env):
    cfg, store, client, _ = env
    cfg.feeds = cfg.feeds[:1]

    def answer(model, system, user, schema):
        if "topic" in schema["properties"]:
            return {"summary": "글 요약", "keywords": [], "topic": "ai"}
        return LLMError("topic model down")

    report = run(cfg, store, client, FakeLLM(default=answer))
    assert "ai" in report.topic_errors
    page = (cfg.wiki_dir / "topics" / "ai.md").read_text(encoding="utf-8")
    assert "글 요약" in page and "아직 요약이 없습니다" in page


def test_lock(tmp_path):
    path = tmp_path / "run.lock"
    with RunLock(path):
        with pytest.raises(AlreadyRunning):
            with RunLock(path):
                pass
    assert not path.exists()
    path.write_text("stale")
    old = time.time() - 4 * 3600
    os.utime(path, (old, old))
    with RunLock(path):
        pass
