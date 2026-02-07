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
        # ID, new title, keep desc, keep priority, keep tags, keep due date
        inputs = ["1", "Buy organic groceries", "", "", "", ""]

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
        inputs = ["1", "", "From farmer's market", "", "", ""]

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
        inputs = ["1", "New title", "New description", "", "", ""]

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
        inputs = ["1", "", "", "high", "", ""]

        with patch("builtins.input", side_effect=inputs):
            with patch("sys.stdout", new_callable=StringIO) as mock_stdout:
                handle_update_task(populated_service)

        output = mock_stdout.getvalue()
        assert "Task updated successfully" in output

        task = populated_service.get_task(1)
        assert task.priority == Priority.HIGH

    def test_update_add_tags(self, populated_service: TaskService) -> None:
        """Add tags to a task."""
        # ID, keep title, keep desc, keep priority, add tags, tag input, keep due date
        inputs = ["1", "", "", "", "a", "shopping, errands", ""]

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
        # ID, keep title, keep desc, keep priority, remove tags, tags to remove, keep due date
        inputs = ["1", "", "", "", "r", "errands", ""]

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
        inputs = ["1", "", "", "", "", "2026-06-15"]

        with patch("builtins.input", side_effect=inputs):
            with patch("sys.stdout", new_callable=StringIO) as mock_stdout:
                handle_update_task(populated_service)

        output = mock_stdout.getvalue()
        assert "Task updated successfully" in output

        task = populated_service.get_task(1)
        assert str(task.due_date) == "2026-06-15"

    def test_update_clear_due_date(self, populated_service_with_metadata: TaskService) -> None:
        """Clear due date."""
        inputs = ["1", "", "", "", "", "clear"]

        with patch("builtins.input", side_effect=inputs):
            with patch("sys.stdout", new_callable=StringIO) as mock_stdout:
                handle_update_task(populated_service_with_metadata)

        output = mock_stdout.getvalue()
        assert "Task updated successfully" in output

        task = populated_service_with_metadata.get_task(1)
        assert task.due_date is None

    def test_update_no_changes(self, populated_service: TaskService) -> None:
        """Update with no changes shows appropriate message."""
        inputs = ["1", "", "", "", "", ""]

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
        inputs = ["1", "", "", "", "", ""]

        with patch("builtins.input", side_effect=inputs):
            with patch("sys.stdout", new_callable=StringIO) as mock_stdout:
                handle_update_task(populated_service)

        output = mock_stdout.getvalue()
        assert "Current title: Buy groceries" in output
        assert "Current description: Milk, eggs, bread" in output
        assert "Current priority: Medium" in output
