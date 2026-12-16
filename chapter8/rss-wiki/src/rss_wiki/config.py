"""Loading and validation of feeds.yaml, topics.yaml and settings.yaml (PRD §4.3, §4.8, §5)."""

from __future__ import annotations

import re
from dataclasses import dataclass, field, fields
from pathlib import Path

import yaml

OTHER_TOPIC_SLUG = "other"
OTHER_TOPIC_NAME = "기타"
_SLUG_RE = re.compile(r"^[a-z0-9][a-z0-9-]*$")


class ConfigError(ValueError):
    """Raised when a configuration file is missing required data or is malformed."""


@dataclass(frozen=True)
class Feed:
    url: str
    name: str


@dataclass(frozen=True)
class Topic:
    slug: str
    name: str
    description: str = ""


@dataclass
class Settings:
    article_model: str = "claude-haiku-5-5"
    topic_model: str = "claude-sonnet-5-5"
    max_articles_per_run: int = 100
    max_tokens_per_day: int = 2_000_000
    max_input_chars: int = 8_000
    min_body_chars: int = 500
    timeline_days: int = 30
    initial_lookback_days: int = 3
    max_retries: int = 3
    inactive_after_failures: int = 5
    other_suggest_threshold: int = 10
    request_timeout: float = 20.0


@dataclass
class Config:
    root: Path
    feeds: list[Feed] = field(default_factory=list)
    topics: list[Topic] = field(default_factory=list)
    settings: Settings = field(default_factory=Settings)

    @property
    def config_dir(self) -> Path:
        return self.root / "config"

    @property
    def db_path(self) -> Path:
        return self.root / "data" / "state.db"

    @property
    def wiki_dir(self) -> Path:
        return self.root / "wiki"

    @property
    def logs_dir(self) -> Path:
        return self.root / "logs"

    @property
    def lock_path(self) -> Path:
        return self.root / "data" / "run.lock"

    def all_topics(self) -> list[Topic]:
        """User topics plus the fallback '기타' topic."""
        return [*self.topics, Topic(OTHER_TOPIC_SLUG, OTHER_TOPIC_NAME, "어느 주제에도 맞지 않는 글")]

    def topic_by_slug(self, slug: str) -> Topic | None:
        return next((t for t in self.all_topics() if t.slug == slug), None)


def _read_yaml(path: Path) -> object:
    if not path.exists():
        return None
    try:
        return yaml.safe_load(path.read_text(encoding="utf-8"))
    except yaml.YAMLError as exc:
        raise ConfigError(f"{path.name}: YAML 파싱 실패: {exc}") from exc


def parse_feeds(data: object) -> list[Feed]:
    if data is None:
        return []
    items = data.get("feeds", []) if isinstance(data, dict) else data
    if not isinstance(items, list):
        raise ConfigError("feeds.yaml: 'feeds'는 목록이어야 합니다")
    feeds: list[Feed] = []
    seen: set[str] = set()
    for item in items or []:
        if isinstance(item, str):
            url, name = item, ""
        elif isinstance(item, dict) and item.get("url"):
            url, name = str(item["url"]), str(item.get("name") or "")
        else:
            raise ConfigError(f"feeds.yaml: 잘못된 피드 항목: {item!r}")
        url = url.strip()
        if not url.startswith(("http://", "https://")):
            raise ConfigError(f"feeds.yaml: http(s) URL이 아닙니다: {url}")
        if url in seen:
            continue
        seen.add(url)
        feeds.append(Feed(url=url, name=name or url))
    return feeds


def parse_topics(data: object) -> list[Topic]:
    if data is None:
        return []
    items = data.get("topics", []) if isinstance(data, dict) else data
    if not isinstance(items, list):
        raise ConfigError("topics.yaml: 'topics'는 목록이어야 합니다")
    topics: list[Topic] = []
    seen: set[str] = set()
    for item in items or []:
        if not isinstance(item, dict) or not item.get("slug") or not item.get("name"):
            raise ConfigError(f"topics.yaml: slug와 name이 필요합니다: {item!r}")
        slug = str(item["slug"]).strip()
        if not _SLUG_RE.match(slug):
            raise ConfigError(f"topics.yaml: slug는 소문자·숫자·하이픈만 허용합니다: {slug}")
        if slug == OTHER_TOPIC_SLUG:
            raise ConfigError(f"topics.yaml: '{OTHER_TOPIC_SLUG}'는 예약된 slug입니다")
        if slug in seen:
            raise ConfigError(f"topics.yaml: 중복된 slug: {slug}")
        seen.add(slug)
        topics.append(Topic(slug=slug, name=str(item["name"]), description=str(item.get("description") or "")))
    return topics


def parse_settings(data: object) -> Settings:
    if data is None:
        return Settings()
    if not isinstance(data, dict):
        raise ConfigError("settings.yaml: 매핑이어야 합니다")
    known = {f.name: f for f in fields(Settings)}
    unknown = set(data) - set(known)
    if unknown:
        raise ConfigError(f"settings.yaml: 알 수 없는 키: {', '.join(sorted(unknown))}")
    defaults = Settings()
    values = {}
    for key, value in data.items():
        expected = type(getattr(defaults, key))
        if expected is float and isinstance(value, int) and not isinstance(value, bool):
            value = float(value)
        if not isinstance(value, expected) or isinstance(value, bool):
            raise ConfigError(f"settings.yaml: '{key}'는 {expected.__name__}여야 합니다")
        if expected in (int, float) and value <= 0:
            raise ConfigError(f"settings.yaml: '{key}'는 양수여야 합니다")
        values[key] = value
    return Settings(**values)


def load_config(root: Path | str) -> Config:
    root = Path(root)
    cfg_dir = root / "config"
    return Config(
        root=root,
        feeds=parse_feeds(_read_yaml(cfg_dir / "feeds.yaml")),
        topics=parse_topics(_read_yaml(cfg_dir / "topics.yaml")),
        settings=parse_settings(_read_yaml(cfg_dir / "settings.yaml")),
    )


def save_feeds(root: Path | str, feeds: list[Feed]) -> None:
    path = Path(root) / "config" / "feeds.yaml"
    path.parent.mkdir(parents=True, exist_ok=True)
    data = {"feeds": [{"url": f.url, "name": f.name} for f in feeds]}
    path.write_text(yaml.safe_dump(data, allow_unicode=True, sort_keys=False), encoding="utf-8")
