from cortex.memory.manager import get_manager
from cortex.memory.store import get_store
from cortex.skills.base import BaseSkill


class MemoryRecallSkill(BaseSkill):
    """Layer 3 — FTS5 full-text search across all past sessions (Hermes long-term recall)."""

    name = "memory_recall"
    description = (
        "Search long-term memory for facts, past conversations, or saved insights "
        "using full-text search."
    )

    def to_tool_schema(self):
        return {
            "name": self.name,
            "description": self.description,
            "input_schema": {
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "Full-text search query"},
                    "limit": {"type": "integer", "description": "Max results (default 5)"},
                },
                "required": ["query"],
            },
        }

    async def execute(self, query: str, limit: int = 5) -> str:
        results = get_store().search(query, limit)
        if not results:
            return "No memories found for that query."
        lines = [f"[{r['ts'][:16]}] {r['content']}" for r in results]
        return "\n\n".join(lines)


class MemorySaveSkill(BaseSkill):
    """Layer 3 — Persist a fact or summary to the FTS5 long-term store."""

    name = "memory_save"
    description = "Save a fact, insight, or task summary to long-term memory for future recall."

    def to_tool_schema(self):
        return {
            "name": self.name,
            "description": self.description,
            "input_schema": {
                "type": "object",
                "properties": {
                    "content": {
                        "type": "string",
                        "description": "The fact or summary to persist",
                    },
                    "session_id": {
                        "type": "string",
                        "description": "Optional session tag for attribution",
                    },
                },
                "required": ["content"],
            },
        }

    async def execute(self, content: str, session_id: str = "") -> str:
        get_store().save(content, session_id)
        return f"Saved to long-term memory."


class MemoryNoteSkill(BaseSkill):
    """Layer 1 — Append a timestamped note to the MEMORY.md working memory file."""

    name = "memory_note"
    description = "Append a short note to the working memory (MEMORY.md). Use for in-session observations."

    def to_tool_schema(self):
        return {
            "name": self.name,
            "description": self.description,
            "input_schema": {
                "type": "object",
                "properties": {
                    "note": {"type": "string", "description": "Note to append"},
                },
                "required": ["note"],
            },
        }

    async def execute(self, note: str) -> str:
        get_manager().append_working(note)
        return "Noted in working memory."


class UserMemorySkill(BaseSkill):
    """Layer 2 — Append a persistent fact about the user to USER.md."""

    name = "user_memory"
    description = (
        "Append a persistent fact or preference about the user to USER.md (long-term user profile)."
    )

    def to_tool_schema(self):
        return {
            "name": self.name,
            "description": self.description,
            "input_schema": {
                "type": "object",
                "properties": {
                    "fact": {
                        "type": "string",
                        "description": "Fact or preference to record about the user",
                    },
                },
                "required": ["fact"],
            },
        }

    async def execute(self, fact: str) -> str:
        get_manager().append_user(fact)
        return "User profile updated."
