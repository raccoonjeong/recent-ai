"""Test doubles shared across tests."""

from rss_wiki.llm import LLMError, LLMResponse


class FakeLLM:
    """Returns queued responses; an Exception in the queue is raised. Falls back to `default`."""

    def __init__(self, responses=None, default=None, tokens=(100, 50)):
        self.responses = list(responses or [])
        self.default = default
        self.tokens = tokens
        self.calls = []

    def complete_json(self, *, model, system, user, schema, max_tokens, effort):
        self.calls.append({"model": model, "system": system, "user": user, "schema": schema})
        if self.responses:
            item = self.responses.pop(0)
        elif callable(self.default):
            item = self.default(model=model, system=system, user=user, schema=schema)
        else:
            item = self.default
        if item is None:
            raise LLMError("no response queued")
        if isinstance(item, Exception):
            raise item
        return LLMResponse(item, *self.tokens)


def auto_llm(topic="ai"):
    """FakeLLM that answers article prompts and topic prompts sensibly."""

    def answer(model, system, user, schema):
        if "topic" in schema["properties"]:
            title = next((line[4:] for line in user.splitlines() if line.startswith("제목: ")), "")
            return {"summary": f"{title} 요약", "keywords": ["k"], "topic": topic}
        return {"summary": "주제 현재 요약", "trends": ["흐름 1"]}

    return FakeLLM(default=answer)
