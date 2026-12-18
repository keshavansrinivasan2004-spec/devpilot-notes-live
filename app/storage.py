"""SQLite persistence layer for QuickNotes Live."""

from __future__ import annotations

import json
import sqlite3
import uuid
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from app.validators import validate_priority, validate_tags, validate_title


@dataclass
class Note:
    """Single note record stored in SQLite."""

    id: str
    title: str
    body: str
    priority: str
    tags: list[str]
    done: bool
    created_at: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


class NotesStore:
    """Thread-safe parameterized SQLite repository for QuickNotes."""

    def __init__(self, db_path: Path | str = "notes.db") -> None:
        self.db_path = Path(db_path)
        self._init_db()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(str(self.db_path), timeout=10.0)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self) -> None:
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS notes (
                    id TEXT PRIMARY KEY,
                    title TEXT NOT NULL,
                    body TEXT NOT NULL DEFAULT '',
                    priority TEXT NOT NULL DEFAULT 'medium',
                    tags_json TEXT NOT NULL DEFAULT '[]',
                    done INTEGER NOT NULL DEFAULT 0,
                    created_at TEXT NOT NULL
                )
                """
            )
            conn.commit()

    def _row_to_note(self, row: sqlite3.Row) -> Note:
        return Note(
            id=row["id"],
            title=row["title"],
            body=row["body"],
            priority=row["priority"],
            tags=json.loads(row["tags_json"] or "[]"),
            done=bool(row["done"]),
            created_at=row["created_at"],
        )

    def add_note(
        self,
        title: str,
        body: str = "",
        priority: str = "medium",
        tags: list[str] | str | None = None,
    ) -> Note:
        """Validate and persist a new note."""
        clean_title = validate_title(title)
        clean_priority = validate_priority(priority)
        clean_tags = validate_tags(tags)
        note_id = uuid.uuid4().hex[:10]
        created_at = _utc_now()

        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO notes (id, title, body, priority, tags_json, done, created_at)
                VALUES (?, ?, ?, ?, ?, 0, ?)
                """,
                (note_id, clean_title, body.strip(), clean_priority, json.dumps(clean_tags), created_at),
            )
            conn.commit()

        return Note(
            id=note_id,
            title=clean_title,
            body=body.strip(),
            priority=clean_priority,
            tags=clean_tags,
            done=False,
            created_at=created_at,
        )

    def list_notes(self, query: str = "", priority: str = "") -> list[Note]:
        """Return notes filtered by optional search query and priority."""
        sql = "SELECT * FROM notes WHERE 1=1"
        params: list[Any] = []
        if priority.strip():
            clean_priority = validate_priority(priority)
            sql += " AND priority = ?"
            params.append(clean_priority)
        if query.strip():
            like = f"%{query.strip()}%"
            sql += " AND (title LIKE ? OR body LIKE ? OR tags_json LIKE ?)"
            params.extend([like, like, like])
        sql += " ORDER BY done ASC, created_at DESC"

        with self._connect() as conn:
            rows = conn.execute(sql, params).fetchall()
        return [self._row_to_note(r) for r in rows]

    def toggle_done(self, note_id: str) -> Note | None:
        """Flip the completed status of a note by ID."""
        with self._connect() as conn:
            row = conn.execute("SELECT * FROM notes WHERE id = ?", (note_id,)).fetchone()
            if row is None:
                return None
            new_done = 0 if row["done"] else 1
            conn.execute("UPDATE notes SET done = ? WHERE id = ?", (new_done, note_id))
            conn.commit()
            updated = conn.execute("SELECT * FROM notes WHERE id = ?", (note_id,)).fetchone()
        return self._row_to_note(updated) if updated else None

    def delete_note(self, note_id: str) -> bool:
        """Delete a note by ID and return whether a row was removed."""
        with self._connect() as conn:
            cur = conn.execute("DELETE FROM notes WHERE id = ?", (note_id,))
            conn.commit()
            return cur.rowcount > 0

    def get_stats(self) -> dict[str, int]:
        """Compute summary counts for the dashboard header."""
        notes = self.list_notes()
        total = len(notes)
        completed = sum(1 for n in notes if n.done)
        return {
            "total": total,
            "completed": completed,
            "pending": total - completed,
        }
