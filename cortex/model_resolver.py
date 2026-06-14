import os
from typing import Optional

from llm.base import BaseLLMProvider


class ModelResolver:
    """Picks the active LLM provider and falls back if the primary is unavailable."""

    _PRIMARY = os.getenv("PRIMARY_MODEL", "claude-sonnet-4-6")
    _FALLBACK = os.getenv("FALLBACK_MODEL", "gpt-4o")

    def __init__(self):
        self._providers: dict = {}
        self._load()

    def _load(self):
        if os.getenv("ANTHROPIC_API_KEY"):
            from llm.anthropic_provider import AnthropicProvider
            self._providers["claude-sonnet-4-6"] = AnthropicProvider("claude-sonnet-4-6")
            self._providers["claude-opus-4-8"] = AnthropicProvider("claude-opus-4-8")

        if os.getenv("OPENAI_API_KEY"):
            from llm.openai_provider import OpenAIProvider
            self._providers["gpt-4o"] = OpenAIProvider("gpt-4o")

        if not self._providers:
            raise RuntimeError(
                "No LLM providers found. Set ANTHROPIC_API_KEY or OPENAI_API_KEY in .env"
            )

    def get(self, model: Optional[str] = None) -> BaseLLMProvider:
        target = model or self._PRIMARY
        if target in self._providers:
            return self._providers[target]
        if self._FALLBACK in self._providers:
            print(f"[ModelResolver] '{target}' unavailable — falling back to '{self._FALLBACK}'")
            return self._providers[self._FALLBACK]
        return next(iter(self._providers.values()))

    @property
    def active_model(self) -> str:
        if self._PRIMARY in self._providers:
            return self._PRIMARY
        if self._FALLBACK in self._providers:
            return self._FALLBACK
        return next(iter(self._providers))
