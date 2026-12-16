import httpx

from rss_wiki.config import Settings
from rss_wiki.extract import get_body, html_to_text, truncate

LONG_PARAGRAPH = "Large language models keep getting cheaper and faster for everyday use. " * 12
ARTICLE_HTML = f"""<html><head><title>T</title><script>var x=1;</script></head>
<body><nav>menu</nav><article><h1>Title</h1><p>{LONG_PARAGRAPH}</p><p>{LONG_PARAGRAPH}</p></article>
<footer>copyright</footer></body></html>"""


def client(handler):
    return httpx.Client(transport=httpx.MockTransport(handler))


def test_html_to_text():
    assert html_to_text("<p>Hello&amp;<b>world</b></p><script>bad()</script><p>two</p>") == "Hello&world\n\ntwo"


def test_truncate():
    assert truncate("short", 10) == "short"
    out = truncate("word " * 100, 50)
    assert len(out) <= 52 and out.endswith("…")


def test_long_rss_body_used_without_fetch():
    def handler(req):
        raise AssertionError("should not fetch")

    r = get_body(client(handler), "https://a.com/1", f"<p>{LONG_PARAGRAPH}</p>", Settings())
    assert r.source == "rss" and "Large language models" in r.text


def test_short_rss_body_fetches_page():
    r = get_body(client(lambda req: httpx.Response(200, text=ARTICLE_HTML)), "https://a.com/1", "<p>teaser</p>",
                 Settings())
    assert r.source == "page"
    assert len(r.text) > 500 and "var x" not in r.text


def test_page_failure_falls_back_to_rss():
    r = get_body(client(lambda req: httpx.Response(500)), "https://a.com/1", "<p>teaser</p>", Settings())
    assert (r.source, r.text) == ("rss-fallback", "teaser")
    assert r.error


def test_network_error_falls_back_to_rss():
    def handler(req):
        raise httpx.ConnectError("down")

    r = get_body(client(handler), "https://a.com/1", "teaser", Settings())
    assert r.source == "rss-fallback" and r.text == "teaser"
