"""Integration tests for the delete task flow."""

import pytest
from io import StringIO
from unittest.mock import patch
from src.services.task_service import TaskService
from src.lib.exceptions import TaskNotFoundError
from src.cli.handlers import handle_delete_task


class TestDeleteTaskFlow:
    """Integration tests for deleting tasks."""

    def test_delete_task_confirmed(self, populated_service: TaskService) -> None:
        """Delete task with confirmation."""
        inputs = ["2", "y"]  # ID, confirm

        with patch("builtins.input", side_effect=inputs):
            with patch("sys.stdout", new_callable=StringIO) as mock_stdout:
                handle_delete_task(populated_service)

        output = mock_stdout.getvalue()
        assert "Task deleted successfully" in output

        # Verify task is gone
        with pytest.raises(TaskNotFoundError):
            populated_service.get_task(2)

        # Other tasks remain
        assert len(populated_service.get_all_tasks()) == 2

    def test_delete_task_cancelled(self, populated_service: TaskService) -> None:
        """Delete task cancelled by user."""
        inputs = ["2", "n"]  # ID, cancel

        with patch("builtins.input", side_effect=inputs):
            with patch("sys.stdout", new_callable=StringIO) as mock_stdout:
                handle_delete_task(populated_service)

        output = mock_stdout.getvalue()
        assert "Deletion cancelled" in output

        # Verify task still exists
        task = populated_service.get_task(2)
        assert task is not None

    def test_delete_task_shows_title(self, populated_service: TaskService) -> None:
        """Delete confirmation shows task title."""
        inputs = ["1", "n"]

        with patch("builtins.input", side_effect=inputs) as mock_input:
            with patch("sys.stdout", new_callable=StringIO) as mock_stdout:
                handle_delete_task(populated_service)

        # The confirmation prompt (sent to input()) should contain the task title
        confirm_call = mock_input.call_args_list[1]  # Second input call is confirmation
        assert "Buy groceries" in confirm_call[0][0]
        assert "delete" in confirm_call[0][0].lower()

    def test_delete_nonexistent_task(self, task_service: TaskService) -> None:
        """Delete nonexistent task shows error."""
        inputs = ["999"]

        with patch("builtins.input", side_effect=inputs):
            with patch("sys.stdout", new_callable=StringIO) as mock_stdout:
                handle_delete_task(task_service)

        output = mock_stdout.getvalue()
        assert "Error" in output
        assert "not found" in output

    def test_delete_invalid_id(self, populated_service: TaskService) -> None:
        """Delete with invalid ID shows error."""
        inputs = ["abc"]

        with patch("builtins.input", side_effect=inputs):
            with patch("sys.stdout", new_callable=StringIO) as mock_stdout:
                handle_delete_task(populated_service)

        output = mock_stdout.getvalue()
        assert "Error" in output
        assert "valid number" in output

    def test_delete_accepts_yes_word(self, populated_service: TaskService) -> None:
        """Delete accepts 'yes' as confirmation."""
        inputs = ["1", "yes"]

        with patch("builtins.input", side_effect=inputs):
            with patch("sys.stdout", new_callable=StringIO) as mock_stdout:
                handle_delete_task(populated_service)

        output = mock_stdout.getvalue()
        assert "Task deleted successfully" in output

    def test_ids_not_reused_after_delete(self, task_service: TaskService) -> None:
        """Verify IDs are not reused after deletion."""
        task_service.add_task("Task 1")  # ID 1
        task_service.add_task("Task 2")  # ID 2

        inputs = ["2", "y"]
        with patch("builtins.input", side_effect=inputs):
            with patch("sys.stdout"):
                handle_delete_task(task_service)

        # Add new task
        new_task = task_service.add_task("Task 3")
        assert new_task.id == 3  # Not 2
