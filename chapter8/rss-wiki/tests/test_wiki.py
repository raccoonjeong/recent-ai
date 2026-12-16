from datetime import date

import pytest

from rss_wiki.config import Config, Topic
from rss_wiki.store import Article, Store
from rss_wiki.wiki import IndexInfo, atomic_write, render_index, render_topic, write_wiki

TODAY = date(2026, 12, 16)
AI = Topic("ai", "인공지능", "LLM 소식")


@pytest.fixture
def store(tmp_path):
    s = Store(tmp_path / "s.db")
    yield s
    s.close()


def add(store, guid, title, published, topic="ai", summary="요약 문장"):
    aid = store.insert_article(Article(guid=guid, url=f"https://x.com/{guid}", norm_url=guid, feed_url="f",
                                       feed_name="피드", title=title, published=published))
    store.mark_processed(aid, summary, ["k"], topic)
    return aid


def test_render_topic_with_timeline_and_archive(store):
    add(store, "a", "최신 [글]", "2026-12-15T12:00:00+09:00", summary="줄1\n줄2")
    add(store, "b", "오래된 글", "2026-10-01T12:00:00+09:00")
    dup = store.insert_article(Article(guid="c", url="https://y.com/c", norm_url="c", feed_url="g", feed_name="다른곳",
                                       title="최신 글", published="2026-12-15T13:00:00+09:00"))
    store.mark_duplicate(dup, 1)
    store.set_topic_state("ai", "현재 상황 요약", ["흐름A"], "2026-12-16")

    pages = render_topic(store, AI, TODAY, timeline_days=30)
    md = pages.main
    assert md.startswith("# 인공지능\n")
    assert "누적 글 2개" in md and "마지막 갱신: 2026-12-16" in md
    assert "## 현재 요약\n\n현재 상황 요약" in md and "- 흐름A" in md
    assert "### 2026-12-15" in md
    assert "**[최신 \\[글\\]](https://x.com/a)** — 피드" in md
    assert "  줄1\n  줄2" in md
    assert "같은 소식을 다룬 다른 글: [다른곳](https://y.com/c)" in md
    assert "오래된 글" not in md
    assert "[2026-10](../archive/ai/2026-10.md)" in md
    assert "오래된 글" in pages.archives["2026-10"]
    assert "(../../topics/ai.md)" in pages.archives["2026-10"]


def test_render_empty_topic(store):
    md = render_topic(store, AI, TODAY, 30).main
    assert "아직 요약이 없습니다" in md and "새 소식이 없습니다" in md


def test_index_and_write_wiki(tmp_path, store):
    add(store, "a", "글", "2026-12-15T12:00:00+09:00")
    cfg = Config(root=tmp_path, topics=[AI, Topic("web", "웹")])
    info = IndexInfo(updated_today=["ai"], inactive_feeds=["https://dead/rss"], open_failures=2,
                     suggest_topics=True, deferred=3)
    md = render_index(store, cfg, TODAY, info)
    assert "- [인공지능](topics/ai.md)" in md
    assert "| [웹](topics/web.md) | 0 | 0 | - |" in md
    assert "기타" not in md.split("## 알림")[0]  # empty 'other' topic hidden
    for text in ("https://dead/rss", "미해결 실패 2건", "넘긴 글 3개", "topics suggest"):
        assert text in md

    written = write_wiki(store, cfg, TODAY, info)
    names = {p.relative_to(tmp_path / "wiki").as_posix() for p in written}
    assert names == {"topics/ai.md", "topics/web.md", "index.md"}
    first = (tmp_path / "wiki" / "topics" / "ai.md").read_text(encoding="utf-8")
    write_wiki(store, cfg, TODAY, info)
    assert (tmp_path / "wiki" / "topics" / "ai.md").read_text(encoding="utf-8") == first  # idempotent


def test_atomic_write_leaves_no_temp(tmp_path):
    p = tmp_path / "d" / "x.md"
    atomic_write(p, "a")
    atomic_write(p, "b")
    assert p.read_text(encoding="utf-8") == "b"
    assert [f.name for f in p.parent.iterdir()] == ["x.md"]
