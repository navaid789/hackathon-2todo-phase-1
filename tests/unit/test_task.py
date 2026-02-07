"""Unit tests for the Task model."""

import pytest
from datetime import datetime
from src.models.task import Task


class TestTaskCreation:
    """Tests for Task creation and initialization."""

    def test_create_task_with_required_fields(self) -> None:
        """Task can be created with just id and title."""
        task = Task(id=1, title="Buy groceries")

        assert task.id == 1
        assert task.title == "Buy groceries"
        assert task.description is None
        assert task.completed is False
        assert isinstance(task.created_at, datetime)

    def test_create_task_with_all_fields(self) -> None:
        """Task can be created with all fields."""
        task = Task(
            id=1,
            title="Buy groceries",
            description="Milk, eggs, bread",
            completed=True,
        )

        assert task.id == 1
        assert task.title == "Buy groceries"
        assert task.description == "Milk, eggs, bread"
        assert task.completed is True

    def test_create_task_empty_title_raises_error(self) -> None:
        """Task creation with empty title raises ValueError."""
        with pytest.raises(ValueError, match="title cannot be empty"):
            Task(id=1, title="")

    def test_create_task_whitespace_title_raises_error(self) -> None:
        """Task creation with whitespace-only title raises ValueError."""
        with pytest.raises(ValueError, match="title cannot be empty"):
            Task(id=1, title="   ")

    def test_create_task_title_too_long_raises_error(self) -> None:
        """Task creation with title over 200 chars raises ValueError."""
        long_title = "x" * 201
        with pytest.raises(ValueError, match="cannot exceed 200 characters"):
            Task(id=1, title=long_title)

    def test_create_task_description_too_long_raises_error(self) -> None:
        """Task creation with description over 1000 chars raises ValueError."""
        long_desc = "x" * 1001
        with pytest.raises(ValueError, match="cannot exceed 1000 characters"):
            Task(id=1, title="Test", description=long_desc)

    def test_create_task_max_length_title(self) -> None:
        """Task can be created with exactly 200 character title."""
        title = "x" * 200
        task = Task(id=1, title=title)
        assert len(task.title) == 200

    def test_create_task_max_length_description(self) -> None:
        """Task can be created with exactly 1000 character description."""
        desc = "x" * 1000
        task = Task(id=1, title="Test", description=desc)
        assert len(task.description) == 1000


class TestTaskToggleComplete:
    """Tests for Task.toggle_complete()."""

    def test_toggle_incomplete_to_complete(self) -> None:
        """Toggling incomplete task marks it complete."""
        task = Task(id=1, title="Test", completed=False)
        task.toggle_complete()
        assert task.completed is True

    def test_toggle_complete_to_incomplete(self) -> None:
        """Toggling complete task marks it incomplete."""
        task = Task(id=1, title="Test", completed=True)
        task.toggle_complete()
        assert task.completed is False

    def test_toggle_twice_returns_to_original(self) -> None:
        """Toggling twice returns to original state."""
        task = Task(id=1, title="Test", completed=False)
        task.toggle_complete()
        task.toggle_complete()
        assert task.completed is False


class TestTaskUpdate:
    """Tests for Task.update()."""

    def test_update_title(self) -> None:
        """Update can change the title."""
        task = Task(id=1, title="Old title")
        task.update(title="New title")
        assert task.title == "New title"

    def test_update_description(self) -> None:
        """Update can change the description."""
        task = Task(id=1, title="Test", description="Old desc")
        task.update(description="New desc")
        assert task.description == "New desc"

    def test_update_both_fields(self) -> None:
        """Update can change both title and description."""
        task = Task(id=1, title="Old title", description="Old desc")
        task.update(title="New title", description="New desc")
        assert task.title == "New title"
        assert task.description == "New desc"

    def test_update_empty_title_raises_error(self) -> None:
        """Update with empty title raises ValueError."""
        task = Task(id=1, title="Test")
        with pytest.raises(ValueError, match="title cannot be empty"):
            task.update(title="")

    def test_update_strips_whitespace(self) -> None:
        """Update strips whitespace from title."""
        task = Task(id=1, title="Test")
        task.update(title="  New title  ")
        assert task.title == "New title"

    def test_update_empty_description_clears_it(self) -> None:
        """Update with empty description clears it to None."""
        task = Task(id=1, title="Test", description="Old desc")
        task.update(description="   ")
        assert task.description is None


class TestTaskStatusDisplay:
    """Tests for Task.status_display property."""

    def test_incomplete_task_display(self) -> None:
        """Incomplete task shows [ ]."""
        task = Task(id=1, title="Test", completed=False)
        assert task.status_display == "[ ]"

    def test_complete_task_display(self) -> None:
        """Complete task shows [✓]."""
        task = Task(id=1, title="Test", completed=True)
        assert task.status_display == "[✓]"


class TestTaskStr:
    """Tests for Task.__str__()."""

    def test_str_without_description(self) -> None:
        """String representation without description."""
        task = Task(id=1, title="Buy groceries", completed=False)
        assert str(task) == "1. [M] [ ] Buy groceries"

    def test_str_with_description(self) -> None:
        """String representation with description."""
        task = Task(id=1, title="Buy groceries", description="Milk, eggs")
        assert str(task) == "1. [M] [ ] Buy groceries - Milk, eggs"

    def test_str_completed_task(self) -> None:
        """String representation of completed task."""
        task = Task(id=1, title="Done task", completed=True)
        assert str(task) == "1. [M] [✓] Done task"
