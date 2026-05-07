"""Anthropic client wrapper with graceful degradation."""

from __future__ import annotations

from dataclasses import dataclass


class LLMUnavailable(RuntimeError):
    """Raised when the optional LLM backend cannot be used."""


try:
    import anthropic
except Exception:  # pragma: no cover - depends on deployment environment
    anthropic = None


@dataclass
class AnthropicService:
    """Small wrapper around the Anthropic Messages API."""

    api_key: str | None
    model: str
    enabled: bool = True

    def __post_init__(self) -> None:
        self._client = None
        self._init_error = None
        if self.available:
            try:
                self._client = anthropic.Anthropic(api_key=self.api_key)
            except Exception as exc:  # pragma: no cover - SDK/environment dependent
                self._init_error = str(exc)

    @property
    def available(self) -> bool:
        return bool(
            self.enabled
            and self.api_key
            and anthropic is not None
            and not getattr(self, "_init_error", None)
        )

    @property
    def status_label(self) -> str:
        if self.available:
            return "LLM connected"
        if anthropic is None:
            return "Fallback mode: anthropic package missing"
        if getattr(self, "_init_error", None):
            return "Fallback mode: Anthropic client setup failed"
        if not self.api_key:
            return "Fallback mode: API key not configured"
        return "Fallback mode"

    def complete(self, system: str, user_prompt: str, max_tokens: int = 600) -> str:
        if not self.available or self._client is None:
            raise LLMUnavailable(self.status_label)

        response = self._client.messages.create(
            model=self.model,
            max_tokens=max_tokens,
            system=system,
            messages=[{"role": "user", "content": user_prompt}],
        )
        if not response.content:
            raise LLMUnavailable("The model returned an empty response.")
        text = getattr(response.content[0], "text", "")
        if not text:
            raise LLMUnavailable("The model response did not contain text.")
        return text.strip()

    def complete_stream(self, system: str, user_prompt: str, max_tokens: int = 600):
        if not self.available or self._client is None:
            raise LLMUnavailable(self.status_label)

        with self._client.messages.stream(
            model=self.model,
            max_tokens=max_tokens,
            system=system,
            messages=[{"role": "user", "content": user_prompt}],
        ) as stream:
            for text in stream.text_stream:
                yield text
