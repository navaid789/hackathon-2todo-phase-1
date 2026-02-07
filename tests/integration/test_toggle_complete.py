"""Integration tests for the toggle complete flow."""

import pytest
from datetime import date, timedelta
from io import StringIO
from unittest.mock import patch
from src.models.recurrence import RecurrencePattern, RecurrenceType
from src.services.task_service import TaskService
from src.cli.handlers import handle_toggle_complete


class TestToggleCompleteFlow:
    """Integration tests for toggling task completion."""

    def test_toggle_incomplete_to_complete(self, populated_service: TaskService) -> None:
        """Toggle an incomplete task to complete."""
        inputs = ["1"]

        with patch("builtins.input", side_effect=inputs):
            with patch("sys.stdout", new_callable=StringIO) as mock_stdout:
                handle_toggle_complete(populated_service)

        output = mock_stdout.getvalue()
        assert "marked as complete" in output
        assert "Buy groceries" in output

        # Verify task is now complete
        task = populated_service.get_task(1)
        assert task.completed is True

    def test_toggle_complete_to_incomplete(self, populated_service: TaskService) -> None:
        """Toggle a complete task back to incomplete."""
        populated_service.toggle_complete(1)  # First complete it

        inputs = ["1"]
        with patch("builtins.input", side_effect=inputs):
            with patch("sys.stdout", new_callable=StringIO) as mock_stdout:
                handle_toggle_complete(populated_service)

        output = mock_stdout.getvalue()
        assert "marked as incomplete" in output

        # Verify task is now incomplete
        task = populated_service.get_task(1)
        assert task.completed is False

    def test_toggle_nonexistent_task(self, task_service: TaskService) -> None:
        """Toggle nonexistent task shows error."""
        inputs = ["999"]

        with patch("builtins.input", side_effect=inputs):
            with patch("sys.stdout", new_callable=StringIO) as mock_stdout:
                handle_toggle_complete(task_service)

        output = mock_stdout.getvalue()
        assert "Error" in output
        assert "999" in output
        assert "not found" in output

    def test_toggle_invalid_id(self, populated_service: TaskService) -> None:
        """Toggle with invalid ID shows error."""
        inputs = ["abc"]

        with patch("builtins.input", side_effect=inputs):
            with patch("sys.stdout", new_callable=StringIO) as mock_stdout:
                handle_toggle_complete(populated_service)

        output = mock_stdout.getvalue()
        assert "Error" in output
        assert "valid number" in output

    def test_toggle_negative_id(self, populated_service: TaskService) -> None:
        """Toggle with negative ID shows error."""
        inputs = ["-1"]

        with patch("builtins.input", side_effect=inputs):
            with patch("sys.stdout", new_callable=StringIO) as mock_stdout:
                handle_toggle_complete(populated_service)

        output = mock_stdout.getvalue()
        assert "Error" in output
        assert "positive number" in output


class TestToggleCompleteAutoReschedule:
    """Integration tests for auto-reschedule on recurring task completion."""

    def test_complete_recurring_task_shows_next(self, task_service: TaskService) -> None:
        """Completing a recurring task shows next occurrence message."""
        today = date.today()
        task_service.add_task(
            "Weekly meeting", due_date=today,
            recurrence=RecurrencePattern(type=RecurrenceType.WEEKLY),
        )
        inputs = ["1"]

        with patch("builtins.input", side_effect=inputs):
            with patch("sys.stdout", new_callable=StringIO) as mock_stdout:
                handle_toggle_complete(task_service)

        output = mock_stdout.getvalue()
        assert "marked as complete" in output
        assert "Next occurrence created" in output
        assert "ID: 2" in output

    def test_complete_non_recurring_no_next(self, populated_service: TaskService) -> None:
        """Completing a non-recurring task does not show next occurrence."""
        inputs = ["1"]

        with patch("builtins.input", side_effect=inputs):
            with patch("sys.stdout", new_callable=StringIO) as mock_stdout:
                handle_toggle_complete(populated_service)

        output = mock_stdout.getvalue()
        assert "marked as complete" in output
        assert "Next occurrence" not in output

    def test_complete_recurring_creates_task(self, task_service: TaskService) -> None:
        """Completing recurring task actually creates a new task in the store."""
        today = date.today()
        task_service.add_task(
            "Daily task", due_date=today,
            recurrence=RecurrencePattern(type=RecurrenceType.DAILY),
        )
        inputs = ["1"]

        with patch("builtins.input", side_effect=inputs):
            with patch("sys.stdout"):
                handle_toggle_complete(task_service)

        tasks = task_service.get_all_tasks()
        assert len(tasks) == 2
        assert tasks[0].completed is True
        assert tasks[1].completed is False
        assert tasks[1].due_date == today + timedelta(days=1)
