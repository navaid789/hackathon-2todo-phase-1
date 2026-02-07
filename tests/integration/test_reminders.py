"""Integration tests for reminder display."""

from datetime import date, time, timedelta
from io import StringIO
from unittest.mock import patch

import pytest
from src.services.reminder_service import ReminderService
from src.services.task_service import TaskService
from src.cli.reminders import display_reminders


class TestReminderDisplay:
    """Integration tests for display_reminders()."""

    def test_overdue_banner_shown(self, task_service: TaskService) -> None:
        """Overdue tasks show alert banner."""
        task_service.add_task("Overdue task", due_date=date.today() - timedelta(days=1))
        rs = ReminderService(task_service)

        with patch("sys.stdout", new_callable=StringIO) as mock_stdout:
            display_reminders(rs)

        output = mock_stdout.getvalue()
        assert "OVERDUE TASKS" in output
        assert "Overdue task" in output
        assert "!!!" in output

    def test_upcoming_banner_shown(self, task_service: TaskService) -> None:
        """Upcoming tasks show reminder banner."""
        task_service.add_task("Today task", due_date=date.today())
        rs = ReminderService(task_service)

        with patch("sys.stdout", new_callable=StringIO) as mock_stdout:
            display_reminders(rs)

        output = mock_stdout.getvalue()
        assert "UPCOMING TASKS" in output
        assert "Today task" in output

    def test_no_reminders_clean_display(self, task_service: TaskService) -> None:
        """No reminders produces no output."""
        task_service.add_task("Future task", due_date=date.today() + timedelta(days=30))
        rs = ReminderService(task_service)

        with patch("sys.stdout", new_callable=StringIO) as mock_stdout:
            display_reminders(rs)

        output = mock_stdout.getvalue()
        assert output == ""

    def test_overdue_before_upcoming(self, task_service: TaskService) -> None:
        """Overdue section appears before upcoming section."""
        today = date.today()
        task_service.add_task("Overdue task", due_date=today - timedelta(days=1))
        task_service.add_task("Today task", due_date=today)
        rs = ReminderService(task_service)

        with patch("sys.stdout", new_callable=StringIO) as mock_stdout:
            display_reminders(rs)

        output = mock_stdout.getvalue()
        overdue_pos = output.find("OVERDUE TASKS")
        upcoming_pos = output.find("UPCOMING TASKS")
        assert overdue_pos < upcoming_pos

    def test_no_tasks_clean_display(self, task_service: TaskService) -> None:
        """Empty task list produces no output."""
        rs = ReminderService(task_service)

        with patch("sys.stdout", new_callable=StringIO) as mock_stdout:
            display_reminders(rs)

        output = mock_stdout.getvalue()
        assert output == ""

    def test_completed_tasks_not_shown(self, task_service: TaskService) -> None:
        """Completed tasks don't show in reminders."""
        task_service.add_task("Done task", due_date=date.today() - timedelta(days=1))
        task_service.toggle_complete(1)
        rs = ReminderService(task_service)

        with patch("sys.stdout", new_callable=StringIO) as mock_stdout:
            display_reminders(rs)

        output = mock_stdout.getvalue()
        assert output == ""
