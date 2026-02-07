"""Unit tests for TaskService."""

import pytest
from src.services.task_service import TaskService
from src.lib.exceptions import TaskNotFoundError, ValidationError


class TestTaskServiceAddTask:
    """Tests for TaskService.add_task()."""

    def test_add_task_with_title_only(self, task_service: TaskService) -> None:
        """Add task with just title."""
        task = task_service.add_task("Buy groceries")

        assert task.id == 1
        assert task.title == "Buy groceries"
        assert task.description is None
        assert task.completed is False

    def test_add_task_with_description(self, task_service: TaskService) -> None:
        """Add task with title and description."""
        task = task_service.add_task("Buy groceries", "Milk, eggs, bread")

        assert task.title == "Buy groceries"
        assert task.description == "Milk, eggs, bread"

    def test_add_multiple_tasks_sequential_ids(self, task_service: TaskService) -> None:
        """Multiple tasks get sequential IDs."""
        task1 = task_service.add_task("Task 1")
        task2 = task_service.add_task("Task 2")
        task3 = task_service.add_task("Task 3")

        assert task1.id == 1
        assert task2.id == 2
        assert task3.id == 3

    def test_add_task_empty_title_raises_error(self, task_service: TaskService) -> None:
        """Add task with empty title raises ValidationError."""
        with pytest.raises(ValidationError, match="cannot be empty"):
            task_service.add_task("")

    def test_add_task_strips_whitespace(self, task_service: TaskService) -> None:
        """Add task strips whitespace from title."""
        task = task_service.add_task("  Buy groceries  ")
        assert task.title == "Buy groceries"


class TestTaskServiceGetTask:
    """Tests for TaskService.get_task()."""

    def test_get_existing_task(self, populated_service: TaskService) -> None:
        """Get existing task returns the task."""
        task = populated_service.get_task(1)

        assert task.id == 1
        assert task.title == "Buy groceries"

    def test_get_nonexistent_task_raises_error(self, task_service: TaskService) -> None:
        """Get nonexistent task raises TaskNotFoundError."""
        with pytest.raises(TaskNotFoundError) as exc_info:
            task_service.get_task(999)

        assert exc_info.value.task_id == 999


class TestTaskServiceGetAllTasks:
    """Tests for TaskService.get_all_tasks()."""

    def test_get_all_empty(self, task_service: TaskService) -> None:
        """Get all tasks from empty store returns empty list."""
        tasks = task_service.get_all_tasks()
        assert tasks == []

    def test_get_all_returns_all_tasks(self, populated_service: TaskService) -> None:
        """Get all tasks returns all tasks in order."""
        tasks = populated_service.get_all_tasks()

        assert len(tasks) == 3
        assert tasks[0].id == 1
        assert tasks[1].id == 2
        assert tasks[2].id == 3


class TestTaskServiceUpdateTask:
    """Tests for TaskService.update_task()."""

    def test_update_title(self, populated_service: TaskService) -> None:
        """Update task title."""
        task = populated_service.update_task(1, title="Buy organic groceries")

        assert task.title == "Buy organic groceries"
        assert task.description == "Milk, eggs, bread"  # Unchanged

    def test_update_description(self, populated_service: TaskService) -> None:
        """Update task description."""
        task = populated_service.update_task(1, description="From farmer's market")

        assert task.title == "Buy groceries"  # Unchanged
        assert task.description == "From farmer's market"

    def test_update_clear_description(self, populated_service: TaskService) -> None:
        """Update task to clear description."""
        task = populated_service.update_task(1, description="")

        assert task.description is None

    def test_update_nonexistent_task_raises_error(self, task_service: TaskService) -> None:
        """Update nonexistent task raises TaskNotFoundError."""
        with pytest.raises(TaskNotFoundError):
            task_service.update_task(999, title="New title")

    def test_update_empty_title_raises_error(self, populated_service: TaskService) -> None:
        """Update with empty title raises ValidationError."""
        with pytest.raises(ValidationError, match="cannot be empty"):
            populated_service.update_task(1, title="")


class TestTaskServiceDeleteTask:
    """Tests for TaskService.delete_task()."""

    def test_delete_existing_task(self, populated_service: TaskService) -> None:
        """Delete existing task returns True."""
        result = populated_service.delete_task(2)

        assert result is True
        # Verify it's gone
        with pytest.raises(TaskNotFoundError):
            populated_service.get_task(2)

    def test_delete_nonexistent_task_raises_error(self, task_service: TaskService) -> None:
        """Delete nonexistent task raises TaskNotFoundError."""
        with pytest.raises(TaskNotFoundError):
            task_service.delete_task(999)

    def test_ids_not_reused_after_delete(self, task_service: TaskService) -> None:
        """IDs are not reused after deletion."""
        task_service.add_task("Task 1")  # ID 1
        task_service.add_task("Task 2")  # ID 2
        task_service.delete_task(2)
        task3 = task_service.add_task("Task 3")

        assert task3.id == 3  # Not 2


class TestTaskServiceToggleComplete:
    """Tests for TaskService.toggle_complete()."""

    def test_toggle_incomplete_to_complete(self, populated_service: TaskService) -> None:
        """Toggle incomplete task to complete."""
        task = populated_service.toggle_complete(1)

        assert task.completed is True

    def test_toggle_complete_to_incomplete(self, populated_service: TaskService) -> None:
        """Toggle complete task to incomplete."""
        populated_service.toggle_complete(1)  # Now complete
        task = populated_service.toggle_complete(1)  # Now incomplete

        assert task.completed is False

    def test_toggle_nonexistent_task_raises_error(self, task_service: TaskService) -> None:
        """Toggle nonexistent task raises TaskNotFoundError."""
        with pytest.raises(TaskNotFoundError):
            task_service.toggle_complete(999)


class TestTaskServiceGetStats:
    """Tests for TaskService.get_stats()."""

    def test_stats_empty(self, task_service: TaskService) -> None:
        """Stats for empty store."""
        stats = task_service.get_stats()

        assert stats["total"] == 0
        assert stats["completed"] == 0
        assert stats["pending"] == 0

    def test_stats_with_tasks(self, populated_service: TaskService) -> None:
        """Stats with mixed tasks."""
        populated_service.toggle_complete(1)  # Complete one task

        stats = populated_service.get_stats()

        assert stats["total"] == 3
        assert stats["completed"] == 1
        assert stats["pending"] == 2
