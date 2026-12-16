import httpx
import pytest

from rss_wiki.config import Settings
from rss_wiki.fetcher import FeedError, fetch_and_record, fetch_feed, parse_feed
from rss_wiki.store import FeedState, Store

RSS = b"""<?xml version="1.0"?>
<rss version="2.0"><channel><title>A</title>
<item><title>First</title><link>https://a.com/1</link><guid>id-1</guid>
<pubDate>Tue, 15 Dec 2026 10:00:00 GMT</pubDate><description>short body</description></item>
<item><title>No guid</title><link>https://a.com/2</link></item>
<item><title>No link</title></item>
</channel></rss>"""

URL = "https://a.com/rss"


def client_for(handler):
    return httpx.Client(transport=httpx.MockTransport(handler))


def no_sleep(_):
    pass


def test_parse_feed():
    entries = parse_feed(RSS)
    assert [e.url for e in entries] == ["https://a.com/1", "https://a.com/2"]
    assert entries[0].guid == "id-1"
    assert entries[0].published == "2026-12-15T10:00:00+00:00"
    assert entries[0].body == "short body"
    assert entries[1].guid == "https://a.com/2"


def test_parse_garbage():
    with pytest.raises(FeedError) as ei:
        parse_feed(b"<html><<<not a feed")
    assert ei.value.permanent


def test_conditional_headers_and_304():
    seen = {}

    def handler(req):
        seen.update(req.headers)
        return httpx.Response(304)

    state = FeedState(URL, "A", etag='"e1"', last_modified="Mon, 14 Dec 2026 00:00:00 GMT")
    result = fetch_feed(client_for(handler), state, Settings(), sleep=no_sleep)
    assert result.not_modified and result.entries == []
    assert seen["if-none-match"] == '"e1"'
    assert seen["if-modified-since"] == "Mon, 14 Dec 2026 00:00:00 GMT"


def test_retry_then_success():
    calls, sleeps = [], []

    def handler(req):
        calls.append(1)
        if len(calls) < 3:
            return httpx.Response(503)
        return httpx.Response(200, content=RSS, headers={"ETag": '"e2"'})

    result = fetch_feed(client_for(handler), FeedState(URL, "A"), Settings(), sleep=sleeps.append)
    assert len(calls) == 3 and sleeps == [1, 2]
    assert result.etag == '"e2"' and len(result.entries) == 2


def test_network_error_exhausts_retries():
    def handler(req):
        raise httpx.ConnectTimeout("slow")

    with pytest.raises(FeedError) as ei:
        fetch_feed(client_for(handler), FeedState(URL, "A"), Settings(), sleep=no_sleep)
    assert not ei.value.permanent


def test_4xx_not_retried():
    calls = []

    def handler(req):
        calls.append(1)
        return httpx.Response(404)

    with pytest.raises(FeedError) as ei:
        fetch_feed(client_for(handler), FeedState(URL, "A"), Settings(), sleep=no_sleep)
    assert ei.value.permanent and len(calls) == 1


def test_fetch_and_record_marks_inactive(tmp_path):
    store = Store(tmp_path / "s.db")
    settings = Settings(inactive_after_failures=2)
    client = client_for(lambda req: httpx.Response(410))
    first = fetch_and_record(client, store, URL, "A", settings, sleep=no_sleep)
    second = fetch_and_record(client, store, URL, "A", settings, sleep=no_sleep)
    assert not first.ok and not first.inactive_suspected
    assert second.inactive_suspected
    assert len(store.open_failures()) == 2

    ok = fetch_and_record(client_for(lambda r: httpx.Response(200, content=RSS)), store, URL, "A", settings,
                          sleep=no_sleep)
    assert ok.ok and len(ok.entries) == 2
    assert store.get_feed(URL).consecutive_failures == 0
    assert store.open_failures() == []
    store.close()
