"""LLM client abstraction.

PROTOTYPE: AnthropicClient has NOT been run against the live API in this repository (no API key was
provided and no paid calls are allowed without owner approval). Everything that uses an LLM accepts any
object with a `complete()` method, so it is tested with FakeClient.
"""
from __future__ import annotations

import os
from typing import Protocol


class LLMClient(Protocol):
    def complete(self, system: str, user: str, max_tokens: int = 8000) -> str: ...


class AnthropicClient:
    """Thin wrapper around the Anthropic Messages API (imported lazily; optional dependency)."""

    def __init__(self, model: str | None = None, api_key: str | None = None):
        try:
            import anthropic  # noqa: WPS433 (lazy optional import)
        except ImportError as exc:  # pragma: no cover
            raise RuntimeError("pip install anthropic to use AnthropicClient") from exc
        key = api_key or os.environ.get("ANTHROPIC_API_KEY")
        if not key:
            raise RuntimeError("ANTHROPIC_API_KEY is not set (and no paid calls are allowed without owner approval)")
        self._client = anthropic.Anthropic(api_key=key)
        self.model = model or os.environ.get("POPPYVILLE_LLM_MODEL", "claude-sonnet-5-5")

    def complete(self, system: str, user: str, max_tokens: int = 8000) -> str:  # pragma: no cover
        msg = self._client.messages.create(
            model=self.model, max_tokens=max_tokens, system=system,
            messages=[{"role": "user", "content": user}],
        )
        return "".join(block.text for block in msg.content if getattr(block, "type", "") == "text")


class FakeClient:
    """Deterministic client for tests: returns queued responses in order and records prompts."""

    def __init__(self, responses: list[str]):
        self.responses = list(responses)
        self.calls: list[tuple[str, str]] = []

    def complete(self, system: str, user: str, max_tokens: int = 8000) -> str:
        self.calls.append((system, user))
        if not self.responses:
            raise RuntimeError("FakeClient has no more queued responses")
        return self.responses.pop(0)
