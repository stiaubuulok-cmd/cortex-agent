import os
from datetime import datetime

_WORKSPACE = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "workspace"
)
_MEMORY_FILE = os.path.join(_WORKSPACE, "MEMORY.md")
_USER_FILE   = os.path.join(_WORKSPACE, "USER.md")

_INSTANCE: "MemoryManager | None" = None


def get_manager() -> "MemoryManager":
    global _INSTANCE
    if _INSTANCE is None:
        _INSTANCE = MemoryManager()
    return _INSTANCE


class MemoryManager:
    """Manages MEMORY.md (short-term working memory) and USER.md (long-term user profile)."""

    # ── MEMORY.md ─────────────────────────────────────────────────────────────

    def read_working(self) -> str:
        if os.path.exists(_MEMORY_FILE):
            return open(_MEMORY_FILE, encoding="utf-8").read().strip()
        return ""

    def append_working(self, note: str) -> None:
        ts = datetime.utcnow().strftime("%Y-%m-%d %H:%M")
        existing = self.read_working()
        with open(_MEMORY_FILE, "w", encoding="utf-8") as f:
            f.write(existing + f"\n- [{ts}] {note}")

    def write_working(self, content: str) -> None:
        with open(_MEMORY_FILE, "w", encoding="utf-8") as f:
            f.write(content)

    # ── USER.md ───────────────────────────────────────────────────────────────

    def read_user(self) -> str:
        if os.path.exists(_USER_FILE):
            return open(_USER_FILE, encoding="utf-8").read()
        return ""

    def append_user(self, note: str) -> None:
        ts = datetime.utcnow().strftime("%Y-%m-%d")
        existing = self.read_user()
        with open(_USER_FILE, "w", encoding="utf-8") as f:
            f.write(existing.rstrip() + f"\n\n<!-- {ts} -->\n{note}")
