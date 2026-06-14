import os
import re
import sqlite3
from datetime import datetime
from typing import Dict, List

_DB_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "data", "memory.db"
)

_INSTANCE: "MemoryStore | None" = None


def get_store() -> "MemoryStore":
    global _INSTANCE
    if _INSTANCE is None:
        _INSTANCE = MemoryStore()
    return _INSTANCE


class MemoryStore:
    """FTS5-backed long-term memory — Hermes-style full-text search across all sessions."""

    def __init__(self, db_path: str = _DB_PATH):
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        self._conn = sqlite3.connect(db_path, check_same_thread=False)
        self._conn.execute(
            "CREATE VIRTUAL TABLE IF NOT EXISTS memories "
            "USING fts5(content, session, ts UNINDEXED)"
        )
        self._conn.commit()

    def save(self, content: str, session_id: str = "") -> None:
        ts = datetime.utcnow().isoformat()
        self._conn.execute(
            "INSERT INTO memories (content, session, ts) VALUES (?, ?, ?)",
            (content, session_id, ts),
        )
        self._conn.commit()

    def search(self, query: str, limit: int = 5) -> List[Dict]:
        try:
            rows = self._conn.execute(
                "SELECT content, session, ts FROM memories WHERE memories MATCH ? ORDER BY rank LIMIT ?",
                (self._safe_fts(query), limit),
            ).fetchall()
        except sqlite3.OperationalError:
            rows = self._conn.execute(
                "SELECT content, session, ts FROM memories WHERE content LIKE ? LIMIT ?",
                (f"%{query}%", limit),
            ).fetchall()
        return [{"content": r[0], "session": r[1], "ts": r[2]} for r in rows]

    def recent(self, limit: int = 10) -> List[Dict]:
        rows = self._conn.execute(
            "SELECT content, session, ts FROM memories ORDER BY rowid DESC LIMIT ?",
            (limit,),
        ).fetchall()
        return [{"content": r[0], "session": r[1], "ts": r[2]} for r in rows]

    @staticmethod
    def _safe_fts(query: str) -> str:
        return re.sub(r'["\*\^\+\-\(\)\{\}\[\]:]', " ", query).strip()
