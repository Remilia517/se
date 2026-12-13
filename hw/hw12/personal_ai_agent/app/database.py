import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Any
from .config import DATABASE_PATH

class Database:
    def __init__(self, path: Path = DATABASE_PATH):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

    def connect(self):
        conn = sqlite3.connect(self.path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self):
        with self.connect() as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id TEXT NOT NULL,
                    role TEXT NOT NULL,
                    content TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
            """)
            conn.execute("""
                CREATE INDEX IF NOT EXISTS idx_messages_session
                ON messages(session_id, id)
            """)
            conn.execute("""
                CREATE TABLE IF NOT EXISTS memories (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id TEXT NOT NULL,
                    content TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
            """)
            conn.execute("""
                CREATE INDEX IF NOT EXISTS idx_memories_user
                ON memories(user_id, id)
            """)

    def add_message(self, session_id: str, role: str, content: str):
        with self.connect() as conn:
            conn.execute(
                "INSERT INTO messages(session_id, role, content, created_at) VALUES (?, ?, ?, ?)",
                (session_id, role, content, datetime.utcnow().isoformat())
            )

    def get_recent_messages(self, session_id: str, limit: int = 12) -> list[dict[str, str]]:
        with self.connect() as conn:
            rows = conn.execute(
                "SELECT role, content FROM messages WHERE session_id=? ORDER BY id DESC LIMIT ?",
                (session_id, limit)
            ).fetchall()
        return [{"role": row["role"], "content": row["content"]} for row in reversed(rows)]

    def clear_session(self, session_id: str):
        with self.connect() as conn:
            conn.execute("DELETE FROM messages WHERE session_id=?", (session_id,))

    def save_memory(self, user_id: str, content: str):
        content = content.strip()
        if not content:
            raise ValueError("記憶內容不可為空")
        with self.connect() as conn:
            conn.execute(
                "INSERT INTO memories(user_id, content, created_at) VALUES (?, ?, ?)",
                (user_id, content, datetime.utcnow().isoformat())
            )

    def get_memories(self, user_id: str, limit: int = 10) -> list[str]:
        with self.connect() as conn:
            rows = conn.execute(
                "SELECT content FROM memories WHERE user_id=? ORDER BY id DESC LIMIT ?",
                (user_id, limit)
            ).fetchall()
        return [row["content"] for row in reversed(rows)]
