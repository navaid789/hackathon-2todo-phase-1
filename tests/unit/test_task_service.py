"""Unit tests for TaskService."""

import pytest
from datetime import date, time, timedelta
from src.models.recurrence import RecurrencePattern, RecurrenceType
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
        result = populated_service.toggle_complete(1)

        assert result.completed_task.completed is True
        assert result.next_task is None  # Non-recurring

    def test_toggle_complete_to_incomplete(self, populated_service: TaskService) -> None:
        """Toggle complete task to incomplete."""
        populated_service.toggle_complete(1)  # Now complete
        result = populated_service.toggle_complete(1)  # Now incomplete

        assert result.completed_task.completed is False
        assert result.next_task is None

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


# ============================================================
# New tests for recurrence features (Phase 2+)
# ============================================================


class TestTaskServiceAddRecurringTask:
    """Tests for adding tasks with recurrence."""

    def test_add_recurring_task(self, task_service: TaskService) -> None:
        """Add a recurring task gets a group ID."""
        task = task_service.add_task(
            "Weekly meeting",
            due_date=date.today() + timedelta(days=7),
            recurrence=RecurrencePattern(type=RecurrenceType.WEEKLY),
        )
        assert task.recurrence is not None
        assert task.recurrence.type == RecurrenceType.WEEKLY
        assert task.recurrence_group_id is not None

    def test_add_recurring_task_without_due_date_raises(self, task_service: TaskService) -> None:
        """Add a recurring task without due date raises ValidationError."""
        with pytest.raises(ValidationError, match="require a due date"):
            task_service.add_task(
                "Weekly meeting",
                recurrence=RecurrencePattern(type=RecurrenceType.WEEKLY),
            )

    def test_add_non_recurring_task_no_group_id(self, task_service: TaskService) -> None:
        """Non-recurring tasks don't get a group ID."""
        task = task_service.add_task("Buy groceries")
        assert task.recurrence_group_id is None

    def test_add_task_with_due_time(self, task_service: TaskService) -> None:
        """Task can be created with a due time."""
        task = task_service.add_task(
            "Meeting",
            due_date=date.today() + timedelta(days=1),
            due_time=time(14, 30),
        )
        assert task.due_time == time(14, 30)

    def test_recurring_tasks_get_unique_group_ids(self, task_service: TaskService) -> None:
        """Multiple recurring tasks get unique group IDs."""
        t1 = task_service.add_task(
            "Task 1", due_date=date.today(),
            recurrence=RecurrencePattern(type=RecurrenceType.DAILY),
        )
        t2 = task_service.add_task(
            "Task 2", due_date=date.today(),
            recurrence=RecurrencePattern(type=RecurrenceType.WEEKLY),
        )
        assert t1.recurrence_group_id != t2.recurrence_group_id


class TestTaskServiceAutoReschedule:
    """Tests for auto-reschedule on toggle_complete with recurring tasks."""

    def test_complete_recurring_daily_creates_next(self, task_service: TaskService) -> None:
        """Completing a daily recurring task creates next occurrence +1 day."""
        today = date.today()
        task_service.add_task(
            "Take vitamins", due_date=today,
            recurrence=RecurrencePattern(type=RecurrenceType.DAILY),
        )
        result = task_service.toggle_complete(1)

        assert result.completed_task.completed is True
        assert result.next_task is not None
        assert result.next_task.due_date == today + timedelta(days=1)
        assert result.next_task.completed is False
        assert result.next_task.title == "Take vitamins"

    def test_complete_recurring_weekly_creates_next(self, task_service: TaskService) -> None:
        """Completing a weekly recurring task creates next occurrence +7 days."""
        today = date.today()
        task_service.add_task(
            "Weekly meeting", due_date=today,
            recurrence=RecurrencePattern(type=RecurrenceType.WEEKLY),
        )
        result = task_service.toggle_complete(1)

        assert result.next_task is not None
        assert result.next_task.due_date == today + timedelta(days=7)

    def test_complete_recurring_monthly(self, task_service: TaskService) -> None:
        """Completing monthly recurring task creates next occurrence next month."""
        task_service.add_task(
            "Monthly review", due_date=date(2026, 1, 15),
            recurrence=RecurrencePattern(type=RecurrenceType.MONTHLY),
        )
        result = task_service.toggle_complete(1)

        assert result.next_task is not None
        assert result.next_task.due_date == date(2026, 2, 15)

    def test_complete_recurring_monthly_overflow(self, task_service: TaskService) -> None:
        """Monthly Jan 31 → Feb 28 overflow."""
        task_service.add_task(
            "Monthly review", due_date=date(2025, 1, 31),
            recurrence=RecurrencePattern(type=RecurrenceType.MONTHLY),
        )
        result = task_service.toggle_complete(1)

        assert result.next_task.due_date == date(2025, 2, 28)

    def test_complete_recurring_custom(self, task_service: TaskService) -> None:
        """Completing custom recurring task creates next occurrence +N days."""
        today = date.today()
        task_service.add_task(
            "Bi-weekly check", due_date=today,
            recurrence=RecurrencePattern(type=RecurrenceType.CUSTOM, interval=14),
        )
        result = task_service.toggle_complete(1)

        assert result.next_task.due_date == today + timedelta(days=14)

    def test_complete_non_recurring_no_next_task(self, populated_service: TaskService) -> None:
        """Completing a non-recurring task returns no next task."""
        result = populated_service.toggle_complete(1)

        assert result.next_task is None

    def test_uncomplete_recurring_no_next_task(self, task_service: TaskService) -> None:
        """Un-completing a recurring task does NOT create a next task."""
        task_service.add_task(
            "Daily task", due_date=date.today(),
            recurrence=RecurrencePattern(type=RecurrenceType.DAILY),
        )
        task_service.toggle_complete(1)  # Complete (creates ID 2)
        result = task_service.toggle_complete(1)  # Un-complete

        assert result.completed_task.completed is False
        assert result.next_task is None

    def test_next_task_preserves_attributes(self, task_service: TaskService) -> None:
        """Next occurrence preserves title, description, priority, tags, time, recurrence."""
        today = date.today()
        task_service.add_task(
            "Meeting", "With team",
            priority=__import__("src.models.priority", fromlist=["Priority"]).Priority.HIGH,
            tags=["work", "important"],
            due_date=today,
            due_time=time(10, 0),
            recurrence=RecurrencePattern(type=RecurrenceType.WEEKLY),
        )
        result = task_service.toggle_complete(1)
        nxt = result.next_task

        assert nxt.title == "Meeting"
        assert nxt.description == "With team"
        assert nxt.tags == ["work", "important"]
        assert nxt.due_time == time(10, 0)
        assert nxt.recurrence.type == RecurrenceType.WEEKLY
        assert nxt.recurrence_group_id == result.completed_task.recurrence_group_id

    def test_next_task_shares_group_id(self, task_service: TaskService) -> None:
        """Next occurrence shares the same recurrence group ID."""
        task_service.add_task(
            "Daily task", due_date=date.today(),
            recurrence=RecurrencePattern(type=RecurrenceType.DAILY),
        )
        result = task_service.toggle_complete(1)
        original_group = result.completed_task.recurrence_group_id
        next_group = result.next_task.recurrence_group_id
        assert original_group == next_group


class TestTaskServiceCompletionRecords:
    """Tests for completion records created during auto-reschedule."""

    def test_completion_record_created(self, task_service: TaskService) -> None:
        """Completing a recurring task creates a completion record."""
        today = date.today()
        task_service.add_task(
            "Daily task", due_date=today,
            recurrence=RecurrencePattern(type=RecurrenceType.DAILY),
        )
        task_service.toggle_complete(1)

        records = task_service.get_task_history(1)
        assert len(records) == 1
        assert records[0].original_due_date == today
        assert records[0].task_title == "Daily task"

    def test_multiple_completions_multiple_records(self, task_service: TaskService) -> None:
        """Multiple completions create multiple records."""
        today = date.today()
        task_service.add_task(
            "Daily task", due_date=today,
            recurrence=RecurrencePattern(type=RecurrenceType.DAILY),
        )
        # Complete original (ID 1) → creates next (ID 2)
        task_service.toggle_complete(1)
        # Complete next (ID 2) → creates next (ID 3)
        task_service.toggle_complete(2)

        # Both completions share the same group
        records = task_service.get_task_history(1)
        assert len(records) == 2

    def test_non_recurring_task_no_history(self, populated_service: TaskService) -> None:
        """Non-recurring task returns empty history."""
        records = populated_service.get_task_history(1)
        assert records == []

    def test_history_nonexistent_task_raises(self, task_service: TaskService) -> None:
        """Getting history for nonexistent task raises TaskNotFoundError."""
        with pytest.raises(TaskNotFoundError):
            task_service.get_task_history(999)


class TestTaskServiceUpdateRecurrence:
    """Tests for updating tasks with recurrence fields."""

    def test_update_add_recurrence(self, task_service: TaskService) -> None:
        """Can add recurrence to a one-time task with due date."""
        today = date.today()
        task_service.add_task("Task", due_date=today)
        task = task_service.update_task(
            1, recurrence=RecurrencePattern(type=RecurrenceType.WEEKLY),
        )
        assert task.recurrence.type == RecurrenceType.WEEKLY
        assert task.recurrence_group_id is not None

    def test_update_clear_recurrence(self, task_service: TaskService) -> None:
        """Can clear recurrence from a recurring task."""
        today = date.today()
        task_service.add_task(
            "Task", due_date=today,
            recurrence=RecurrencePattern(type=RecurrenceType.DAILY),
        )
        task = task_service.update_task(1, recurrence=None)
        assert task.recurrence is None

    def test_update_recurrence_without_due_date_raises(self, task_service: TaskService) -> None:
        """Adding recurrence to task without due date raises ValidationError."""
        task_service.add_task("Task")
        with pytest.raises(ValidationError, match="require a due date"):
            task_service.update_task(
                1, recurrence=RecurrencePattern(type=RecurrenceType.WEEKLY),
            )

    def test_update_due_time(self, task_service: TaskService) -> None:
        """Can update due time on a task."""
        task_service.add_task("Task", due_date=date.today())
        task = task_service.update_task(1, due_time=time(14, 30))
        assert task.due_time == time(14, 30)

    def test_update_clear_due_time(self, task_service: TaskService) -> None:
        """Can clear due time from a task."""
        task_service.add_task("Task", due_date=date.today(), due_time=time(14, 30))
        task = task_service.update_task(1, due_time=None)
        assert task.due_time is None
