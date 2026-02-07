"""Integration tests for filter functionality."""

from datetime import date, timedelta
from unittest.mock import patch
import pytest
from src.models.priority import Priority
from src.services.task_service import TaskService
from src.cli.handlers import handle_filter_tasks


class TestFilterTasks:
    """Integration tests for filter flow."""

    def test_filter_by_status_incomplete(self, populated_service_with_metadata: TaskService, capsys):
        """Filter by incomplete status."""
        with patch("builtins.input", side_effect=["1", "incomplete"]):
            handle_filter_tasks(populated_service_with_metadata)

        output = capsys.readouterr().out
        assert "Status: Incomplete" in output
        assert "Found 4 task(s)" in output

    def test_filter_by_status_complete(self, populated_service_with_metadata: TaskService, capsys):
        """Filter by complete status."""
        with patch("builtins.input", side_effect=["1", "complete"]):
            handle_filter_tasks(populated_service_with_metadata)

        output = capsys.readouterr().out
        assert "Status: Complete" in output
        assert "Finish report" in output

    def test_filter_by_priority_high(self, populated_service_with_metadata: TaskService, capsys):
        """Filter by high priority."""
        with patch("builtins.input", side_effect=["2", "high"]):
            handle_filter_tasks(populated_service_with_metadata)

        output = capsys.readouterr().out
        assert "Priority: High" in output
        assert "Buy groceries" in output
        assert "Finish report" in output

    def test_filter_by_tag(self, populated_service_with_metadata: TaskService, capsys):
        """Filter by specific tag."""
        with patch("builtins.input", side_effect=["3", "personal"]):
            handle_filter_tasks(populated_service_with_metadata)

        output = capsys.readouterr().out
        assert "Tag: personal" in output
        assert "Call mom" in output
        assert "Read book" in output

    def test_filter_by_due_date_overdue(self, populated_service_with_metadata: TaskService, capsys):
        """Filter by overdue due date."""
        with patch("builtins.input", side_effect=["4", "1"]):
            handle_filter_tasks(populated_service_with_metadata)

        output = capsys.readouterr().out
        assert "Due Date" in output
        assert "Buy groceries" in output

    def test_filter_by_due_date_no_due_date(self, populated_service_with_metadata: TaskService, capsys):
        """Filter by no due date."""
        with patch("builtins.input", side_effect=["4", "4"]):
            handle_filter_tasks(populated_service_with_metadata)

        output = capsys.readouterr().out
        assert "Read book" in output

    def test_filter_no_matches(self, task_service: TaskService, capsys):
        """Filter shows message when no tasks match."""
        task_service.add_task("Buy groceries", priority=Priority.LOW)

        with patch("builtins.input", side_effect=["2", "high"]):
            handle_filter_tasks(task_service)

        output = capsys.readouterr().out
        assert "No tasks match the current filter" in output

    def test_filter_clear(self, populated_service_with_metadata: TaskService, capsys):
        """Clear filter shows all tasks."""
        with patch("builtins.input", return_value="5"):
            handle_filter_tasks(populated_service_with_metadata)

        output = capsys.readouterr().out
        assert "All Tasks (filter cleared)" in output

    def test_filter_back_to_menu(self, populated_service_with_metadata: TaskService, capsys):
        """Back to menu exits filter."""
        with patch("builtins.input", return_value="6"):
            handle_filter_tasks(populated_service_with_metadata)

        output = capsys.readouterr().out
        assert "Filter by:" in output


class TestFilterService:
    """Unit-level tests for filter_tasks method."""

    def test_filter_by_status_complete(self, populated_service_with_metadata: TaskService):
        results = populated_service_with_metadata.filter_tasks(status="complete")
        assert len(results) == 1
        assert results[0].completed is True

    def test_filter_by_status_incomplete(self, populated_service_with_metadata: TaskService):
        results = populated_service_with_metadata.filter_tasks(status="incomplete")
        assert all(not t.completed for t in results)

    def test_filter_by_priority(self, populated_service_with_metadata: TaskService):
        results = populated_service_with_metadata.filter_tasks(priority=Priority.HIGH)
        assert all(t.priority == Priority.HIGH for t in results)

    def test_filter_by_tag(self, populated_service_with_metadata: TaskService):
        results = populated_service_with_metadata.filter_tasks(tag="work")
        assert len(results) == 1
        assert "work" in results[0].tags

    def test_filter_by_due_date_overdue(self, populated_service_with_metadata: TaskService):
        today = date.today()
        results = populated_service_with_metadata.filter_tasks(due_date_status="overdue")
        assert all(t.due_date is not None and t.due_date < today for t in results)

    def test_filter_no_matches(self, populated_service_with_metadata: TaskService):
        results = populated_service_with_metadata.filter_tasks(tag="nonexistent")
        assert len(results) == 0
