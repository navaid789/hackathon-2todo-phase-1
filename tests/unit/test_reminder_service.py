"""Unit tests for ReminderService."""

from datetime import date, datetime, time, timedelta
from unittest.mock import patch

import pytest
from src.models.recurrence import RecurrencePattern, RecurrenceType
from src.services.reminder_service import ReminderService
from src.services.task_service import TaskService


@pytest.fixture
def reminder_service(task_service: TaskService) -> ReminderService:
    """Create a ReminderService for testing."""
    return ReminderService(task_service)


class TestGetOverdueTasks:
    """Tests for ReminderService.get_overdue_tasks()."""

    def test_overdue_by_date(self, task_service: TaskService) -> None:
        """Task with past due date is overdue."""
        task_service.add_task("Old task", due_date=date.today() - timedelta(days=1))
        rs = ReminderService(task_service)
        overdue = rs.get_overdue_tasks()
        assert len(overdue) == 1
        assert overdue[0].title == "Old task"

    def test_future_task_not_overdue(self, task_service: TaskService) -> None:
        """Task with future due date is not overdue."""
        task_service.add_task("Future task", due_date=date.today() + timedelta(days=1))
        rs = ReminderService(task_service)
        assert rs.get_overdue_tasks() == []

    def test_completed_task_not_overdue(self, task_service: TaskService) -> None:
        """Completed task is not overdue even if past due."""
        task_service.add_task("Done task", due_date=date.today() - timedelta(days=1))
        task_service.toggle_complete(1)
        rs = ReminderService(task_service)
        assert rs.get_overdue_tasks() == []

    def test_no_due_date_not_overdue(self, task_service: TaskService) -> None:
        """Task without due date is not overdue."""
        task_service.add_task("No deadline")
        rs = ReminderService(task_service)
        assert rs.get_overdue_tasks() == []

    def test_no_tasks_returns_empty(self, task_service: TaskService) -> None:
        """No tasks returns empty list."""
        rs = ReminderService(task_service)
        assert rs.get_overdue_tasks() == []

    def test_overdue_by_time(self, task_service: TaskService) -> None:
        """Task due today with past time is overdue."""
        task_service.add_task(
            "Past time task",
            due_date=date.today(),
            due_time=time(0, 0),  # midnight, always past
        )
        rs = ReminderService(task_service)
        # Only overdue if current time > due time
        overdue = rs.get_overdue_tasks()
        # Since time(0,0) is always past, this should be overdue
        assert len(overdue) == 1


class TestGetUpcomingTasks:
    """Tests for ReminderService.get_upcoming_tasks()."""

    def test_due_today_is_upcoming(self, task_service: TaskService) -> None:
        """Task due today (no time) is upcoming."""
        task_service.add_task("Today task", due_date=date.today())
        rs = ReminderService(task_service)
        upcoming = rs.get_upcoming_tasks(hours=24)
        assert len(upcoming) == 1

    def test_overdue_not_in_upcoming(self, task_service: TaskService) -> None:
        """Overdue tasks are excluded from upcoming."""
        task_service.add_task("Old task", due_date=date.today() - timedelta(days=1))
        rs = ReminderService(task_service)
        assert rs.get_upcoming_tasks(hours=24) == []

    def test_far_future_not_upcoming(self, task_service: TaskService) -> None:
        """Task due in 30 days is not upcoming (24h window)."""
        task_service.add_task("Far task", due_date=date.today() + timedelta(days=30))
        rs = ReminderService(task_service)
        assert rs.get_upcoming_tasks(hours=24) == []

    def test_completed_not_upcoming(self, task_service: TaskService) -> None:
        """Completed tasks are not upcoming."""
        task_service.add_task("Done today", due_date=date.today())
        task_service.toggle_complete(1)
        rs = ReminderService(task_service)
        assert rs.get_upcoming_tasks(hours=24) == []

    def test_no_due_date_not_upcoming(self, task_service: TaskService) -> None:
        """Task without due date is not upcoming."""
        task_service.add_task("No deadline")
        rs = ReminderService(task_service)
        assert rs.get_upcoming_tasks(hours=24) == []


class TestGetUrgentTasks:
    """Tests for ReminderService.get_urgent_tasks()."""

    def test_no_time_not_urgent(self, task_service: TaskService) -> None:
        """Tasks without specific time are not urgent."""
        task_service.add_task("Today task", due_date=date.today())
        rs = ReminderService(task_service)
        assert rs.get_urgent_tasks(minutes=60) == []

    def test_overdue_not_urgent(self, task_service: TaskService) -> None:
        """Overdue tasks are not in urgent list."""
        task_service.add_task(
            "Past task",
            due_date=date.today() - timedelta(days=1),
            due_time=time(10, 0),
        )
        rs = ReminderService(task_service)
        assert rs.get_urgent_tasks(minutes=60) == []

    def test_no_tasks_returns_empty(self, task_service: TaskService) -> None:
        """No tasks returns empty list."""
        rs = ReminderService(task_service)
        assert rs.get_urgent_tasks(minutes=60) == []


class TestMixedReminders:
    """Tests for mixed overdue and upcoming scenarios."""

    def test_mixed_overdue_and_upcoming(self, task_service: TaskService) -> None:
        """Both overdue and upcoming tasks are found correctly."""
        today = date.today()
        task_service.add_task("Overdue task", due_date=today - timedelta(days=1))
        task_service.add_task("Today task", due_date=today)
        task_service.add_task("Future task", due_date=today + timedelta(days=30))

        rs = ReminderService(task_service)
        overdue = rs.get_overdue_tasks()
        upcoming = rs.get_upcoming_tasks(hours=24)

        assert len(overdue) == 1
        assert overdue[0].title == "Overdue task"
        assert len(upcoming) == 1
        assert upcoming[0].title == "Today task"
