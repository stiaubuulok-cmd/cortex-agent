import os
import sqlite3
from datetime import datetime
from typing import Dict, List, Optional

_DB_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "data", "crons.db"
)

_INSTANCE: "CronStore | None" = None


def get_cron_store() -> "CronStore":
    global _INSTANCE
    if _INSTANCE is None:
        _INSTANCE = CronStore()
    return _INSTANCE


class CronStore:
    """Persists cron job definitions in SQLite."""

    def __init__(self, db_path: str = _DB_PATH):
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        self._conn = sqlite3.connect(db_path, check_same_thread=False)
        self._conn.execute(
            """CREATE TABLE IF NOT EXISTS crons (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                name        TEXT UNIQUE NOT NULL,
                schedule    TEXT NOT NULL,
                prompt      TEXT NOT NULL,
                enabled     INTEGER NOT NULL DEFAULT 1,
                last_run    TEXT,
                created_at  TEXT NOT NULL
            )"""
        )
        self._conn.commit()

    def add(self, name: str, schedule: str, prompt: str) -> int:
        self._conn.execute(
            "INSERT OR REPLACE INTO crons (name, schedule, prompt, enabled, created_at) "
            "VALUES (?, ?, ?, 1, ?)",
            (name, schedule, prompt, datetime.utcnow().isoformat()),
        )
        self._conn.commit()
        return self._conn.execute("SELECT last_insert_rowid()").fetchone()[0]

    def remove(self, name: str) -> bool:
        cur = self._conn.execute("DELETE FROM crons WHERE name = ?", (name,))
        self._conn.commit()
        return cur.rowcount > 0

    def list_all(self) -> List[Dict]:
        rows = self._conn.execute(
            "SELECT id, name, schedule, prompt, enabled, last_run FROM crons ORDER BY id"
        ).fetchall()
        return [
            {"id": r[0], "name": r[1], "schedule": r[2],
             "prompt": r[3], "enabled": bool(r[4]), "last_run": r[5]}
            for r in rows
        ]

    def mark_ran(self, name: str):
        self._conn.execute(
            "UPDATE crons SET last_run = ? WHERE name = ?",
            (datetime.utcnow().isoformat(), name),
        )
        self._conn.commit()

    def get(self, name: str) -> Optional[Dict]:
        row = self._conn.execute(
            "SELECT id, name, schedule, prompt, enabled, last_run FROM crons WHERE name = ?",
            (name,),
        ).fetchone()
        if row:
            return {"id": row[0], "name": row[1], "schedule": row[2],
                    "prompt": row[3], "enabled": bool(row[4]), "last_run": row[5]}
        return None
