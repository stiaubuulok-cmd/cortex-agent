from typing import List, Dict

_TOKEN_LIMITS = {
    "claude-sonnet-4-6": 200_000,
    "claude-opus-4-8":   200_000,
    "gpt-4o":            128_000,
}
_THRESHOLD = 0.75


class ContextWindowGuard:
    """Estimates token usage and compresses history before the context window fills."""

    def __init__(self, model: str):
        self._limit = _TOKEN_LIMITS.get(model, 128_000)
        self._threshold = int(self._limit * _THRESHOLD)

    def _estimate(self, messages: List[Dict]) -> int:
        total = sum(len(str(m.get("content", ""))) for m in messages)
        return total // 4  # ~4 chars per token

    def needs_compression(self, messages: List[Dict]) -> bool:
        return self._estimate(messages) > self._threshold

    async def compress(self, messages: List[Dict], provider) -> List[Dict]:
        """Summarise all but the last 4 exchanges."""
        keep_tail = messages[-4:]
        history_text = "\n".join(
            f"{m['role'].upper()}: {m['content']}" for m in messages[:-4]
        )
        summary = await provider.complete(
            messages=[{"role": "user", "content": f"Summarise this conversation:\n\n{history_text}"}]
        )
        return [{"role": "assistant", "content": f"[Summary of earlier conversation]\n{summary}"}] + keep_tail
