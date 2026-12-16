"""Article body acquisition (PRD §2.1, §4.5, §4.8)."""

from __future__ import annotations

import re
from dataclasses import dataclass
from html.parser import HTMLParser

import httpx
import trafilatura

from .config import Settings
from .fetcher import USER_AGENT

_BLOCK_TAGS = {"p", "div", "br", "li", "h1", "h2", "h3", "h4", "h5", "h6", "tr", "blockquote", "pre", "section"}
_SKIP_TAGS = {"script", "style", "noscript"}


class _TextExtractor(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []
        self._skip = 0

    def handle_starttag(self, tag, attrs):
        if tag in _SKIP_TAGS:
            self._skip += 1
        elif tag in _BLOCK_TAGS:
            self.parts.append("\n")

    def handle_endtag(self, tag):
        if tag in _SKIP_TAGS and self._skip:
            self._skip -= 1
        elif tag in _BLOCK_TAGS:
            self.parts.append("\n")

    def handle_data(self, data):
        if not self._skip:
            self.parts.append(data)


def html_to_text(html: str) -> str:
    parser = _TextExtractor()
    parser.feed(html or "")
    parser.close()
    text = "".join(parser.parts)
    text = re.sub(r"[ \t\r\f\v]+", " ", text)
    text = re.sub(r" *\n *", "\n", text)
    return re.sub(r"\n{3,}", "\n\n", text).strip()


def truncate(text: str, max_chars: int) -> str:
    if len(text) <= max_chars:
        return text
    cut = text[:max_chars]
    space = cut.rfind(" ", int(max_chars * 0.9))
    return (cut[:space] if space > 0 else cut).rstrip() + " …"


@dataclass
class BodyResult:
    text: str
    source: str  # "rss" | "page" | "rss-fallback"
    error: str | None = None


def fetch_page_text(client: httpx.Client, url: str, settings: Settings) -> str:
    resp = client.get(url, headers={"User-Agent": USER_AGENT}, timeout=settings.request_timeout,
                      follow_redirects=True)
    resp.raise_for_status()
    text = trafilatura.extract(resp.text, include_comments=False, include_tables=False) or ""
    if not text.strip():
        raise ValueError("본문을 추출하지 못했습니다")
    return text.strip()


def get_body(client: httpx.Client, url: str, rss_html: str, settings: Settings) -> BodyResult:
    """Use the RSS body unless it is too short; then try the original page, falling back to the RSS body."""
    rss_text = html_to_text(rss_html)
    if len(rss_text) >= settings.min_body_chars:
        return BodyResult(rss_text, "rss")
    try:
        page_text = fetch_page_text(client, url, settings)
    except Exception as exc:  # any network/extraction failure: keep going with what RSS gave us
        return BodyResult(rss_text, "rss-fallback", error=f"{type(exc).__name__}: {exc}")
    if len(page_text) <= len(rss_text):
        return BodyResult(rss_text, "rss")
    return BodyResult(page_text, "page")
