"""LLM summarization, classification and topic-summary updates (PRD §4.3, §4.7, §4.8)."""

from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Protocol

from .config import OTHER_TOPIC_SLUG, Settings, Topic
from .extract import truncate


class LLMError(Exception):
    """A call failed or returned an unusable response. Retryable."""


class BudgetExceeded(Exception):
    """The daily token budget has been used up; remaining work is deferred."""


@dataclass
class LLMResponse:
    data: dict
    input_tokens: int
    output_tokens: int


class LLMClient(Protocol):
    def complete_json(self, *, model: str, system: str, user: str, schema: dict, max_tokens: int,
                      effort: str) -> LLMResponse: ...


class AnthropicLLM:
    """Claude API client returning schema-constrained JSON via structured outputs."""

    def __init__(self, client=None):
        if client is None:
            import anthropic

            client = anthropic.Anthropic()
        self.client = client

    def complete_json(self, *, model, system, user, schema, max_tokens, effort) -> LLMResponse:
        import anthropic

        try:
            response = self.client.messages.create(
                model=model,
                max_tokens=max_tokens,
                system=system,
                messages=[{"role": "user", "content": user}],
                output_config={"effort": effort, "format": {"type": "json_schema", "schema": schema}},
            )
        except anthropic.APIError as exc:  # SDK already retried transient errors
            raise LLMError(f"{type(exc).__name__}: {exc}") from exc
        usage = response.usage
        if response.stop_reason in ("refusal", "max_tokens"):
            raise LLMError(f"stop_reason={response.stop_reason}")
        text = next((b.text for b in response.content if b.type == "text"), "")
        try:
            data = json.loads(text)
        except json.JSONDecodeError as exc:
            raise LLMError(f"JSON 파싱 실패: {exc}") from exc
        return LLMResponse(data, usage.input_tokens, usage.output_tokens)


class TokenBudget:
    def __init__(self, limit: int, already_used: int = 0):
        self.limit = limit
        self.used = already_used
        self.input_tokens = 0
        self.output_tokens = 0

    @property
    def exhausted(self) -> bool:
        return self.used >= self.limit

    def check(self) -> None:
        if self.exhausted:
            raise BudgetExceeded(f"일일 토큰 한도 {self.limit:,} 도달 (사용 {self.used:,})")

    def record(self, resp: LLMResponse) -> None:
        self.input_tokens += resp.input_tokens
        self.output_tokens += resp.output_tokens
        self.used += resp.input_tokens + resp.output_tokens


ARTICLE_SYSTEM = """당신은 RSS 글을 정리하는 편집자입니다.
글을 읽고 다음을 JSON으로 답하세요.
- summary: 핵심 내용을 한국어 3~5문장으로 요약. 고유명사와 기술 용어는 처음 나올 때 원문 표기를 괄호로 병기 (예: 검색 증강 생성(RAG)).
- keywords: 핵심 키워드 3~5개 (한국어 또는 원문 고유명사).
- topic: 아래 주제 목록 중 가장 알맞은 slug 하나. 어느 주제에도 분명히 맞지 않으면 "other".

주제 목록:
{topics}"""

ARTICLE_SCHEMA = {
    "type": "object",
    "properties": {
        "summary": {"type": "string"},
        "keywords": {"type": "array", "items": {"type": "string"}},
        "topic": {"type": "string"},
    },
    "required": ["summary", "keywords", "topic"],
    "additionalProperties": False,
}

TOPIC_SYSTEM = """당신은 주제별 위키 페이지를 관리하는 편집자입니다.
기존 '현재 요약'과 '주요 흐름'에 오늘 새로 들어온 소식을 반영해 갱신하세요.
- summary: 이 주제에서 지금 무슨 일이 일어나고 있는지 한국어 5~10문장. 기존 요약의 중요한 맥락은 유지하되 오래되어 의미가 줄어든 내용은 줄이세요.
- trends: 반복해서 등장하는 이슈나 흐름 3~5개, 각각 한 줄.
고유명사와 기술 용어는 원문 표기를 병기하세요. 주어진 정보에 없는 사실을 지어내지 마세요."""

TOPIC_SCHEMA = {
    "type": "object",
    "properties": {
        "summary": {"type": "string"},
        "trends": {"type": "array", "items": {"type": "string"}},
    },
    "required": ["summary", "trends"],
    "additionalProperties": False,
}


SUGGEST_SYSTEM = """당신은 주제별 위키의 주제 체계를 관리하는 편집자입니다.
기존 주제 어디에도 맞지 않아 '기타'로 분류된 글 목록을 보고, 새로 만들면 좋을 주제를 최대 3개 제안하세요.
여러 글이 공유하는 주제만 제안하고, 기존 주제와 겹치지 않게 하세요.
- slug: 영문 소문자·숫자·하이픈
- name: 한국어 주제명
- description: 한 줄 설명
- reason: 어떤 글들이 이 주제에 해당하는지 한 줄"""

SUGGEST_SCHEMA = {
    "type": "object",
    "properties": {
        "suggestions": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "slug": {"type": "string"},
                    "name": {"type": "string"},
                    "description": {"type": "string"},
                    "reason": {"type": "string"},
                },
                "required": ["slug", "name", "description", "reason"],
                "additionalProperties": False,
            },
        }
    },
    "required": ["suggestions"],
    "additionalProperties": False,
}


@dataclass
class ArticleAnalysis:
    summary: str
    keywords: list[str]
    topic: str


def _topics_block(topics: list[Topic]) -> str:
    lines = [f"- {t.slug}: {t.name}" + (f" — {t.description}" if t.description else "") for t in topics]
    lines.append(f"- {OTHER_TOPIC_SLUG}: 기타 (어디에도 맞지 않음)")
    return "\n".join(lines)


class Processor:
    def __init__(self, llm: LLMClient, settings: Settings, budget: TokenBudget):
        self.llm = llm
        self.settings = settings
        self.budget = budget

    def _call(self, **kwargs) -> dict:
        """Call the LLM with retries for unusable responses. Raises LLMError or BudgetExceeded."""
        last: Exception | None = None
        for _ in range(self.settings.max_retries):
            self.budget.check()
            try:
                resp = self.llm.complete_json(**kwargs)
            except LLMError as exc:
                last = exc
                continue
            self.budget.record(resp)
            return resp.data
        raise LLMError(f"{self.settings.max_retries}회 시도 후 실패: {last}")

    def analyze_article(self, title: str, body: str, feed_name: str, topics: list[Topic]) -> ArticleAnalysis:
        valid = {t.slug for t in topics} | {OTHER_TOPIC_SLUG}
        user = f"출처: {feed_name}\n제목: {title}\n\n본문:\n{truncate(body, self.settings.max_input_chars) or '(본문 없음)'}"
        last_error = "unknown"
        for _ in range(self.settings.max_retries):
            data = self._call(model=self.settings.article_model, system=ARTICLE_SYSTEM.format(topics=_topics_block(topics)),
                              user=user, schema=ARTICLE_SCHEMA, max_tokens=4000, effort="low")
            summary = str(data.get("summary", "")).strip()
            keywords = [str(k).strip() for k in data.get("keywords", []) if str(k).strip()][:5]
            topic = str(data.get("topic", "")).strip()
            if not summary:
                last_error = "빈 요약"
                continue
            if topic not in valid:
                topic = OTHER_TOPIC_SLUG
            return ArticleAnalysis(summary, keywords, topic)
        raise LLMError(f"유효한 응답을 받지 못했습니다: {last_error}")

    def suggest_topics(self, existing: list[Topic], items: list[tuple[str, str]]) -> list[dict]:
        """items: (title, summary) of articles classified as 'other'. Returns new-topic suggestions."""
        existing_block = "\n".join(f"- {t.slug}: {t.name}" for t in existing) or "(없음)"
        news = "\n".join(f"- {title}: {summary}" for title, summary in items)
        user = f"[기존 주제]\n{existing_block}\n\n['기타'로 분류된 글]\n{news}"
        data = self._call(model=self.settings.topic_model, system=SUGGEST_SYSTEM, user=user, schema=SUGGEST_SCHEMA,
                          max_tokens=8000, effort="medium")
        out = []
        for s in data.get("suggestions", []):
            slug = str(s.get("slug", "")).strip().lower()
            if slug and slug not in {t.slug for t in existing} and slug != OTHER_TOPIC_SLUG:
                out.append({k: str(s.get(k, "")).strip() for k in ("slug", "name", "description", "reason")}
                           | {"slug": slug})
        return out

    def update_topic(self, topic: Topic, old_summary: str, old_trends: list[str],
                     new_items: list[tuple[str, str]]) -> tuple[str, list[str]]:
        """new_items: (title, summary) pairs added today. Returns (summary, trends)."""
        news = "\n".join(f"- {title}: {summary}" for title, summary in new_items)
        trends = "\n".join(f"- {t}" for t in old_trends) or "(없음)"
        user = (f"주제: {topic.name}\n\n[기존 현재 요약]\n{old_summary or '(없음 — 새 주제)'}\n\n"
                f"[기존 주요 흐름]\n{trends}\n\n[오늘 새 소식]\n{news}")
        data = self._call(model=self.settings.topic_model, system=TOPIC_SYSTEM, user=user, schema=TOPIC_SCHEMA,
                          max_tokens=8000, effort="medium")
        summary = str(data.get("summary", "")).strip()
        if not summary:
            raise LLMError("주제 요약이 비어 있습니다")
        new_trends = [str(t).strip() for t in data.get("trends", []) if str(t).strip()][:5]
        return summary, new_trends
