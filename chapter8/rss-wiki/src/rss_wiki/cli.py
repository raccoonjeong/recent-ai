"""Command-line interface (PRD §3)."""

from __future__ import annotations

import os
import xml.etree.ElementTree as ET
from datetime import date, datetime, timedelta
from pathlib import Path

import httpx
import typer
import yaml

from .config import OTHER_TOPIC_SLUG, ConfigError, Feed, load_config, save_feeds
from .fetcher import USER_AGENT
from .llm import BudgetExceeded, LLMError, Processor, TokenBudget
from .pipeline import AlreadyRunning, run_pipeline
from .store import Store

app = typer.Typer(help="RSS Wiki: RSS 글을 LLM으로 요약·분류해 주제별 위키로 정리합니다.", no_args_is_help=True)
feeds_app = typer.Typer(help="구독 피드 관리", no_args_is_help=True)
topics_app = typer.Typer(help="주제 관리", no_args_is_help=True)
app.add_typer(feeds_app, name="feeds")
app.add_typer(topics_app, name="topics")

RootOpt = typer.Option(None, "--root", envvar="RSS_WIKI_ROOT", help="프로젝트 루트 (기본: 현재 디렉터리)")


# Factories are module-level so tests can replace them.
def make_http_client() -> httpx.Client:
    return httpx.Client(headers={"User-Agent": USER_AGENT})


def make_llm():
    from .llm import AnthropicLLM

    return AnthropicLLM()


def _config(root: Path | None):
    try:
        return load_config(root or Path.cwd())
    except ConfigError as exc:
        typer.secho(f"설정 오류: {exc}", fg=typer.colors.RED, err=True)
        raise typer.Exit(2)


def _run(root: Path | None, fetch: bool) -> None:
    cfg = _config(root)
    if fetch and not cfg.feeds:
        typer.echo("구독 중인 피드가 없습니다. `rss-wiki feeds add <url>`로 추가하세요.")
        raise typer.Exit(1)
    if not cfg.topics:
        typer.secho("주의: config/topics.yaml에 주제가 없어 모든 글이 '기타'로 분류됩니다.", fg=typer.colors.YELLOW)
    with Store(cfg.db_path) as store, make_http_client() as client:
        try:
            report = run_pipeline(cfg, store, client, make_llm(), fetch=fetch)
        except AlreadyRunning as exc:
            typer.secho(str(exc), fg=typer.colors.RED, err=True)
            raise typer.Exit(3)
    typer.echo(report.summary_line())
    for url, err in report.feed_errors.items():
        typer.echo(f"  피드 오류 {url}: {err}")
    for url in report.inactive_feeds:
        typer.echo(f"  비활성 의심: {url}")
    if report.budget_exhausted:
        typer.echo("  일일 토큰 한도에 도달해 남은 글은 다음 실행으로 넘겼습니다.")
    typer.echo(f"위키: {cfg.wiki_dir / 'index.md'}")


@app.command()
def run(root: Path = RootOpt) -> None:
    """피드를 수집하고 요약·분류해 위키를 갱신합니다."""
    _run(root, fetch=True)


@app.command()
def retry(root: Path = RootOpt) -> None:
    """수집 없이 실패 큐와 대기 중인 글만 다시 처리합니다."""
    _run(root, fetch=False)


@app.command()
def status(root: Path = RootOpt) -> None:
    """최근 실행 결과, 실패, 비활성 의심 피드, 오늘 토큰 사용량을 보여줍니다."""
    cfg = _config(root)
    with Store(cfg.db_path) as store:
        runs = store.recent_runs(5)
        typer.echo("## 최근 실행")
        if not runs:
            typer.echo("  (실행 기록 없음)")
        for r in runs:
            typer.echo(f"  #{r['id']} {r['started_at']} [{r['status']}] {r['note'] or ''}")
        start = datetime.combine(date.today(), datetime.min.time()).astimezone().isoformat(timespec="seconds")
        used = store.tokens_used_since(start)
        typer.echo(f"\n## 오늘 토큰 사용량\n  {used:,} / {cfg.settings.max_tokens_per_day:,}")
        configured = {f.url for f in cfg.feeds}
        inactive = [f for f in store.list_feeds()
                    if f.url in configured and f.consecutive_failures >= cfg.settings.inactive_after_failures]
        typer.echo("\n## 비활성 의심 피드")
        typer.echo("\n".join(f"  {f.url} (연속 {f.consecutive_failures}회: {f.last_error})" for f in inactive)
                   or "  없음")
        failures = store.open_failures()
        typer.echo(f"\n## 미해결 실패 ({len(failures)}건)")
        for f in failures[-20:]:
            typer.echo(f"  [{f['kind']}] {f['target']}: {f['error']}")


# ---- feeds ---------------------------------------------------------------
@feeds_app.command("list")
def feeds_list(root: Path = RootOpt) -> None:
    """구독 중인 피드를 보여줍니다."""
    cfg = _config(root)
    if not cfg.feeds:
        typer.echo("구독 중인 피드가 없습니다.")
    for f in cfg.feeds:
        typer.echo(f"{f.name}\t{f.url}")


@feeds_app.command("add")
def feeds_add(url: str, name: str = typer.Option("", "--name", help="피드 이름"), root: Path = RootOpt) -> None:
    """피드를 추가합니다."""
    cfg = _config(root)
    if not url.startswith(("http://", "https://")):
        typer.secho("http(s) URL만 추가할 수 있습니다.", fg=typer.colors.RED, err=True)
        raise typer.Exit(2)
    if any(f.url == url for f in cfg.feeds):
        typer.echo(f"이미 구독 중입니다: {url}")
        return
    save_feeds(cfg.root, [*cfg.feeds, Feed(url, name or url)])
    typer.echo(f"추가했습니다: {url}")


@feeds_app.command("remove")
def feeds_remove(url: str, root: Path = RootOpt) -> None:
    """피드를 삭제합니다. 이미 수집한 글과 위키 내용은 유지됩니다."""
    cfg = _config(root)
    remaining = [f for f in cfg.feeds if f.url != url]
    if len(remaining) == len(cfg.feeds):
        typer.secho(f"구독 목록에 없습니다: {url}", fg=typer.colors.RED, err=True)
        raise typer.Exit(1)
    save_feeds(cfg.root, remaining)
    typer.echo(f"삭제했습니다: {url}")


def parse_opml(path: Path) -> list[Feed]:
    try:
        tree = ET.parse(path)
    except ET.ParseError as exc:
        raise ValueError(f"OPML 파싱 실패: {exc}") from exc
    feeds = []
    for outline in tree.iter("outline"):
        url = (outline.get("xmlUrl") or "").strip()
        if url.startswith(("http://", "https://")):
            feeds.append(Feed(url, (outline.get("title") or outline.get("text") or url).strip()))
    return feeds


@feeds_app.command("import")
def feeds_import(opml: Path, root: Path = RootOpt) -> None:
    """OPML 파일에서 피드를 가져옵니다."""
    cfg = _config(root)
    try:
        incoming = parse_opml(opml)
    except (OSError, ValueError) as exc:
        typer.secho(str(exc), fg=typer.colors.RED, err=True)
        raise typer.Exit(2)
    known = {f.url for f in cfg.feeds}
    new = []
    for f in incoming:
        if f.url not in known:
            known.add(f.url)
            new.append(f)
    save_feeds(cfg.root, [*cfg.feeds, *new])
    typer.echo(f"{len(new)}개 추가 (중복 {len(incoming) - len(new)}개 건너뜀)")


# ---- topics --------------------------------------------------------------
@topics_app.command("suggest")
def topics_suggest(days: int = typer.Option(30, help="최근 며칠의 '기타' 글을 볼지"), root: Path = RootOpt) -> None:
    """'기타'로 분류된 글을 보고 새 주제 후보를 제안합니다. topics.yaml은 직접 수정하세요."""
    cfg = _config(root)
    since = (datetime.now().astimezone() - timedelta(days=days)).isoformat(timespec="seconds")
    with Store(cfg.db_path) as store:
        items = [(a.title, a.summary or "") for a in store.topic_articles(OTHER_TOPIC_SLUG) if a.published >= since]
        if not items:
            typer.echo(f"최근 {days}일 동안 '기타'로 분류된 글이 없습니다.")
            return
        start = datetime.combine(date.today(), datetime.min.time()).astimezone().isoformat(timespec="seconds")
        budget = TokenBudget(cfg.settings.max_tokens_per_day, store.tokens_used_since(start))
    try:
        suggestions = Processor(make_llm(), cfg.settings, budget).suggest_topics(cfg.topics, items[:100])
    except (LLMError, BudgetExceeded) as exc:
        typer.secho(f"제안 실패: {exc}", fg=typer.colors.RED, err=True)
        raise typer.Exit(1)
    if not suggestions:
        typer.echo("제안할 새 주제가 없습니다.")
        return
    typer.echo(f"'기타' 글 {len(items)}개를 바탕으로 한 새 주제 후보입니다.\n")
    for s in suggestions:
        typer.echo(f"# {s['reason']}")
    typer.echo("\n# config/topics.yaml의 topics 목록에 추가할 항목:")
    entries = [{"slug": s["slug"], "name": s["name"], "description": s["description"]} for s in suggestions]
    typer.echo(yaml.safe_dump(entries, allow_unicode=True, sort_keys=False))


def main() -> None:  # pragma: no cover
    os.environ.setdefault("PYTHONIOENCODING", "utf-8")
    app()
