"""Integration tests for task history view."""

from datetime import date, timedelta
from io import StringIO
from unittest.mock import patch

import pytest
from src.models.recurrence import RecurrencePattern, RecurrenceType
from src.services.task_service import TaskService
from src.cli.handlers import handle_task_history


class TestTaskHistoryFlow:
    """Integration tests for viewing recurring task history."""

    def test_history_with_completions(self, task_service: TaskService) -> None:
        """View history shows completion records."""
        today = date.today()
        task_service.add_task(
            "Daily task", due_date=today,
            recurrence=RecurrencePattern(type=RecurrenceType.DAILY),
        )
        # Complete twice to generate history
        task_service.toggle_complete(1)  # Creates ID 2
        task_service.toggle_complete(2)  # Creates ID 3

        inputs = ["1"]
        with patch("builtins.input", side_effect=inputs):
            with patch("sys.stdout", new_callable=StringIO) as mock_stdout:
                handle_task_history(task_service)

        output = mock_stdout.getvalue()
        assert "Completion History" in output
        assert "Daily task" in output
        assert "Total completions: 2" in output

    def test_history_no_completions(self, task_service: TaskService) -> None:
        """View history with no completions shows message."""
        today = date.today()
        task_service.add_task(
            "Weekly task", due_date=today,
            recurrence=RecurrencePattern(type=RecurrenceType.WEEKLY),
        )

        inputs = ["1"]
        with patch("builtins.input", side_effect=inputs):
            with patch("sys.stdout", new_callable=StringIO) as mock_stdout:
                handle_task_history(task_service)

        output = mock_stdout.getvalue()
        assert "No completion history" in output

    def test_history_non_recurring_task(self, populated_service: TaskService) -> None:
        """Non-recurring task shows not recurring message."""
        inputs = ["1"]
        with patch("builtins.input", side_effect=inputs):
            with patch("sys.stdout", new_callable=StringIO) as mock_stdout:
                handle_task_history(populated_service)

        output = mock_stdout.getvalue()
        assert "not a recurring task" in output

    def test_history_nonexistent_task(self, task_service: TaskService) -> None:
        """Nonexistent task shows error."""
        inputs = ["999"]
        with patch("builtins.input", side_effect=inputs):
            with patch("sys.stdout", new_callable=StringIO) as mock_stdout:
                handle_task_history(task_service)

        output = mock_stdout.getvalue()
        assert "Error" in output
        assert "not found" in output

    def test_history_invalid_id(self, task_service: TaskService) -> None:
        """Invalid ID shows error."""
        inputs = ["abc"]
        with patch("builtins.input", side_effect=inputs):
            with patch("sys.stdout", new_callable=StringIO) as mock_stdout:
                handle_task_history(task_service)

        output = mock_stdout.getvalue()
        assert "Error" in output
        assert "valid number" in output

    def test_history_multiple_completions(self, task_service: TaskService) -> None:
        """Multiple completions shown in history."""
        today = date.today()
        task_service.add_task(
            "Daily vitamins", due_date=today,
            recurrence=RecurrencePattern(type=RecurrenceType.DAILY),
        )
        # Complete 3 times
        task_service.toggle_complete(1)  # ID 2
        task_service.toggle_complete(2)  # ID 3
        task_service.toggle_complete(3)  # ID 4

        inputs = ["1"]
        with patch("builtins.input", side_effect=inputs):
            with patch("sys.stdout", new_callable=StringIO) as mock_stdout:
                handle_task_history(task_service)

        output = mock_stdout.getvalue()
        assert "Total completions: 3" in output
