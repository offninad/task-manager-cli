"""Business logic — sits between the CLI and the repository."""

from __future__ import annotations

from datetime import date, datetime
from typing import List, Optional

from .database import TaskRepository
from .models import Priority, Status, Task


class TaskNotFoundError(Exception):
    pass


class TaskManager:
    def __init__(self, repository: TaskRepository) -> None:
        self.repository = repository

    # ---- create -----------------------------------------------------------

    def create_task(
        self,
        title: str,
        description: str = "",
        priority: str = "medium",
        due_date: Optional[str] = None,
    ) -> Task:
        title = title.strip()
        if not title:
            raise ValueError("title must not be empty")
        task = Task(
            id=None,
            title=title,
            description=description,
            priority=Priority.parse(priority),
            due_date=date.fromisoformat(due_date) if due_date else None,
            status=Status.OPEN,
        )
        task.id = self.repository.add(task)
        return task

    # ---- read -------------------------------------------------------------

    def get_task(self, task_id: int) -> Task:
        task = self.repository.get(task_id)
        if task is None:
            raise TaskNotFoundError(f"task {task_id} not found")
        return task

    def list_tasks(
        self,
        priority: Optional[str] = None,
        status: Optional[str] = None,
        overdue_only: bool = False,
    ) -> List[Task]:
        priority_value = Priority.parse(priority).value if priority else None
        status_value = Status(status).value if status else None
        tasks = self.repository.list(priority=priority_value, status=status_value)
        if overdue_only:
            tasks = [t for t in tasks if t.is_overdue()]
        return tasks

    # ---- update -----------------------------------------------------------

    def update_task(
        self,
        task_id: int,
        *,
        title: Optional[str] = None,
        description: Optional[str] = None,
        priority: Optional[str] = None,
        due_date: Optional[str] = None,
        clear_due_date: bool = False,
    ) -> Task:
        task = self.get_task(task_id)
        if title is not None:
            if not title.strip():
                raise ValueError("title must not be empty")
            task.title = title.strip()
        if description is not None:
            task.description = description
        if priority is not None:
            task.priority = Priority.parse(priority)
        if clear_due_date:
            task.due_date = None
        elif due_date is not None:
            task.due_date = date.fromisoformat(due_date)
        task.updated_at = datetime.now()
        if not self.repository.update(task):
            raise TaskNotFoundError(f"task {task_id} not found during update")
        return task

    def complete_task(self, task_id: int) -> Task:
        task = self.get_task(task_id)
        task.status = Status.DONE
        task.updated_at = datetime.now()
        self.repository.update(task)
        return task

    def reopen_task(self, task_id: int) -> Task:
        task = self.get_task(task_id)
        task.status = Status.OPEN
        task.updated_at = datetime.now()
        self.repository.update(task)
        return task

    # ---- delete -----------------------------------------------------------

    def delete_task(self, task_id: int) -> None:
        if not self.repository.delete(task_id):
            raise TaskNotFoundError(f"task {task_id} not found")
