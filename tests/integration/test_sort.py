"""Integration tests for sort functionality."""

from datetime import date, timedelta
from unittest.mock import patch
import pytest
from src.models.priority import Priority
from src.services.task_service import TaskService
from src.cli.handlers import handle_sort_tasks


class TestSortTasks:
    """Integration tests for sort flow."""

    def test_sort_by_priority_descending(self, populated_service_with_metadata: TaskService, capsys):
        """Sort by priority descending shows high first."""
        with patch("builtins.input", side_effect=["2", "d"]):
            handle_sort_tasks(populated_service_with_metadata)

        output = capsys.readouterr().out
        assert "Priority" in output
        assert "Showing 5 task(s)" in output

    def test_sort_by_title_ascending(self, populated_service_with_metadata: TaskService, capsys):
        """Sort by title A-Z."""
        with patch("builtins.input", side_effect=["3", "a"]):
            handle_sort_tasks(populated_service_with_metadata)

        output = capsys.readouterr().out
        assert "Title" in output
        assert "ascending" in output

    def test_sort_by_due_date(self, populated_service_with_metadata: TaskService, capsys):
        """Sort by due date ascending."""
        with patch("builtins.input", side_effect=["1", "a"]):
            handle_sort_tasks(populated_service_with_metadata)

        output = capsys.readouterr().out
        assert "Due Date" in output

    def test_sort_by_created_date(self, populated_service_with_metadata: TaskService, capsys):
        """Sort by created date."""
        with patch("builtins.input", side_effect=["4", "a"]):
            handle_sort_tasks(populated_service_with_metadata)

        output = capsys.readouterr().out
        assert "Created Date" in output

    def test_sort_reset_to_default(self, populated_service_with_metadata: TaskService, capsys):
        """Reset sort to default order."""
        with patch("builtins.input", return_value="5"):
            handle_sort_tasks(populated_service_with_metadata)

        output = capsys.readouterr().out
        assert "default order" in output

    def test_sort_invalid_selection(self, populated_service_with_metadata: TaskService, capsys):
        """Invalid sort selection shows error."""
        with patch("builtins.input", return_value="9"):
            handle_sort_tasks(populated_service_with_metadata)

        output = capsys.readouterr().out
        assert "Invalid selection" in output

    def test_sort_empty_list(self, task_service: TaskService, capsys):
        """Sort empty list shows no tasks message."""
        with patch("builtins.input", side_effect=["2", "a"]):
            handle_sort_tasks(task_service)

        output = capsys.readouterr().out
        assert "No tasks to sort" in output


class TestSortService:
    """Unit-level tests for sort_tasks method."""

    def test_sort_by_priority_ascending(self, populated_service_with_metadata: TaskService):
        results = populated_service_with_metadata.sort_tasks(sort_by="priority", ascending=True)
        weights = [t.priority.weight for t in results]
        assert weights == sorted(weights)

    def test_sort_by_priority_descending(self, populated_service_with_metadata: TaskService):
        results = populated_service_with_metadata.sort_tasks(sort_by="priority", ascending=False)
        weights = [t.priority.weight for t in results]
        assert weights == sorted(weights, reverse=True)

    def test_sort_by_title(self, populated_service_with_metadata: TaskService):
        results = populated_service_with_metadata.sort_tasks(sort_by="title", ascending=True)
        titles = [t.title.lower() for t in results]
        assert titles == sorted(titles)

    def test_sort_by_due_date_nulls_last(self, populated_service_with_metadata: TaskService):
        results = populated_service_with_metadata.sort_tasks(sort_by="due_date", ascending=True)
        # Tasks with due dates should come before those without
        has_date = [t for t in results if t.due_date is not None]
        no_date = [t for t in results if t.due_date is None]
        assert results == has_date + no_date

    def test_sort_by_id_default(self, populated_service_with_metadata: TaskService):
        results = populated_service_with_metadata.sort_tasks(sort_by="id", ascending=True)
        ids = [t.id for t in results]
        assert ids == sorted(ids)

    def test_sort_preserves_list(self, populated_service_with_metadata: TaskService):
        """Sort returns new list, doesn't modify original."""
        original = populated_service_with_metadata.get_all_tasks()
        original_ids = [t.id for t in original]
        sorted_tasks = populated_service_with_metadata.sort_tasks(sort_by="title", ascending=True)
        after_ids = [t.id for t in populated_service_with_metadata.get_all_tasks()]
        assert original_ids == after_ids
