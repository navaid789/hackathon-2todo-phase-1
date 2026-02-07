"""Unit tests for the Task model."""

import pytest
from datetime import date, datetime, time, timedelta
from src.models.task import Task
from src.models.recurrence import RecurrencePattern, RecurrenceType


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

    def test_str_with_recurrence(self) -> None:
        """String representation includes recurrence indicator."""
        task = Task(
            id=1, title="Meeting",
            due_date=date(2026, 3, 1),
            recurrence=RecurrencePattern(type=RecurrenceType.WEEKLY),
        )
        result = str(task)
        assert "[R:Weekly]" in result


# ============================================================
# New fields and properties tests (Phase 2)
# ============================================================


class TestTaskNewFieldDefaults:
    """Tests for new Task field defaults (due_time, recurrence, recurrence_group_id)."""

    def test_due_time_default_none(self) -> None:
        task = Task(id=1, title="Test")
        assert task.due_time is None

    def test_recurrence_default_none(self) -> None:
        task = Task(id=1, title="Test")
        assert task.recurrence is None

    def test_recurrence_group_id_default_none(self) -> None:
        task = Task(id=1, title="Test")
        assert task.recurrence_group_id is None

    def test_create_task_with_all_new_fields(self) -> None:
        task = Task(
            id=1,
            title="Weekly meeting",
            due_date=date(2026, 3, 1),
            due_time=time(10, 0),
            recurrence=RecurrencePattern(type=RecurrenceType.WEEKLY),
            recurrence_group_id=1,
        )
        assert task.due_time == time(10, 0)
        assert task.recurrence.type == RecurrenceType.WEEKLY
        assert task.recurrence_group_id == 1


class TestTaskIsRecurring:
    """Tests for Task.is_recurring property."""

    def test_non_recurring_task(self) -> None:
        task = Task(id=1, title="Test")
        assert task.is_recurring is False

    def test_recurring_task(self) -> None:
        task = Task(
            id=1, title="Test",
            due_date=date(2026, 3, 1),
            recurrence=RecurrencePattern(type=RecurrenceType.DAILY),
        )
        assert task.is_recurring is True


class TestTaskRecurrenceDisplay:
    """Tests for Task.recurrence_display property."""

    def test_no_recurrence(self) -> None:
        task = Task(id=1, title="Test")
        assert task.recurrence_display == ""

    def test_daily_recurrence(self) -> None:
        task = Task(
            id=1, title="Test",
            due_date=date(2026, 3, 1),
            recurrence=RecurrencePattern(type=RecurrenceType.DAILY),
        )
        assert task.recurrence_display == "Daily"

    def test_weekly_recurrence(self) -> None:
        task = Task(
            id=1, title="Test",
            due_date=date(2026, 3, 1),
            recurrence=RecurrencePattern(type=RecurrenceType.WEEKLY),
        )
        assert task.recurrence_display == "Weekly"

    def test_custom_recurrence(self) -> None:
        task = Task(
            id=1, title="Test",
            due_date=date(2026, 3, 1),
            recurrence=RecurrencePattern(type=RecurrenceType.CUSTOM, interval=5),
        )
        assert task.recurrence_display == "Every 5 days"


class TestTaskDueDatetimeDisplay:
    """Tests for Task.due_datetime_display property."""

    def test_no_due_date(self) -> None:
        task = Task(id=1, title="Test")
        assert task.due_datetime_display == ""

    def test_date_only(self) -> None:
        task = Task(id=1, title="Test", due_date=date(2026, 3, 1))
        assert task.due_datetime_display == "2026-03-01"

    def test_date_and_time(self) -> None:
        task = Task(id=1, title="Test", due_date=date(2026, 3, 1), due_time=time(14, 30))
        assert task.due_datetime_display == "2026-03-01 14:30"

    def test_midnight_time(self) -> None:
        task = Task(id=1, title="Test", due_date=date(2026, 3, 1), due_time=time(0, 0))
        assert task.due_datetime_display == "2026-03-01 00:00"


class TestTaskDueDateStatusEnhanced:
    """Tests for enhanced due_date_status with time awareness."""

    def test_overdue_date(self) -> None:
        task = Task(id=1, title="Test", due_date=date(2020, 1, 1))
        assert task.due_date_status == "OVERDUE"

    def test_no_due_date(self) -> None:
        task = Task(id=1, title="Test")
        assert task.due_date_status == ""

    def test_future_date_shows_datetime_display(self) -> None:
        future = date.today() + timedelta(days=30)
        task = Task(id=1, title="Test", due_date=future)
        assert task.due_date_status == future.strftime("%Y-%m-%d")

    def test_future_date_with_time_shows_both(self) -> None:
        future = date.today() + timedelta(days=30)
        task = Task(id=1, title="Test", due_date=future, due_time=time(14, 30))
        assert task.due_date_status == f"{future.strftime('%Y-%m-%d')} 14:30"


class TestTaskUpdateNewFields:
    """Tests for Task.update() with new recurrence and due_time fields."""

    def test_update_due_time(self) -> None:
        task = Task(id=1, title="Test", due_date=date(2026, 3, 1))
        task.update(due_time=time(14, 30))
        assert task.due_time == time(14, 30)

    def test_update_clear_due_time(self) -> None:
        task = Task(id=1, title="Test", due_date=date(2026, 3, 1), due_time=time(14, 30))
        task.update(due_time=None)
        assert task.due_time is None

    def test_update_due_time_sentinel_no_change(self) -> None:
        task = Task(id=1, title="Test", due_date=date(2026, 3, 1), due_time=time(14, 30))
        task.update(due_time=...)
        assert task.due_time == time(14, 30)

    def test_update_recurrence(self) -> None:
        task = Task(id=1, title="Test", due_date=date(2026, 3, 1))
        pattern = RecurrencePattern(type=RecurrenceType.WEEKLY)
        task.update(recurrence=pattern)
        assert task.recurrence == pattern

    def test_update_clear_recurrence(self) -> None:
        task = Task(
            id=1, title="Test",
            due_date=date(2026, 3, 1),
            recurrence=RecurrencePattern(type=RecurrenceType.WEEKLY),
        )
        task.update(recurrence=None)
        assert task.recurrence is None

    def test_update_recurrence_sentinel_no_change(self) -> None:
        pattern = RecurrencePattern(type=RecurrenceType.WEEKLY)
        task = Task(id=1, title="Test", due_date=date(2026, 3, 1), recurrence=pattern)
        task.update(recurrence=...)
        assert task.recurrence == pattern
