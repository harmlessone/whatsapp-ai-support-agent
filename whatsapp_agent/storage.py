from __future__ import annotations

import json
import sqlite3
import threading
from datetime import datetime
from pathlib import Path
from typing import Any

from .models import Conversation, ConversationStatus, Intent, utc_now


class SqliteStore:
    def __init__(self, path: str) -> None:
        self.path = path
        self._lock = threading.RLock()
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        self._initialize()

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.path, timeout=5)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA journal_mode=WAL")
        connection.execute("PRAGMA foreign_keys=ON")
        return connection

    def _initialize(self) -> None:
        with self._connect() as connection:
            connection.executescript(
                """
                CREATE TABLE IF NOT EXISTS processed_messages (
                    message_id TEXT PRIMARY KEY,
                    sender_hash TEXT NOT NULL,
                    processed_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS conversations (
                    sender_id TEXT PRIMARY KEY,
                    status TEXT NOT NULL,
                    last_intent TEXT,
                    message_count INTEGER NOT NULL,
                    updated_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS events (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    sender_id TEXT NOT NULL,
                    event_type TEXT NOT NULL,
                    payload TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );
                CREATE INDEX IF NOT EXISTS idx_events_sender ON events(sender_id, id);
                """
            )

    def claim_message(self, message_id: str, sender_hash: str) -> bool:
        with self._lock, self._connect() as connection:
            try:
                connection.execute(
                    "INSERT INTO processed_messages VALUES (?, ?, ?)",
                    (message_id, sender_hash, utc_now().isoformat()),
                )
            except sqlite3.IntegrityError:
                return False
        return True

    def get_conversation(self, sender_id: str) -> Conversation:
        with self._connect() as connection:
            row = connection.execute(
                "SELECT * FROM conversations WHERE sender_id = ?", (sender_id,)
            ).fetchone()
        if row is None:
            return Conversation(sender_id=sender_id)
        return Conversation(
            sender_id=row["sender_id"],
            status=ConversationStatus(row["status"]),
            last_intent=Intent(row["last_intent"]) if row["last_intent"] else None,
            message_count=row["message_count"],
            updated_at=datetime.fromisoformat(row["updated_at"]),
        )

    def save_conversation(self, conversation: Conversation) -> None:
        with self._lock, self._connect() as connection:
            connection.execute(
                """
                INSERT INTO conversations VALUES (?, ?, ?, ?, ?)
                ON CONFLICT(sender_id) DO UPDATE SET
                    status=excluded.status,
                    last_intent=excluded.last_intent,
                    message_count=excluded.message_count,
                    updated_at=excluded.updated_at
                """,
                (
                    conversation.sender_id,
                    conversation.status.value,
                    conversation.last_intent.value if conversation.last_intent else None,
                    conversation.message_count,
                    conversation.updated_at.isoformat(),
                ),
            )

    def append_event(self, sender_id: str, event_type: str, payload: dict[str, Any]) -> None:
        with self._lock, self._connect() as connection:
            connection.execute(
                "INSERT INTO events(sender_id, event_type, payload, created_at) VALUES (?, ?, ?, ?)",
                (sender_id, event_type, json.dumps(payload, sort_keys=True), utc_now().isoformat()),
            )

    def event_count(self, sender_id: str) -> int:
        with self._connect() as connection:
            row = connection.execute(
                "SELECT COUNT(*) AS count FROM events WHERE sender_id = ?", (sender_id,)
            ).fetchone()
        return int(row["count"])
