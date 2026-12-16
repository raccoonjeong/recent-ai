"""SQLite state store (PRD §5). The wiki can always be re-rendered from this database."""

from __future__ import annotations

import json
import sqlite3
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path

SCHEMA = """
CREATE TABLE IF NOT EXISTS feeds (
    url TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    etag TEXT,
    last_modified TEXT,
    last_success TEXT,
    consecutive_failures INTEGER NOT NULL DEFAULT 0,
    last_error TEXT
);
CREATE TABLE IF NOT EXISTS articles (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    guid TEXT NOT NULL UNIQUE,
    url TEXT NOT NULL,
    norm_url TEXT NOT NULL,
    feed_url TEXT NOT NULL,
    feed_name TEXT NOT NULL,
    title TEXT NOT NULL,
    published TEXT NOT NULL,
    fetched_at TEXT NOT NULL,
    body TEXT NOT NULL DEFAULT '',
    summary TEXT,
    keywords TEXT NOT NULL DEFAULT '[]',
    topic TEXT,
    status TEXT NOT NULL DEFAULT 'pending',
    attempts INTEGER NOT NULL DEFAULT 0,
    error TEXT,
    duplicate_of INTEGER REFERENCES articles(id)
);
CREATE INDEX IF NOT EXISTS idx_articles_norm_url ON articles(norm_url);
CREATE INDEX IF NOT EXISTS idx_articles_status ON articles(status);
CREATE INDEX IF NOT EXISTS idx_articles_topic ON articles(topic, published);
CREATE TABLE IF NOT EXISTS topic_state (
    slug TEXT PRIMARY KEY,
    summary TEXT NOT NULL DEFAULT '',
    trends TEXT NOT NULL DEFAULT '[]',
    updated_on TEXT
);
CREATE TABLE IF NOT EXISTS runs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    started_at TEXT NOT NULL,
    finished_at TEXT,
    status TEXT NOT NULL DEFAULT 'running',
    fetched INTEGER NOT NULL DEFAULT 0,
    processed INTEGER NOT NULL DEFAULT 0,
    failed INTEGER NOT NULL DEFAULT 0,
    deferred INTEGER NOT NULL DEFAULT 0,
    input_tokens INTEGER NOT NULL DEFAULT 0,
    output_tokens INTEGER NOT NULL DEFAULT 0,
    note TEXT
);
CREATE TABLE IF NOT EXISTS failures (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    kind TEXT NOT NULL,
    target TEXT NOT NULL,
    error TEXT NOT NULL,
    created_at TEXT NOT NULL,
    resolved INTEGER NOT NULL DEFAULT 0
);
"""

# Article status values
PENDING = "pending"        # collected, waiting for LLM
PROCESSED = "processed"    # summarized and classified
FAILED = "failed"          # LLM failed; in the retry queue
DUPLICATE = "duplicate"    # same story as another article (duplicate_of)
SKIPPED = "skipped"        # older than the initial lookback window; never processed


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


@dataclass
class FeedState:
    url: str
    name: str
    etag: str | None = None
    last_modified: str | None = None
    last_success: str | None = None
    consecutive_failures: int = 0
    last_error: str | None = None


@dataclass
class Article:
    guid: str
    url: str
    norm_url: str
    feed_url: str
    feed_name: str
    title: str
    published: str
    body: str = ""
    fetched_at: str = field(default_factory=now_iso)
    summary: str | None = None
    keywords: list[str] = field(default_factory=list)
    topic: str | None = None
    status: str = PENDING
    attempts: int = 0
    error: str | None = None
    duplicate_of: int | None = None
    id: int | None = None


class Store:
    def __init__(self, path: Path | str):
        path = Path(path) if str(path) != ":memory:" else path
        if isinstance(path, Path):
            path.parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(str(path))
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA foreign_keys = ON")
        self.conn.executescript(SCHEMA)
        self.conn.commit()

    def close(self) -> None:
        self.conn.close()

    def __enter__(self) -> "Store":
        return self

    def __exit__(self, *exc) -> None:
        self.close()

    # ---- feeds -------------------------------------------------------------
    def upsert_feed(self, url: str, name: str) -> None:
        self.conn.execute(
            "INSERT INTO feeds(url, name) VALUES(?, ?) ON CONFLICT(url) DO UPDATE SET name = excluded.name",
            (url, name),
        )
        self.conn.commit()

    def get_feed(self, url: str) -> FeedState | None:
        row = self.conn.execute("SELECT * FROM feeds WHERE url = ?", (url,)).fetchone()
        return FeedState(**dict(row)) if row else None

    def list_feeds(self) -> list[FeedState]:
        return [FeedState(**dict(r)) for r in self.conn.execute("SELECT * FROM feeds ORDER BY url")]

    def delete_feed(self, url: str) -> None:
        self.conn.execute("DELETE FROM feeds WHERE url = ?", (url,))
        self.conn.commit()

    def record_feed_success(self, url: str, etag: str | None, last_modified: str | None) -> None:
        self.conn.execute(
            "UPDATE feeds SET etag = ?, last_modified = ?, last_success = ?, consecutive_failures = 0,"
            " last_error = NULL WHERE url = ?",
            (etag, last_modified, now_iso(), url),
        )
        self.conn.commit()

    def record_feed_failure(self, url: str, error: str) -> int:
        self.conn.execute(
            "UPDATE feeds SET consecutive_failures = consecutive_failures + 1, last_error = ? WHERE url = ?",
            (error, url),
        )
        self.conn.commit()
        state = self.get_feed(url)
        return state.consecutive_failures if state else 0

    # ---- articles ----------------------------------------------------------
    @staticmethod
    def _row_to_article(row: sqlite3.Row) -> Article:
        data = dict(row)
        data["keywords"] = json.loads(data["keywords"] or "[]")
        return Article(**data)

    def has_guid(self, guid: str) -> bool:
        return self.conn.execute("SELECT 1 FROM articles WHERE guid = ?", (guid,)).fetchone() is not None

    def find_by_norm_url(self, norm_url: str) -> Article | None:
        row = self.conn.execute(
            "SELECT * FROM articles WHERE norm_url = ? ORDER BY id LIMIT 1", (norm_url,)
        ).fetchone()
        return self._row_to_article(row) if row else None

    def insert_article(self, a: Article) -> int:
        cur = self.conn.execute(
            "INSERT INTO articles(guid, url, norm_url, feed_url, feed_name, title, published, fetched_at, body,"
            " summary, keywords, topic, status, attempts, error, duplicate_of)"
            " VALUES(?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (
                a.guid, a.url, a.norm_url, a.feed_url, a.feed_name, a.title, a.published, a.fetched_at, a.body,
                a.summary, json.dumps(a.keywords, ensure_ascii=False), a.topic, a.status, a.attempts, a.error,
                a.duplicate_of,
            ),
        )
        self.conn.commit()
        a.id = cur.lastrowid
        return a.id

    def get_article(self, article_id: int) -> Article | None:
        row = self.conn.execute("SELECT * FROM articles WHERE id = ?", (article_id,)).fetchone()
        return self._row_to_article(row) if row else None

    def articles_by_status(self, *statuses: str, limit: int | None = None) -> list[Article]:
        marks = ",".join("?" for _ in statuses)
        sql = f"SELECT * FROM articles WHERE status IN ({marks}) ORDER BY published, id"
        params: list = list(statuses)
        if limit is not None:
            sql += " LIMIT ?"
            params.append(limit)
        return [self._row_to_article(r) for r in self.conn.execute(sql, params)]

    def recent_articles(self, since_iso: str) -> list[Article]:
        rows = self.conn.execute(
            "SELECT * FROM articles WHERE fetched_at >= ? AND status NOT IN (?, ?) ORDER BY id",
            (since_iso, DUPLICATE, SKIPPED),
        )
        return [self._row_to_article(r) for r in rows]

    def mark_processed(self, article_id: int, summary: str, keywords: list[str], topic: str) -> None:
        self.conn.execute(
            "UPDATE articles SET summary = ?, keywords = ?, topic = ?, status = ?, error = NULL,"
            " attempts = attempts + 1 WHERE id = ?",
            (summary, json.dumps(keywords, ensure_ascii=False), topic, PROCESSED, article_id),
        )
        self.conn.commit()

    def mark_failed(self, article_id: int, error: str) -> None:
        self.conn.execute(
            "UPDATE articles SET status = ?, error = ?, attempts = attempts + 1 WHERE id = ?",
            (FAILED, error, article_id),
        )
        self.conn.commit()

    def mark_duplicate(self, article_id: int, duplicate_of: int) -> None:
        self.conn.execute(
            "UPDATE articles SET status = ?, duplicate_of = ? WHERE id = ?", (DUPLICATE, duplicate_of, article_id)
        )
        self.conn.commit()

    def duplicates_of(self, article_id: int) -> list[Article]:
        rows = self.conn.execute("SELECT * FROM articles WHERE duplicate_of = ? ORDER BY id", (article_id,))
        return [self._row_to_article(r) for r in rows]

    def topic_articles(self, slug: str) -> list[Article]:
        rows = self.conn.execute(
            "SELECT * FROM articles WHERE topic = ? AND status = ? ORDER BY published DESC, id DESC",
            (slug, PROCESSED),
        )
        return [self._row_to_article(r) for r in rows]

    def count_topic_since(self, slug: str, since_iso: str) -> int:
        row = self.conn.execute(
            "SELECT COUNT(*) FROM articles WHERE topic = ? AND status = ? AND published >= ?",
            (slug, PROCESSED, since_iso),
        ).fetchone()
        return row[0]

    # ---- topic state -------------------------------------------------------
    def get_topic_state(self, slug: str) -> tuple[str, list[str], str | None]:
        row = self.conn.execute("SELECT * FROM topic_state WHERE slug = ?", (slug,)).fetchone()
        if not row:
            return "", [], None
        return row["summary"], json.loads(row["trends"]), row["updated_on"]

    def set_topic_state(self, slug: str, summary: str, trends: list[str], updated_on: str) -> None:
        self.conn.execute(
            "INSERT INTO topic_state(slug, summary, trends, updated_on) VALUES(?, ?, ?, ?)"
            " ON CONFLICT(slug) DO UPDATE SET summary = excluded.summary, trends = excluded.trends,"
            " updated_on = excluded.updated_on",
            (slug, summary, json.dumps(trends, ensure_ascii=False), updated_on),
        )
        self.conn.commit()

    # ---- runs --------------------------------------------------------------
    def start_run(self) -> int:
        cur = self.conn.execute("INSERT INTO runs(started_at) VALUES(?)", (now_iso(),))
        self.conn.commit()
        return cur.lastrowid

    def finish_run(self, run_id: int, status: str, **counts: int | str | None) -> None:
        allowed = {"fetched", "processed", "failed", "deferred", "input_tokens", "output_tokens", "note"}
        sets = ["finished_at = ?", "status = ?"]
        params: list = [now_iso(), status]
        for key, value in counts.items():
            if key not in allowed:
                raise ValueError(f"unknown run field: {key}")
            sets.append(f"{key} = ?")
            params.append(value)
        params.append(run_id)
        self.conn.execute(f"UPDATE runs SET {', '.join(sets)} WHERE id = ?", params)
        self.conn.commit()

    def recent_runs(self, limit: int = 5) -> list[dict]:
        return [dict(r) for r in self.conn.execute("SELECT * FROM runs ORDER BY id DESC LIMIT ?", (limit,))]

    def tokens_used_since(self, since_iso: str) -> int:
        row = self.conn.execute(
            "SELECT COALESCE(SUM(input_tokens + output_tokens), 0) FROM runs WHERE started_at >= ?", (since_iso,)
        ).fetchone()
        return row[0]

    # ---- failures ----------------------------------------------------------
    def add_failure(self, kind: str, target: str, error: str) -> None:
        self.conn.execute(
            "INSERT INTO failures(kind, target, error, created_at) VALUES(?, ?, ?, ?)",
            (kind, target, error, now_iso()),
        )
        self.conn.commit()

    def open_failures(self) -> list[dict]:
        return [dict(r) for r in self.conn.execute("SELECT * FROM failures WHERE resolved = 0 ORDER BY id")]

    def resolve_failures(self, kind: str, target: str) -> None:
        self.conn.execute("UPDATE failures SET resolved = 1 WHERE kind = ? AND target = ?", (kind, target))
        self.conn.commit()
