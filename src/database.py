"""SQLite-backed repository for Task objects."""

from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from typing import Iterator, List, Optional

from .models import Task


SCHEMA = """
CREATE TABLE IF NOT EXISTS tasks (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    title       TEXT    NOT NULL,
    description TEXT    NOT NULL DEFAULT '',
    priority    TEXT    NOT NULL CHECK(priority IN ('low','medium','high')),
    due_date    TEXT,
    status      TEXT    NOT NULL CHECK(status   IN ('open','done')),
    created_at  TEXT    NOT NULL,
    updated_at  TEXT    NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_tasks_status   ON tasks(status);
CREATE INDEX IF NOT EXISTS idx_tasks_priority ON tasks(priority);
CREATE INDEX IF NOT EXISTS idx_tasks_due_date ON tasks(due_date);
"""


class TaskRepository:
    """Thin DAO around SQLite. Owns the connection lifecycle."""

    def __init__(self, db_path: str) -> None:
        self.db_path = db_path
        self._init_schema()

    # ---- internals --------------------------------------------------------

    @contextmanager
    def _connect(self) -> Iterator[sqlite3.Connection]:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        finally:
            conn.close()

    def _init_schema(self) -> None:
        with self._connect() as conn:
            conn.executescript(SCHEMA)

    # ---- CRUD -------------------------------------------------------------

    def add(self, task: Task) -> int:
        with self._connect() as conn:
            cur = conn.execute(
                """INSERT INTO tasks
                   (title, description, priority, due_date, status, created_at, updated_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?)""",
                task.to_row(),
            )
            return int(cur.lastrowid)

    def get(self, task_id: int) -> Optional[Task]:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM tasks WHERE id = ?", (task_id,)
            ).fetchone()
            return Task.from_row(row) if row else None

    def list(
        self,
        priority: Optional[str] = None,
        status: Optional[str] = None,
    ) -> List[Task]:
        query = "SELECT * FROM tasks WHERE 1=1"
        params: list = []
        if priority is not None:
            query += " AND priority = ?"
            params.append(priority)
        if status is not None:
            query += " AND status = ?"
            params.append(status)
        # Order: not-done first, then by due_date (NULLs last), then priority.
        query += (
            " ORDER BY (status='done') ASC,"
            " (due_date IS NULL) ASC,"
            " due_date ASC,"
            " CASE priority WHEN 'high' THEN 0 WHEN 'medium' THEN 1 ELSE 2 END ASC,"
            " id ASC"
        )
        with self._connect() as conn:
            rows = conn.execute(query, params).fetchall()
            return [Task.from_row(r) for r in rows]

    def update(self, task: Task) -> bool:
        if task.id is None:
            raise ValueError("cannot update a Task without an id")
        with self._connect() as conn:
            cur = conn.execute(
                """UPDATE tasks SET
                       title = ?, description = ?, priority = ?, due_date = ?,
                       status = ?, created_at = ?, updated_at = ?
                   WHERE id = ?""",
                (*task.to_row(), task.id),
            )
            return cur.rowcount > 0

    def delete(self, task_id: int) -> bool:
        with self._connect() as conn:
            cur = conn.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
            return cur.rowcount > 0
