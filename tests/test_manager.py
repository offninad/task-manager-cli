"""End-to-end tests against an in-memory-style temp SQLite db."""

import os
import tempfile
import unittest
from datetime import date, timedelta

from src.database import TaskRepository
from src.manager import TaskManager, TaskNotFoundError


class TestTaskManager(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()
        self.db_path = os.path.join(self.tmpdir.name, "test.db")
        self.manager = TaskManager(TaskRepository(self.db_path))

    def tearDown(self):
        self.tmpdir.cleanup()

    def test_create_and_get(self):
        t = self.manager.create_task("Write report", priority="high",
                                     due_date="2026-12-31")
        fetched = self.manager.get_task(t.id)
        self.assertEqual(fetched.title, "Write report")
        self.assertEqual(fetched.priority.value, "high")
        self.assertEqual(fetched.due_date, date(2026, 12, 31))

    def test_create_empty_title_rejected(self):
        with self.assertRaises(ValueError):
            self.manager.create_task("   ")

    def test_invalid_priority_rejected(self):
        with self.assertRaises(ValueError):
            self.manager.create_task("Hello", priority="urgent")

    def test_list_filters(self):
        self.manager.create_task("a", priority="low")
        self.manager.create_task("b", priority="high")
        self.manager.create_task("c", priority="high")
        highs = self.manager.list_tasks(priority="high")
        self.assertEqual(len(highs), 2)
        self.assertTrue(all(t.priority.value == "high" for t in highs))

    def test_overdue_filter(self):
        past = (date.today() - timedelta(days=1)).isoformat()
        future = (date.today() + timedelta(days=5)).isoformat()
        self.manager.create_task("late", due_date=past)
        self.manager.create_task("soon", due_date=future)
        overdue = self.manager.list_tasks(overdue_only=True)
        self.assertEqual(len(overdue), 1)
        self.assertEqual(overdue[0].title, "late")

    def test_update_and_complete(self):
        t = self.manager.create_task("draft", priority="medium")
        updated = self.manager.update_task(t.id, title="final", priority="high")
        self.assertEqual(updated.title, "final")
        self.assertEqual(updated.priority.value, "high")
        done = self.manager.complete_task(t.id)
        self.assertEqual(done.status.value, "done")

    def test_delete(self):
        t = self.manager.create_task("to-go")
        self.manager.delete_task(t.id)
        with self.assertRaises(TaskNotFoundError):
            self.manager.get_task(t.id)

    def test_delete_unknown_raises(self):
        with self.assertRaises(TaskNotFoundError):
            self.manager.delete_task(9999)

    def test_clear_due_date(self):
        t = self.manager.create_task("x", due_date="2026-01-01")
        cleared = self.manager.update_task(t.id, clear_due_date=True)
        self.assertIsNone(cleared.due_date)


if __name__ == "__main__":
    unittest.main()
