"""Integration tests for the add task flow."""

import pytest
from io import StringIO
from unittest.mock import patch
from src.models.priority import Priority
from src.services.task_service import TaskService
from src.cli.handlers import handle_add_task


class TestAddTaskFlow:
    """Integration tests for adding tasks."""

    def test_add_task_with_title_only(self, task_service: TaskService) -> None:
        """Add a task with just a title (all optional fields skipped)."""
        # title, description, priority, tags, due_date, recurrence
        inputs = ["Buy groceries", "", "", "", "", ""]

        with patch("builtins.input", side_effect=inputs):
            with patch("sys.stdout", new_callable=StringIO) as mock_stdout:
                handle_add_task(task_service)

        output = mock_stdout.getvalue()
        assert "Task created successfully!" in output
        assert "(ID: 1)" in output

        tasks = task_service.get_all_tasks()
        assert len(tasks) == 1
        assert tasks[0].title == "Buy groceries"
        assert tasks[0].description is None
        assert tasks[0].priority == Priority.MEDIUM
        assert tasks[0].tags == []
        assert tasks[0].due_date is None

    def test_add_task_with_description(self, task_service: TaskService) -> None:
        """Add a task with title and description."""
        inputs = ["Buy groceries", "Milk, eggs, bread", "", "", "", ""]

        with patch("builtins.input", side_effect=inputs):
            with patch("sys.stdout", new_callable=StringIO) as mock_stdout:
                handle_add_task(task_service)

        output = mock_stdout.getvalue()
        assert "Task created successfully!" in output

        tasks = task_service.get_all_tasks()
        assert tasks[0].description == "Milk, eggs, bread"

    def test_add_task_with_priority(self, task_service: TaskService) -> None:
        """Add a task with priority set to high."""
        inputs = ["Urgent task", "", "high", "", "", ""]

        with patch("builtins.input", side_effect=inputs):
            with patch("sys.stdout", new_callable=StringIO) as mock_stdout:
                handle_add_task(task_service)

        output = mock_stdout.getvalue()
        assert "Task created successfully!" in output
        tasks = task_service.get_all_tasks()
        assert tasks[0].priority == Priority.HIGH

    def test_add_task_default_priority_medium(self, task_service: TaskService) -> None:
        """Empty priority defaults to medium."""
        inputs = ["Task", "", "", "", "", ""]

        with patch("builtins.input", side_effect=inputs):
            with patch("sys.stdout"):
                handle_add_task(task_service)

        tasks = task_service.get_all_tasks()
        assert tasks[0].priority == Priority.MEDIUM

    def test_add_task_with_tags(self, task_service: TaskService) -> None:
        """Add a task with tags."""
        inputs = ["Work task", "", "", "work, urgent", "", ""]

        with patch("builtins.input", side_effect=inputs):
            with patch("sys.stdout", new_callable=StringIO) as mock_stdout:
                handle_add_task(task_service)

        output = mock_stdout.getvalue()
        assert "Task created successfully!" in output
        tasks = task_service.get_all_tasks()
        assert tasks[0].tags == ["work", "urgent"]

    def test_add_task_with_due_date(self, task_service: TaskService) -> None:
        """Add a task with a due date."""
        inputs = ["Task", "", "", "", "2026-03-15", ""]

        with patch("builtins.input", side_effect=inputs):
            with patch("sys.stdout", new_callable=StringIO) as mock_stdout:
                handle_add_task(task_service)

        output = mock_stdout.getvalue()
        assert "Task created successfully!" in output
        tasks = task_service.get_all_tasks()
        assert tasks[0].due_date is not None
        assert str(tasks[0].due_date) == "2026-03-15"

    def test_add_task_invalid_due_date(self, task_service: TaskService, capsys) -> None:
        """Invalid due date shows error."""
        inputs = ["Task", "", "", "", "not-a-date"]

        with patch("builtins.input", side_effect=inputs):
            handle_add_task(task_service)

        output = capsys.readouterr().out
        assert "Invalid date format" in output

    def test_add_task_all_fields(self, task_service: TaskService) -> None:
        """Add a task with all fields populated."""
        inputs = ["Full task", "With all details", "high", "work, project", "2026-04-01", ""]

        with patch("builtins.input", side_effect=inputs):
            with patch("sys.stdout", new_callable=StringIO) as mock_stdout:
                handle_add_task(task_service)

        output = mock_stdout.getvalue()
        assert "Task created successfully!" in output

        tasks = task_service.get_all_tasks()
        assert tasks[0].title == "Full task"
        assert tasks[0].description == "With all details"
        assert tasks[0].priority == Priority.HIGH
        assert tasks[0].tags == ["work", "project"]
        assert str(tasks[0].due_date) == "2026-04-01"

    def test_add_task_empty_title_retry(self, task_service: TaskService) -> None:
        """Empty title prompts for retry."""
        inputs = ["", "   ", "Buy groceries", "", "", "", "", ""]

        with patch("builtins.input", side_effect=inputs):
            with patch("sys.stdout", new_callable=StringIO) as mock_stdout:
                handle_add_task(task_service)

        output = mock_stdout.getvalue()
        assert "Title cannot be empty" in output
        assert "Task created successfully!" in output

    def test_add_multiple_tasks_sequential_ids(self, task_service: TaskService) -> None:
        """Multiple tasks get sequential IDs."""
        for i, title in enumerate(["Task 1", "Task 2", "Task 3"], start=1):
            inputs = [title, "", "", "", "", ""]
            with patch("builtins.input", side_effect=inputs):
                with patch("sys.stdout", new_callable=StringIO) as mock_stdout:
                    handle_add_task(task_service)

                output = mock_stdout.getvalue()
                assert f"(ID: {i})" in output

    def test_add_task_strips_whitespace(self, task_service: TaskService) -> None:
        """Title and description whitespace is stripped."""
        inputs = ["  Buy groceries  ", "  Milk, eggs  ", "", "", "", ""]

        with patch("builtins.input", side_effect=inputs):
            with patch("sys.stdout"):
                handle_add_task(task_service)

        tasks = task_service.get_all_tasks()
        assert tasks[0].title == "Buy groceries"
        assert tasks[0].description == "Milk, eggs"


class TestAddTaskWithRecurrence:
    """Integration tests for adding tasks with recurrence."""

    def test_add_task_with_daily_recurrence(self, task_service: TaskService) -> None:
        """Add a task with daily recurrence."""
        inputs = ["Take vitamins", "", "", "", "2026-03-15", "daily"]

        with patch("builtins.input", side_effect=inputs):
            with patch("sys.stdout", new_callable=StringIO) as mock_stdout:
                handle_add_task(task_service)

        output = mock_stdout.getvalue()
        assert "Task created successfully!" in output
        assert "Recurrence: Daily" in output

        tasks = task_service.get_all_tasks()
        assert tasks[0].is_recurring
        assert tasks[0].recurrence_display == "Daily"

    def test_add_task_with_weekly_recurrence(self, task_service: TaskService) -> None:
        """Add a task with weekly recurrence."""
        inputs = ["Weekly meeting", "", "", "", "2026-03-15", "weekly"]

        with patch("builtins.input", side_effect=inputs):
            with patch("sys.stdout", new_callable=StringIO) as mock_stdout:
                handle_add_task(task_service)

        output = mock_stdout.getvalue()
        assert "Task created successfully!" in output
        assert "Recurrence: Weekly" in output

    def test_add_task_with_monthly_recurrence(self, task_service: TaskService) -> None:
        """Add a task with monthly recurrence."""
        inputs = ["Monthly review", "", "", "", "2026-03-15", "monthly"]

        with patch("builtins.input", side_effect=inputs):
            with patch("sys.stdout", new_callable=StringIO) as mock_stdout:
                handle_add_task(task_service)

        output = mock_stdout.getvalue()
        assert "Recurrence: Monthly" in output

    def test_add_task_with_custom_recurrence(self, task_service: TaskService) -> None:
        """Add a task with custom 'every N days' recurrence."""
        inputs = ["Check plants", "", "", "", "2026-03-15", "every 3 days"]

        with patch("builtins.input", side_effect=inputs):
            with patch("sys.stdout", new_callable=StringIO) as mock_stdout:
                handle_add_task(task_service)

        output = mock_stdout.getvalue()
        assert "Recurrence: Every 3 days" in output

    def test_add_task_no_recurrence(self, task_service: TaskService) -> None:
        """Skipping recurrence creates a non-recurring task."""
        inputs = ["One-time task", "", "", "", "2026-03-15", ""]

        with patch("builtins.input", side_effect=inputs):
            with patch("sys.stdout", new_callable=StringIO) as mock_stdout:
                handle_add_task(task_service)

        tasks = task_service.get_all_tasks()
        assert not tasks[0].is_recurring

    def test_add_recurring_task_without_due_date(self, task_service: TaskService) -> None:
        """Recurring task without due date shows error."""
        inputs = ["Task", "", "", "", "", "daily"]

        with patch("builtins.input", side_effect=inputs):
            with patch("sys.stdout", new_callable=StringIO) as mock_stdout:
                handle_add_task(task_service)

        output = mock_stdout.getvalue()
        assert "require a due date" in output

    def test_add_task_invalid_recurrence(self, task_service: TaskService) -> None:
        """Invalid recurrence string shows error."""
        inputs = ["Task", "", "", "", "2026-03-15", "biweekly"]

        with patch("builtins.input", side_effect=inputs):
            with patch("sys.stdout", new_callable=StringIO) as mock_stdout:
                handle_add_task(task_service)

        output = mock_stdout.getvalue()
        assert "Invalid recurrence" in output

    def test_add_task_with_due_time(self, task_service: TaskService) -> None:
        """Add a task with date and time."""
        inputs = ["Meeting", "", "", "", "2026-03-15 14:30", ""]

        with patch("builtins.input", side_effect=inputs):
            with patch("sys.stdout", new_callable=StringIO) as mock_stdout:
                handle_add_task(task_service)

        output = mock_stdout.getvalue()
        assert "Task created successfully!" in output

        tasks = task_service.get_all_tasks()
        assert str(tasks[0].due_date) == "2026-03-15"
        from datetime import time
        assert tasks[0].due_time == time(14, 30)
