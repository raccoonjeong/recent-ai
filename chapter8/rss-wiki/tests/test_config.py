import pytest

from rss_wiki.config import ConfigError, Feed, load_config, parse_settings, parse_topics, save_feeds


def write(root, name, text):
    path = root / "config" / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def test_defaults_when_no_files(tmp_path):
    cfg = load_config(tmp_path)
    assert cfg.feeds == []
    assert cfg.topics == []
    assert cfg.settings.max_articles_per_run == 100
    assert cfg.all_topics()[-1].slug == "other"


def test_load_all(tmp_path):
    write(tmp_path, "feeds.yaml", "feeds:\n  - url: https://a.com/rss\n    name: A\n  - https://b.com/feed\n  - https://a.com/rss\n")
    write(tmp_path, "topics.yaml", "topics:\n  - slug: ai\n    name: 인공지능\n    description: LLM 등\n")
    write(tmp_path, "settings.yaml", "max_articles_per_run: 20\nrequest_timeout: 5\n")
    cfg = load_config(tmp_path)
    assert [f.url for f in cfg.feeds] == ["https://a.com/rss", "https://b.com/feed"]
    assert cfg.feeds[1].name == "https://b.com/feed"
    assert cfg.topic_by_slug("ai").name == "인공지능"
    assert cfg.settings.max_articles_per_run == 20
    assert cfg.settings.request_timeout == 5.0


@pytest.mark.parametrize(
    "data",
    [
        {"topics": [{"slug": "AI", "name": "x"}]},
        {"topics": [{"slug": "other", "name": "x"}]},
        {"topics": [{"slug": "a", "name": "x"}, {"slug": "a", "name": "y"}]},
        {"topics": [{"name": "x"}]},
    ],
)
def test_invalid_topics(data):
    with pytest.raises(ConfigError):
        parse_topics(data)


@pytest.mark.parametrize("data", [{"nope": 1}, {"max_articles_per_run": "x"}, {"max_articles_per_run": 0}])
def test_invalid_settings(data):
    with pytest.raises(ConfigError):
        parse_settings(data)


def test_invalid_feed_url(tmp_path):
    write(tmp_path, "feeds.yaml", "feeds:\n  - ftp://x\n")
    with pytest.raises(ConfigError):
        load_config(tmp_path)


def test_save_feeds_roundtrip(tmp_path):
    save_feeds(tmp_path, [Feed("https://a.com/rss", "에이")])
    assert load_config(tmp_path).feeds == [Feed("https://a.com/rss", "에이")]
