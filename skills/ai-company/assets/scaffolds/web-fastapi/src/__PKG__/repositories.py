from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Protocol

from __PKG__.models import ContactIn


class MessageRepository(Protocol):
    def add(self, contact: ContactIn) -> int: ...

    def count(self) -> int: ...


class SqliteMessageRepository:
    def __init__(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        self.path = path
        with self._connect() as conn:
            conn.execute(
                "CREATE TABLE IF NOT EXISTS messages ("
                " id INTEGER PRIMARY KEY AUTOINCREMENT,"
                " name TEXT NOT NULL, email TEXT NOT NULL, message TEXT NOT NULL,"
                " created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP)"
            )

    def _connect(self) -> sqlite3.Connection:
        return sqlite3.connect(self.path, timeout=5)

    def add(self, contact: ContactIn) -> int:
        with self._connect() as conn:
            cursor = conn.execute(
                "INSERT INTO messages (name, email, message) VALUES (?, ?, ?)",
                (contact.name, contact.email, contact.message),
            )
            return int(cursor.lastrowid or 0)

    def count(self) -> int:
        with self._connect() as conn:
            return int(conn.execute("SELECT COUNT(*) FROM messages").fetchone()[0])
