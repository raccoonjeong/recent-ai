import json
from types import SimpleNamespace

import pytest

from fakes import FakeLLM
from rss_wiki.config import Settings, Topic
from rss_wiki.llm import AnthropicLLM, BudgetExceeded, LLMError, Processor, TokenBudget

TOPICS = [Topic("ai", "인공지능", "LLM"), Topic("web", "웹")]


def proc(llm, limit=10_000, **settings):
    return Processor(llm, Settings(**settings), TokenBudget(limit))


def test_analyze_article_ok():
    llm = FakeLLM([{"summary": "요약", "keywords": ["a", " ", "b"], "topic": "ai"}])
    p = proc(llm, max_input_chars=20)
    r = p.analyze_article("제목", "x" * 100, "피드", TOPICS)
    assert (r.summary, r.keywords, r.topic) == ("요약", ["a", "b"], "ai")
    call = llm.calls[0]
    assert call["model"] == "claude-haiku-5-5"
    assert "- ai: 인공지능 — LLM" in call["system"] and "- other:" in call["system"]
    assert "x" * 21 not in call["user"]  # truncated
    assert p.budget.used == 150


def test_unknown_topic_becomes_other():
    r = proc(FakeLLM([{"summary": "s", "keywords": [], "topic": "sports"}])).analyze_article("t", "b", "f", TOPICS)
    assert r.topic == "other"


def test_retry_on_error_and_empty_summary():
    llm = FakeLLM([LLMError("boom"), {"summary": "", "keywords": [], "topic": "ai"},
                   {"summary": "ok", "keywords": [], "topic": "ai"}])
    assert proc(llm).analyze_article("t", "b", "f", TOPICS).summary == "ok"


def test_gives_up_after_retries():
    with pytest.raises(LLMError):
        proc(FakeLLM([LLMError("1"), LLMError("2"), LLMError("3")])).analyze_article("t", "b", "f", TOPICS)


def test_budget_exceeded():
    p = proc(FakeLLM(default={"summary": "s", "keywords": [], "topic": "ai"}), limit=200)
    p.analyze_article("t", "b", "f", TOPICS)
    with pytest.raises(BudgetExceeded):
        p.analyze_article("t", "b", "f", TOPICS)
        p.analyze_article("t", "b", "f", TOPICS)


def test_update_topic():
    llm = FakeLLM([{"summary": "새 요약", "trends": ["a", "b"]}])
    p = proc(llm)
    summary, trends = p.update_topic(TOPICS[0], "옛 요약", ["옛 흐름"], [("글1", "요약1")])
    assert (summary, trends) == ("새 요약", ["a", "b"])
    assert llm.calls[0]["model"] == "claude-sonnet-5-5"
    assert "옛 요약" in llm.calls[0]["user"] and "글1: 요약1" in llm.calls[0]["user"]


class FakeMessages:
    def __init__(self, response):
        self.response = response
        self.kwargs = None

    def create(self, **kwargs):
        self.kwargs = kwargs
        return self.response


def sdk_response(text, stop="end_turn"):
    return SimpleNamespace(stop_reason=stop, usage=SimpleNamespace(input_tokens=7, output_tokens=3),
                           content=[SimpleNamespace(type="thinking"), SimpleNamespace(type="text", text=text)])


def test_anthropic_llm_structured_output():
    messages = FakeMessages(sdk_response(json.dumps({"a": 1})))
    llm = AnthropicLLM(client=SimpleNamespace(messages=messages))
    r = llm.complete_json(model="m", system="s", user="u", schema={"type": "object"}, max_tokens=10, effort="low")
    assert (r.data, r.input_tokens, r.output_tokens) == ({"a": 1}, 7, 3)
    assert messages.kwargs["output_config"] == {"effort": "low", "format": {"type": "json_schema",
                                                                           "schema": {"type": "object"}}}


@pytest.mark.parametrize("text,stop", [("not json", "end_turn"), ("{}", "refusal"), ("{", "max_tokens")])
def test_anthropic_llm_bad_responses(text, stop):
    llm = AnthropicLLM(client=SimpleNamespace(messages=FakeMessages(sdk_response(text, stop))))
    with pytest.raises(LLMError):
        llm.complete_json(model="m", system="s", user="u", schema={}, max_tokens=10, effort="low")
