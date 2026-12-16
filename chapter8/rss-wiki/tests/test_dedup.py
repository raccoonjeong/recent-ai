import pytest

from rss_wiki.dedup import find_similar_title, normalize_url, titles_similar
from rss_wiki.store import Article


@pytest.mark.parametrize(
    "a,b",
    [
        ("http://www.Example.com/post/?utm_source=x&b=2&a=1#top", "https://example.com/post?a=1&b=2"),
        ("https://example.com:443/x/", "https://example.com/x"),
        ("https://example.com", "https://example.com/"),
        ("https://example.com/p?fbclid=abc", "https://example.com/p"),
    ],
)
def test_normalize_equivalent(a, b):
    assert normalize_url(a) == normalize_url(b)


def test_normalize_keeps_meaningful_query():
    assert normalize_url("https://e.com/p?id=1") != normalize_url("https://e.com/p?id=2")


def test_titles_similar():
    assert titles_similar("OpenAI releases new model: GPT-6", "OpenAI Releases New Model — GPT 6")
    assert titles_similar("Anthropic announces Claude 6 today", "Anthropic announces Claude 6 today!")
    assert not titles_similar("Weekly update", "Weekly updates")
    assert not titles_similar("Rust 2.0 released with async traits", "Python 4.0 drops the GIL entirely")


def art(id, title, duplicate_of=None):
    return Article(guid=str(id), url="u", norm_url="u", feed_url="f", feed_name="F", title=title,
                   published="2026-12-16", id=id, duplicate_of=duplicate_of)


def test_find_similar_title_skips_duplicates():
    cands = [art(1, "Big news about the EU AI Act passes", duplicate_of=9), art(2, "Big news about the EU AI Act passes")]
    assert find_similar_title("Big news: the EU AI Act passes", cands).id == 2
    assert find_similar_title("Something else entirely different", cands) is None
