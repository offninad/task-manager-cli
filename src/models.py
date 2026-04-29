"""Domain models — Task, Priority, Status."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime
from enum import Enum
from typing import Optional


class Priority(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"

    @classmethod
    def parse(cls, value: str) -> "Priority":
        try:
            return cls(value.lower().strip())
        except ValueError as exc:
            raise ValueError(
                f"invalid priority {value!r}; expected one of {[p.value for p in cls]}"
            ) from exc

    def rank(self) -> int:
        return {Priority.LOW: 0, Priority.MEDIUM: 1, Priority.HIGH: 2}[self]


class Status(str, Enum):
    OPEN = "open"
    DONE = "done"


@dataclass
class Task:
    id: Optional[int]
    title: str
    description: str = ""
    priority: Priority = Priority.MEDIUM
    due_date: Optional[date] = None
    status: Status = Status.OPEN
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)

    # ---- conversions ------------------------------------------------------

    def is_overdue(self, today: Optional[date] = None) -> bool:
        if self.status is Status.DONE or self.due_date is None:
            return False
        return self.due_date < (today or date.today())

    def to_row(self) -> tuple:
        """Tuple suitable for SQLite insert/update."""
        return (
            self.title,
            self.description,
            self.priority.value,
            self.due_date.isoformat() if self.due_date else None,
            self.status.value,
            self.created_at.isoformat(),
            self.updated_at.isoformat(),
        )

    @classmethod
    def from_row(cls, row) -> "Task":
        """Build a Task from a sqlite3.Row."""
        return cls(
            id=row["id"],
            title=row["title"],
            description=row["description"] or "",
            priority=Priority(row["priority"]),
            due_date=date.fromisoformat(row["due_date"]) if row["due_date"] else None,
            status=Status(row["status"]),
            created_at=datetime.fromisoformat(row["created_at"]),
            updated_at=datetime.fromisoformat(row["updated_at"]),
        )
