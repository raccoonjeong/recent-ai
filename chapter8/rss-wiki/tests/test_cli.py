import httpx
import pytest
from typer.testing import CliRunner

from fakes import FakeLLM, auto_llm
from rss_wiki import cli
from rss_wiki.config import load_config
from rss_wiki.store import Article, Store

runner = CliRunner()
RSS = ('<?xml version="1.0"?><rss version="2.0"><channel><title>T</title>'
       '<item><title>Hello</title><link>https://a.com/1</link><guid>1</guid>'
       f'<pubDate>Wed, 16 Dec 2026 00:00:00 GMT</pubDate><description>{"long body " * 80}</description></item>'
       '</channel></rss>')


@pytest.fixture
def root(tmp_path, monkeypatch):
    (tmp_path / "config").mkdir()
    (tmp_path / "config" / "topics.yaml").write_text("topics:\n  - slug: ai\n    name: 인공지능\n", encoding="utf-8")
    monkeypatch.setenv("RSS_WIKI_ROOT", str(tmp_path))
    monkeypatch.setattr(cli, "make_http_client",
                        lambda: httpx.Client(transport=httpx.MockTransport(lambda r: httpx.Response(200, text=RSS))))
    monkeypatch.setattr(cli, "make_llm", lambda: auto_llm())
    return tmp_path


def invoke(*args):
    result = runner.invoke(cli.app, list(args))
    return result.exit_code, result.output


def test_feeds_add_list_remove(root):
    assert invoke("feeds", "add", "https://a.com/rss", "--name", "A")[0] == 0
    assert "이미 구독" in invoke("feeds", "add", "https://a.com/rss")[1]
    assert invoke("feeds", "add", "ftp://x")[0] == 2
    assert "A\thttps://a.com/rss" in invoke("feeds", "list")[1]
    assert invoke("feeds", "remove", "https://nope")[0] == 1
    assert invoke("feeds", "remove", "https://a.com/rss")[0] == 0
    assert load_config(root).feeds == []


def test_feeds_import_opml(root, tmp_path):
    opml = tmp_path / "subs.opml"
    opml.write_text(
        '<?xml version="1.0"?><opml version="2.0"><body><outline text="Tech">'
        '<outline text="A" xmlUrl="https://a.com/rss"/><outline title="B" xmlUrl="https://b.com/rss"/>'
        '<outline text="bad" xmlUrl="file:///etc"/></outline></body></opml>', encoding="utf-8")
    invoke("feeds", "add", "https://a.com/rss")
    code, out = invoke("feeds", "import", str(opml))
    assert code == 0 and "1개 추가" in out
    assert [f.name for f in load_config(root).feeds] == ["https://a.com/rss", "B"]
    bad = tmp_path / "bad.opml"
    bad.write_text("<<<", encoding="utf-8")
    assert invoke("feeds", "import", str(bad))[0] == 2


def test_run_without_feeds(root):
    assert invoke("run")[0] == 1


def test_run_status_retry(root):
    invoke("feeds", "add", "https://a.com/rss")
    code, out = invoke("run")
    assert code == 0, out
    assert "처리 1" in out
    assert (root / "wiki" / "topics" / "ai.md").exists()
    code, out = invoke("status")
    assert code == 0 and "[ok]" in out and "미해결 실패 (0건)" in out
    code, out = invoke("retry")
    assert code == 0 and "처리 0" in out


def test_run_locked(root):
    invoke("feeds", "add", "https://a.com/rss")
    (root / "data").mkdir()
    (root / "data" / "run.lock").write_text("x")
    assert invoke("run")[0] == 3


def test_bad_config(root):
    (root / "config" / "settings.yaml").write_text("bogus: 1\n", encoding="utf-8")
    code, out = invoke("status")
    assert code == 2


def test_topics_suggest(root, monkeypatch):
    with Store(root / "data" / "state.db") as store:
        aid = store.insert_article(Article(guid="g", url="u", norm_url="u", feed_url="f", feed_name="F",
                                           title="양자 컴퓨팅 소식", published="2099-01-01T00:00:00+00:00"))
        store.mark_processed(aid, "요약", [], "other")
    llm = FakeLLM([{"suggestions": [
        {"slug": "quantum", "name": "양자", "description": "양자 컴퓨팅", "reason": "양자 관련 글 1개"},
        {"slug": "ai", "name": "중복", "description": "", "reason": ""},
    ]}])
    monkeypatch.setattr(cli, "make_llm", lambda: llm)
    code, out = invoke("topics", "suggest")
    assert code == 0, out
    assert "slug: quantum" in out and "slug: ai" not in out
    assert "양자 컴퓨팅 소식" in llm.calls[0]["user"]


def test_topics_suggest_nothing(root):
    assert "없습니다" in invoke("topics", "suggest")[1]
