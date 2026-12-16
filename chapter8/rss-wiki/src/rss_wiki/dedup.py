"""Duplicate detection: URL normalization and similar-title grouping (PRD §2.1)."""

from __future__ import annotations

import re
import unicodedata
from difflib import SequenceMatcher
from typing import Iterable
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

from .store import Article

TRACKING_PARAMS = {"fbclid", "gclid", "mc_cid", "mc_eid", "ref", "ref_src", "source", "igshid"}
TITLE_SIMILARITY = 0.85
_WS = re.compile(r"\s+")
_PUNCT = re.compile(r"[^\w\s]")


def normalize_url(url: str) -> str:
    parts = urlsplit(url.strip())
    scheme = "https" if parts.scheme in ("http", "https") else parts.scheme.lower()
    host = (parts.hostname or "").lower()
    if host.startswith("www."):
        host = host[4:]
    port = parts.port
    netloc = host if port in (None, 80, 443) else f"{host}:{port}"
    path = parts.path or "/"
    if len(path) > 1 and path.endswith("/"):
        path = path.rstrip("/")
    query = [
        (k, v) for k, v in parse_qsl(parts.query, keep_blank_values=True)
        if not k.lower().startswith("utm_") and k.lower() not in TRACKING_PARAMS
    ]
    return urlunsplit((scheme, netloc, path, urlencode(sorted(query)), ""))


def normalize_title(title: str) -> str:
    text = unicodedata.normalize("NFKC", title).lower()
    text = _PUNCT.sub(" ", text)
    return _WS.sub(" ", text).strip()


def titles_similar(a: str, b: str, threshold: float = TITLE_SIMILARITY) -> bool:
    na, nb = normalize_title(a), normalize_title(b)
    if not na or not nb:
        return False
    if na == nb:
        return True
    # Very short titles ("Weekly update") collide too easily; require exact match for those.
    if min(len(na), len(nb)) < 15:
        return False
    return SequenceMatcher(None, na, nb).ratio() >= threshold


def find_similar_title(title: str, candidates: Iterable[Article]) -> Article | None:
    """Return the earliest candidate (canonical, not itself a duplicate) whose title is similar."""
    for cand in candidates:
        if cand.duplicate_of is None and titles_similar(title, cand.title):
            return cand
    return None
