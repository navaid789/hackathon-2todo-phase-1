"""Integration tests for the update task flow."""

import pytest
from io import StringIO
from unittest.mock import patch
from src.models.priority import Priority
from src.services.task_service import TaskService
from src.cli.handlers import handle_update_task


class TestUpdateTaskFlow:
    """Integration tests for updating tasks."""

    def test_update_title(self, populated_service: TaskService) -> None:
        """Update task title."""
        # ID, new title, keep desc, keep priority, keep tags, keep due date, keep recurrence
        inputs = ["1", "Buy organic groceries", "", "", "", "", ""]

        with patch("builtins.input", side_effect=inputs):
            with patch("sys.stdout", new_callable=StringIO) as mock_stdout:
                handle_update_task(populated_service)

        output = mock_stdout.getvalue()
        assert "Task updated successfully" in output

        task = populated_service.get_task(1)
        assert task.title == "Buy organic groceries"
        assert task.description == "Milk, eggs, bread"

    def test_update_description(self, populated_service: TaskService) -> None:
        """Update task description."""
        inputs = ["1", "", "From farmer's market", "", "", "", ""]

        with patch("builtins.input", side_effect=inputs):
            with patch("sys.stdout", new_callable=StringIO) as mock_stdout:
                handle_update_task(populated_service)

        output = mock_stdout.getvalue()
        assert "Task updated successfully" in output

        task = populated_service.get_task(1)
        assert task.title == "Buy groceries"
        assert task.description == "From farmer's market"

    def test_update_both_fields(self, populated_service: TaskService) -> None:
        """Update both title and description."""
        inputs = ["1", "New title", "New description", "", "", "", ""]

        with patch("builtins.input", side_effect=inputs):
            with patch("sys.stdout", new_callable=StringIO) as mock_stdout:
                handle_update_task(populated_service)

        output = mock_stdout.getvalue()
        assert "Task updated successfully" in output

        task = populated_service.get_task(1)
        assert task.title == "New title"
        assert task.description == "New description"

    def test_update_priority(self, populated_service: TaskService) -> None:
        """Update task priority."""
        inputs = ["1", "", "", "high", "", "", ""]

        with patch("builtins.input", side_effect=inputs):
            with patch("sys.stdout", new_callable=StringIO) as mock_stdout:
                handle_update_task(populated_service)

        output = mock_stdout.getvalue()
        assert "Task updated successfully" in output

        task = populated_service.get_task(1)
        assert task.priority == Priority.HIGH

    def test_update_add_tags(self, populated_service: TaskService) -> None:
        """Add tags to a task."""
        # ID, keep title, keep desc, keep priority, add tags, tag input, keep due date, keep recurrence
        inputs = ["1", "", "", "", "a", "shopping, errands", "", ""]

        with patch("builtins.input", side_effect=inputs):
            with patch("sys.stdout", new_callable=StringIO) as mock_stdout:
                handle_update_task(populated_service)

        output = mock_stdout.getvalue()
        assert "Task updated successfully" in output

        task = populated_service.get_task(1)
        assert "shopping" in task.tags
        assert "errands" in task.tags

    def test_update_remove_tags(self, populated_service_with_metadata: TaskService) -> None:
        """Remove tags from a task."""
        # ID, keep title, keep desc, keep priority, remove tags, tags to remove, keep due date, keep recurrence
        inputs = ["1", "", "", "", "r", "errands", "", ""]

        with patch("builtins.input", side_effect=inputs):
            with patch("sys.stdout", new_callable=StringIO) as mock_stdout:
                handle_update_task(populated_service_with_metadata)

        output = mock_stdout.getvalue()
        assert "Task updated successfully" in output

        task = populated_service_with_metadata.get_task(1)
        assert "errands" not in task.tags
        assert "shopping" in task.tags

    def test_update_due_date(self, populated_service: TaskService) -> None:
        """Update task due date."""
        inputs = ["1", "", "", "", "", "2026-06-15", ""]

        with patch("builtins.input", side_effect=inputs):
            with patch("sys.stdout", new_callable=StringIO) as mock_stdout:
                handle_update_task(populated_service)

        output = mock_stdout.getvalue()
        assert "Task updated successfully" in output

        task = populated_service.get_task(1)
        assert str(task.due_date) == "2026-06-15"

    def test_update_clear_due_date(self, populated_service_with_metadata: TaskService) -> None:
        """Clear due date."""
        inputs = ["1", "", "", "", "", "clear", ""]

        with patch("builtins.input", side_effect=inputs):
            with patch("sys.stdout", new_callable=StringIO) as mock_stdout:
                handle_update_task(populated_service_with_metadata)

        output = mock_stdout.getvalue()
        assert "Task updated successfully" in output

        task = populated_service_with_metadata.get_task(1)
        assert task.due_date is None

    def test_update_no_changes(self, populated_service: TaskService) -> None:
        """Update with no changes shows appropriate message."""
        inputs = ["1", "", "", "", "", "", ""]

        with patch("builtins.input", side_effect=inputs):
            with patch("sys.stdout", new_callable=StringIO) as mock_stdout:
                handle_update_task(populated_service)

        output = mock_stdout.getvalue()
        assert "No changes made" in output

    def test_update_nonexistent_task(self, task_service: TaskService) -> None:
        """Update nonexistent task shows error."""
        inputs = ["999"]

        with patch("builtins.input", side_effect=inputs):
            with patch("sys.stdout", new_callable=StringIO) as mock_stdout:
                handle_update_task(task_service)

        output = mock_stdout.getvalue()
        assert "Error" in output
        assert "not found" in output

    def test_update_invalid_id(self, populated_service: TaskService) -> None:
        """Update with invalid ID shows error."""
        inputs = ["abc"]

        with patch("builtins.input", side_effect=inputs):
            with patch("sys.stdout", new_callable=StringIO) as mock_stdout:
                handle_update_task(populated_service)

        output = mock_stdout.getvalue()
        assert "Error" in output
        assert "valid number" in output

    def test_update_shows_current_values(self, populated_service: TaskService) -> None:
        """Update flow shows current values."""
        inputs = ["1", "", "", "", "", "", ""]

        with patch("builtins.input", side_effect=inputs):
            with patch("sys.stdout", new_callable=StringIO) as mock_stdout:
                handle_update_task(populated_service)

        output = mock_stdout.getvalue()
        assert "Current title: Buy groceries" in output
        assert "Current description: Milk, eggs, bread" in output
        assert "Current priority: Medium" in output


class TestUpdateTaskRecurrence:
    """Integration tests for updating task recurrence."""

    def test_add_recurrence_to_task(self, populated_service_with_metadata: TaskService) -> None:
        """Add recurrence to an existing task with due date."""
        # ID, keep title, keep desc, keep priority, keep tags, keep due date, set recurrence
        inputs = ["1", "", "", "", "", "", "weekly"]

        with patch("builtins.input", side_effect=inputs):
            with patch("sys.stdout", new_callable=StringIO) as mock_stdout:
                handle_update_task(populated_service_with_metadata)

        output = mock_stdout.getvalue()
        assert "Task updated successfully" in output

        task = populated_service_with_metadata.get_task(1)
        assert task.is_recurring
        assert task.recurrence_display == "Weekly"

    def test_change_recurrence_pattern(self, populated_service_with_recurrence: TaskService) -> None:
        """Change recurrence from weekly to monthly."""
        inputs = ["1", "", "", "", "", "", "monthly"]

        with patch("builtins.input", side_effect=inputs):
            with patch("sys.stdout", new_callable=StringIO) as mock_stdout:
                handle_update_task(populated_service_with_recurrence)

        output = mock_stdout.getvalue()
        assert "Task updated successfully" in output

        task = populated_service_with_recurrence.get_task(1)
        assert task.recurrence_display == "Monthly"

    def test_clear_recurrence(self, populated_service_with_recurrence: TaskService) -> None:
        """Clear recurrence from a recurring task."""
        inputs = ["1", "", "", "", "", "", "clear"]

        with patch("builtins.input", side_effect=inputs):
            with patch("sys.stdout", new_callable=StringIO) as mock_stdout:
                handle_update_task(populated_service_with_recurrence)

        output = mock_stdout.getvalue()
        assert "Task updated successfully" in output

        task = populated_service_with_recurrence.get_task(1)
        assert not task.is_recurring

    def test_add_recurrence_without_due_date_error(self, populated_service: TaskService) -> None:
        """Adding recurrence to task without due date shows error."""
        inputs = ["1", "", "", "", "", "", "weekly"]

        with patch("builtins.input", side_effect=inputs):
            with patch("sys.stdout", new_callable=StringIO) as mock_stdout:
                handle_update_task(populated_service)

        output = mock_stdout.getvalue()
        assert "require a due date" in output

    def test_update_due_date_with_time(self, populated_service_with_metadata: TaskService) -> None:
        """Update due date with time component."""
        inputs = ["1", "", "", "", "", "2026-06-15 14:30", ""]

        with patch("builtins.input", side_effect=inputs):
            with patch("sys.stdout", new_callable=StringIO) as mock_stdout:
                handle_update_task(populated_service_with_metadata)

        output = mock_stdout.getvalue()
        assert "Task updated successfully" in output

        task = populated_service_with_metadata.get_task(1)
        assert str(task.due_date) == "2026-06-15"
        from datetime import time
        assert task.due_time == time(14, 30)

    def test_update_shows_current_recurrence(self, populated_service_with_recurrence: TaskService) -> None:
        """Update flow shows current recurrence."""
        inputs = ["1", "", "", "", "", "", ""]

        with patch("builtins.input", side_effect=inputs):
            with patch("sys.stdout", new_callable=StringIO) as mock_stdout:
                handle_update_task(populated_service_with_recurrence)

        output = mock_stdout.getvalue()
        assert "Current recurrence: Weekly" in output
