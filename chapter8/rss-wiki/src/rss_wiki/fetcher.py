"""Feed fetching with conditional requests, retries and failure tracking (PRD §4.5)."""

from __future__ import annotations

import calendar
import hashlib
import time
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Callable

import feedparser
import httpx

from .config import Settings
from .store import FeedState, Store, now_iso

USER_AGENT = "rss-wiki/0.1 (+personal feed reader)"


class FeedError(Exception):
    def __init__(self, message: str, permanent: bool):
        super().__init__(message)
        self.permanent = permanent


@dataclass
class FeedEntry:
    guid: str
    url: str
    title: str
    published: str  # ISO-8601 UTC
    body: str


@dataclass
class FetchResult:
    not_modified: bool = False
    entries: list[FeedEntry] = field(default_factory=list)
    etag: str | None = None
    last_modified: str | None = None


def _iso_from_struct(st) -> str | None:
    if not st:
        return None
    return datetime.fromtimestamp(calendar.timegm(st), tz=timezone.utc).isoformat(timespec="seconds")


def _entry_body(entry) -> str:
    contents = entry.get("content") or []
    best = max((c.get("value", "") for c in contents), key=len, default="")
    summary = entry.get("summary", "") or ""
    return best if len(best) >= len(summary) else summary


def parse_feed(content: bytes) -> list[FeedEntry]:
    parsed = feedparser.parse(content)
    if parsed.bozo and not parsed.entries:
        raise FeedError(f"피드 파싱 실패: {parsed.get('bozo_exception')}", permanent=True)
    entries = []
    for e in parsed.entries:
        link = (e.get("link") or "").strip()
        title = (e.get("title") or "").strip() or "(제목 없음)"
        if not link:
            continue
        guid = (e.get("id") or "").strip() or link
        published = (
            _iso_from_struct(e.get("published_parsed"))
            or _iso_from_struct(e.get("updated_parsed"))
            or now_iso()
        )
        entries.append(FeedEntry(guid=guid, url=link, title=title, published=published, body=_entry_body(e)))
    return entries


def fetch_feed(
    client: httpx.Client,
    state: FeedState,
    settings: Settings,
    sleep: Callable[[float], None] = time.sleep,
) -> FetchResult:
    """Fetch one feed. Retries transient errors with exponential backoff; raises FeedError on failure."""
    headers = {"User-Agent": USER_AGENT}
    if state.etag:
        headers["If-None-Match"] = state.etag
    if state.last_modified:
        headers["If-Modified-Since"] = state.last_modified

    last_error = "unknown"
    for attempt in range(settings.max_retries):
        if attempt:
            sleep(2 ** (attempt - 1))
        try:
            resp = client.get(state.url, headers=headers, timeout=settings.request_timeout, follow_redirects=True)
        except httpx.HTTPError as exc:
            last_error = f"{type(exc).__name__}: {exc}"
            continue
        if resp.status_code == 304:
            return FetchResult(not_modified=True, etag=state.etag, last_modified=state.last_modified)
        if resp.status_code >= 500 or resp.status_code == 429:
            last_error = f"HTTP {resp.status_code}"
            continue
        if resp.status_code >= 400:
            raise FeedError(f"HTTP {resp.status_code}", permanent=True)
        return FetchResult(
            entries=parse_feed(resp.content),
            etag=resp.headers.get("ETag"),
            last_modified=resp.headers.get("Last-Modified"),
        )
    raise FeedError(f"{settings.max_retries}회 시도 후 실패: {last_error}", permanent=False)


def guid_key(feed_url: str, guid: str) -> str:
    """GUIDs are only unique per feed, so scope them by feed URL."""
    return hashlib.sha256(f"{feed_url}\n{guid}".encode()).hexdigest()


@dataclass
class FeedOutcome:
    url: str
    ok: bool
    entries: list[FeedEntry] = field(default_factory=list)
    error: str | None = None
    inactive_suspected: bool = False


def fetch_and_record(
    client: httpx.Client,
    store: Store,
    url: str,
    name: str,
    settings: Settings,
    sleep: Callable[[float], None] = time.sleep,
) -> FeedOutcome:
    """Fetch a feed and record success/failure in the store. Never raises FeedError."""
    store.upsert_feed(url, name)
    state = store.get_feed(url)
    try:
        result = fetch_feed(client, state, settings, sleep=sleep)
    except FeedError as exc:
        failures = store.record_feed_failure(url, str(exc))
        store.add_failure("feed", url, str(exc))
        return FeedOutcome(url, ok=False, error=str(exc),
                           inactive_suspected=failures >= settings.inactive_after_failures)
    store.record_feed_success(url, result.etag, result.last_modified)
    store.resolve_failures("feed", url)
    return FeedOutcome(url, ok=True, entries=result.entries)
