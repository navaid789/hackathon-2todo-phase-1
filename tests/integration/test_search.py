"""Integration tests for search functionality."""

from unittest.mock import patch
import pytest
from src.services.task_service import TaskService
from src.cli.handlers import handle_search_tasks


class TestSearchTasks:
    """Integration tests for search flow."""

    def test_search_finds_matching_title(self, populated_service_with_metadata: TaskService, capsys):
        """Search returns tasks matching title."""
        with patch("builtins.input", return_value="Buy"):
            handle_search_tasks(populated_service_with_metadata)

        output = capsys.readouterr().out
        assert "Buy groceries" in output
        assert "Found 1 task(s)" in output

    def test_search_finds_matching_description(self, populated_service_with_metadata: TaskService, capsys):
        """Search returns tasks matching description."""
        with patch("builtins.input", return_value="sales"):
            handle_search_tasks(populated_service_with_metadata)

        output = capsys.readouterr().out
        assert "Finish report" in output
        assert "Found 1 task(s)" in output

    def test_search_case_insensitive(self, populated_service_with_metadata: TaskService, capsys):
        """Search is case-insensitive."""
        with patch("builtins.input", return_value="BUY"):
            handle_search_tasks(populated_service_with_metadata)

        output = capsys.readouterr().out
        assert "Buy groceries" in output

    def test_search_no_results(self, populated_service_with_metadata: TaskService, capsys):
        """Search shows message when no tasks match."""
        with patch("builtins.input", return_value="xyz123"):
            handle_search_tasks(populated_service_with_metadata)

        output = capsys.readouterr().out
        assert 'No tasks found matching "xyz123"' in output

    def test_search_empty_term(self, populated_service_with_metadata: TaskService, capsys):
        """Empty search term shows error."""
        with patch("builtins.input", return_value=""):
            handle_search_tasks(populated_service_with_metadata)

        output = capsys.readouterr().out
        assert "Please enter a search term" in output

    def test_search_multiple_results(self, task_service: TaskService, capsys):
        """Search returns multiple matching tasks."""
        task_service.add_task("Buy groceries")
        task_service.add_task("Buy birthday gift")
        task_service.add_task("Call mom")

        with patch("builtins.input", return_value="buy"):
            handle_search_tasks(task_service)

        output = capsys.readouterr().out
        assert "Buy groceries" in output
        assert "Buy birthday gift" in output
        assert "Found 2 task(s)" in output


class TestSearchService:
    """Unit-level tests for search_tasks method."""

    def test_search_in_title(self, populated_service_with_metadata: TaskService):
        results = populated_service_with_metadata.search_tasks("groceries")
        assert len(results) == 1
        assert results[0].title == "Buy groceries"

    def test_search_in_description(self, populated_service_with_metadata: TaskService):
        results = populated_service_with_metadata.search_tasks("Python")
        assert len(results) == 1
        assert results[0].title == "Read book"

    def test_search_case_insensitive(self, populated_service_with_metadata: TaskService):
        results = populated_service_with_metadata.search_tasks("CALL")
        assert len(results) == 1

    def test_search_no_matches(self, populated_service_with_metadata: TaskService):
        results = populated_service_with_metadata.search_tasks("nonexistent")
        assert len(results) == 0

    def test_search_empty_returns_empty(self, populated_service_with_metadata: TaskService):
        results = populated_service_with_metadata.search_tasks("")
        assert len(results) == 0
