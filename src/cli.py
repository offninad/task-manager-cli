"""Argparse-based CLI — pure presentation layer."""

from __future__ import annotations

import argparse
import sys
from typing import List

from .database import TaskRepository
from .manager import TaskManager, TaskNotFoundError
from .models import Task


# ---- formatting ----------------------------------------------------------

def _fmt_due(task: Task) -> str:
    if task.due_date is None:
        return "—"
    suffix = " (OVERDUE)" if task.is_overdue() else ""
    return task.due_date.isoformat() + suffix


def _fmt_status_marker(task: Task) -> str:
    return "[x]" if task.status.value == "done" else "[ ]"


def render_table(tasks: List[Task]) -> str:
    if not tasks:
        return "No tasks found."
    header = f"{'ID':>3}  {'':3} {'PRIORITY':<8} {'DUE':<22} TITLE"
    rows = [header, "-" * len(header)]
    for t in tasks:
        rows.append(
            f"{t.id:>3}  {_fmt_status_marker(t):3} "
            f"{t.priority.value:<8} {_fmt_due(t):<22} {t.title}"
        )
    return "\n".join(rows)


def render_detail(task: Task) -> str:
    return (
        f"Task #{task.id}\n"
        f"  Title:       {task.title}\n"
        f"  Description: {task.description or '—'}\n"
        f"  Priority:    {task.priority.value}\n"
        f"  Due:         {_fmt_due(task)}\n"
        f"  Status:      {task.status.value}\n"
        f"  Created:     {task.created_at.isoformat(timespec='seconds')}\n"
        f"  Updated:     {task.updated_at.isoformat(timespec='seconds')}"
    )


# ---- argparse setup ------------------------------------------------------

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="task-manager",
        description="Terminal-based task manager backed by SQLite.",
    )
    parser.add_argument("--db", default="tasks.db", help="Path to SQLite DB file.")
    sub = parser.add_subparsers(dest="command", required=True)

    # add
    p_add = sub.add_parser("add", help="Add a new task.")
    p_add.add_argument("title")
    p_add.add_argument("--description", "-d", default="")
    p_add.add_argument("--priority", "-p", default="medium",
                       choices=["low", "medium", "high"])
    p_add.add_argument("--due", help="Due date YYYY-MM-DD")

    # list
    p_list = sub.add_parser("list", help="List tasks.")
    p_list.add_argument("--priority", choices=["low", "medium", "high"])
    p_list.add_argument("--status", choices=["open", "done"])
    p_list.add_argument("--overdue", action="store_true",
                        help="Show only tasks past their due date.")

    # show
    p_show = sub.add_parser("show", help="Show details of a single task.")
    p_show.add_argument("id", type=int)

    # update
    p_upd = sub.add_parser("update", help="Update fields on a task.")
    p_upd.add_argument("id", type=int)
    p_upd.add_argument("--title")
    p_upd.add_argument("--description")
    p_upd.add_argument("--priority", choices=["low", "medium", "high"])
    p_upd.add_argument("--due")
    p_upd.add_argument("--clear-due", action="store_true",
                       help="Remove the due date from the task.")

    # complete / reopen
    p_done = sub.add_parser("complete", help="Mark a task as done.")
    p_done.add_argument("id", type=int)

    p_reopen = sub.add_parser("reopen", help="Re-open a completed task.")
    p_reopen.add_argument("id", type=int)

    # delete
    p_del = sub.add_parser("delete", help="Delete a task by id.")
    p_del.add_argument("id", type=int)

    return parser


# ---- dispatch ------------------------------------------------------------

class TaskCLI:
    def __init__(self, manager: TaskManager) -> None:
        self.manager = manager

    def dispatch(self, args: argparse.Namespace) -> int:
        try:
            handler = getattr(self, f"cmd_{args.command}")
        except AttributeError:
            print(f"Unknown command: {args.command}", file=sys.stderr)
            return 2
        try:
            return handler(args)
        except TaskNotFoundError as exc:
            print(f"Error: {exc}", file=sys.stderr)
            return 1
        except ValueError as exc:
            print(f"Error: {exc}", file=sys.stderr)
            return 1

    # commands --------------------------------------------------------------

    def cmd_add(self, args) -> int:
        task = self.manager.create_task(
            title=args.title,
            description=args.description,
            priority=args.priority,
            due_date=args.due,
        )
        print(f"Created task #{task.id}: {task.title}")
        return 0

    def cmd_list(self, args) -> int:
        tasks = self.manager.list_tasks(
            priority=args.priority,
            status=args.status,
            overdue_only=args.overdue,
        )
        print(render_table(tasks))
        return 0

    def cmd_show(self, args) -> int:
        task = self.manager.get_task(args.id)
        print(render_detail(task))
        return 0

    def cmd_update(self, args) -> int:
        task = self.manager.update_task(
            args.id,
            title=args.title,
            description=args.description,
            priority=args.priority,
            due_date=args.due,
            clear_due_date=args.clear_due,
        )
        print(f"Updated task #{task.id}.")
        print(render_detail(task))
        return 0

    def cmd_complete(self, args) -> int:
        task = self.manager.complete_task(args.id)
        print(f"Marked task #{task.id} as done.")
        return 0

    def cmd_reopen(self, args) -> int:
        task = self.manager.reopen_task(args.id)
        print(f"Re-opened task #{task.id}.")
        return 0

    def cmd_delete(self, args) -> int:
        self.manager.delete_task(args.id)
        print(f"Deleted task #{args.id}.")
        return 0


def main(argv=None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    repo = TaskRepository(args.db)
    cli = TaskCLI(TaskManager(repo))
    return cli.dispatch(args)
