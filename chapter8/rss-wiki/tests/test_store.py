import sqlite3

import pytest

from rss_wiki.store import DUPLICATE, FAILED, PENDING, PROCESSED, Article, Store


@pytest.fixture
def store(tmp_path):
    s = Store(tmp_path / "data" / "state.db")
    yield s
    s.close()


def make(guid="g1", url="https://a.com/1", published="2026-12-16T00:00:00+00:00", **kw):
    return Article(guid=guid, url=url, norm_url=url, feed_url="https://a.com/rss", feed_name="A",
                   title=kw.pop("title", "제목"), published=published, **kw)


def test_feed_success_and_failure(store):
    store.upsert_feed("https://a.com/rss", "A")
    assert store.record_feed_failure("https://a.com/rss", "boom") == 1
    assert store.record_feed_failure("https://a.com/rss", "boom") == 2
    store.record_feed_success("https://a.com/rss", "etag1", "lm")
    f = store.get_feed("https://a.com/rss")
    assert (f.consecutive_failures, f.etag, f.last_error) == (0, "etag1", None)
    store.delete_feed("https://a.com/rss")
    assert store.list_feeds() == []


def test_article_lifecycle(store):
    aid = store.insert_article(make())
    assert store.has_guid("g1")
    assert [a.id for a in store.articles_by_status(PENDING)] == [aid]
    store.mark_failed(aid, "llm down")
    assert store.get_article(aid).status == FAILED
    store.mark_processed(aid, "요약", ["k1"], "ai")
    a = store.get_article(aid)
    assert (a.status, a.summary, a.keywords, a.topic, a.attempts, a.error) == (PROCESSED, "요약", ["k1"], "ai", 2, None)
    assert [x.id for x in store.topic_articles("ai")] == [aid]


def test_guid_unique(store):
    store.insert_article(make())
    with pytest.raises(sqlite3.IntegrityError):
        store.insert_article(make())


def test_duplicates(store):
    a = store.insert_article(make())
    b = store.insert_article(make(guid="g2", url="https://b.com/2"))
    store.mark_duplicate(b, a)
    assert store.get_article(b).status == DUPLICATE
    assert [x.id for x in store.duplicates_of(a)] == [b]
    assert store.find_by_norm_url("https://a.com/1").id == a


def test_topic_state_and_runs(store):
    assert store.get_topic_state("ai") == ("", [], None)
    store.set_topic_state("ai", "요약", ["흐름"], "2026-12-16")
    assert store.get_topic_state("ai") == ("요약", ["흐름"], "2026-12-16")
    rid = store.start_run()
    store.finish_run(rid, "ok", fetched=3, input_tokens=100, output_tokens=50)
    assert store.recent_runs()[0]["fetched"] == 3
    assert store.tokens_used_since("2000-01-01") == 150
    with pytest.raises(ValueError):
        store.finish_run(rid, "ok", bogus=1)


def test_failures(store):
    store.add_failure("feed", "https://a.com/rss", "timeout")
    assert len(store.open_failures()) == 1
    store.resolve_failures("feed", "https://a.com/rss")
    assert store.open_failures() == []
