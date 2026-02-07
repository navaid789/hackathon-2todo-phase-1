"""Integration tests for the view tasks flow."""

import pytest
from io import StringIO
from unittest.mock import patch
from src.models.priority import Priority
from src.services.task_service import TaskService
from src.cli.handlers import handle_view_tasks


class TestViewTasksFlow:
    """Integration tests for viewing tasks."""

    def test_view_empty_list(self, task_service: TaskService) -> None:
        """View tasks when list is empty."""
        with patch("sys.stdout", new_callable=StringIO) as mock_stdout:
            handle_view_tasks(task_service)

        output = mock_stdout.getvalue()
        assert "YOUR TASKS" in output
        assert "No tasks to display" in output

    def test_view_single_task(self, task_service: TaskService) -> None:
        """View a single task."""
        task_service.add_task("Buy groceries", "Milk, eggs")

        with patch("sys.stdout", new_callable=StringIO) as mock_stdout:
            handle_view_tasks(task_service)

        output = mock_stdout.getvalue()
        assert "YOUR TASKS" in output
        assert "Buy groceries" in output
        assert "[ ]" in output
        assert "[M]" in output  # Default medium priority
        assert "Total: 1" in output

    def test_view_multiple_tasks(self, populated_service: TaskService) -> None:
        """View multiple tasks."""
        with patch("sys.stdout", new_callable=StringIO) as mock_stdout:
            handle_view_tasks(populated_service)

        output = mock_stdout.getvalue()
        assert "Buy groceries" in output
        assert "Finish report" in output
        assert "Call mom" in output
        assert "Total: 3" in output

    def test_view_completed_task(self, task_service: TaskService) -> None:
        """View tasks with completed status indicator."""
        task_service.add_task("Done task")
        task_service.toggle_complete(1)

        with patch("sys.stdout", new_callable=StringIO) as mock_stdout:
            handle_view_tasks(task_service)

        output = mock_stdout.getvalue()
        assert "[✓]" in output
        assert "1 completed" in output

    def test_view_mixed_completion_stats(self, populated_service: TaskService) -> None:
        """View tasks shows correct completion statistics."""
        populated_service.toggle_complete(1)

        with patch("sys.stdout", new_callable=StringIO) as mock_stdout:
            handle_view_tasks(populated_service)

        output = mock_stdout.getvalue()
        assert "Total: 3" in output
        assert "1 completed" in output
        assert "2 pending" in output

    def test_view_tasks_with_priority(self, task_service: TaskService) -> None:
        """View tasks shows priority indicators."""
        task_service.add_task("High task", priority=Priority.HIGH)
        task_service.add_task("Low task", priority=Priority.LOW)

        with patch("sys.stdout", new_callable=StringIO) as mock_stdout:
            handle_view_tasks(task_service)

        output = mock_stdout.getvalue()
        assert "[H]" in output
        assert "[L]" in output

    def test_view_tasks_with_tags(self, task_service: TaskService) -> None:
        """View tasks shows tag display."""
        task_service.add_task("Tagged task", tags=["work", "urgent"])

        with patch("sys.stdout", new_callable=StringIO) as mock_stdout:
            handle_view_tasks(task_service)

        output = mock_stdout.getvalue()
        assert "[work]" in output

    def test_view_tasks_with_due_dates(self, populated_service_with_metadata: TaskService) -> None:
        """View tasks shows due date status."""
        with patch("sys.stdout", new_callable=StringIO) as mock_stdout:
            handle_view_tasks(populated_service_with_metadata)

        output = mock_stdout.getvalue()
        assert "OVERDUE" in output
        assert "Due Today" in output

    def test_view_tasks_ordered_by_id(self, task_service: TaskService) -> None:
        """Tasks are displayed in ID order."""
        task_service.add_task("Third task")
        task_service.add_task("First task")
        task_service.add_task("Second task")

        with patch("sys.stdout", new_callable=StringIO) as mock_stdout:
            handle_view_tasks(task_service)

        output = mock_stdout.getvalue()
        pos1 = output.find("Third task")
        pos2 = output.find("First task")
        pos3 = output.find("Second task")
        assert pos1 < pos2 < pos3

    def test_view_table_has_headers(self, populated_service: TaskService) -> None:
        """View tasks shows column headers."""
        with patch("sys.stdout", new_callable=StringIO) as mock_stdout:
            handle_view_tasks(populated_service)

        output = mock_stdout.getvalue()
        assert "ID" in output
        assert "Pri" in output
        assert "Status" in output
        assert "Title" in output
        assert "Tags" in output
        assert "Due Date" in output
        assert "Recur" in output


class TestViewTasksWithRecurrence:
    """Integration tests for viewing tasks with recurrence indicators."""

    def test_view_recurring_task_shows_indicator(self, populated_service_with_recurrence: TaskService) -> None:
        """View tasks shows recurrence display for recurring tasks."""
        with patch("sys.stdout", new_callable=StringIO) as mock_stdout:
            handle_view_tasks(populated_service_with_recurrence)

        output = mock_stdout.getvalue()
        assert "Weekly" in output
        assert "Daily" in output
        assert "Monthly" in output

    def test_view_non_recurring_task_no_indicator(self, task_service: TaskService) -> None:
        """Non-recurring tasks don't show recurrence indicator."""
        task_service.add_task("One-time task")

        with patch("sys.stdout", new_callable=StringIO) as mock_stdout:
            handle_view_tasks(task_service)

        output = mock_stdout.getvalue()
        assert "One-time task" in output
        # Should not have recurrence indicators
        assert "Daily" not in output
        assert "Weekly" not in output
