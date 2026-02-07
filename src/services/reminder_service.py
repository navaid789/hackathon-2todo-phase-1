"""Reminder service for checking overdue and upcoming tasks."""

from datetime import date, datetime, timedelta
from typing import Optional

from src.models.task import Task
from src.services.task_service import TaskService


class ReminderService:
    """Service for checking task deadlines and generating reminders.

    Provides methods to find overdue, urgent (within 1 hour),
    and upcoming (within 24 hours) tasks.
    """

    def __init__(self, service: TaskService) -> None:
        """Initialize with a TaskService instance."""
        self._service = service

    def get_overdue_tasks(self) -> list[Task]:
        """Get all incomplete tasks that are past due.

        Returns:
            List of overdue, incomplete tasks
        """
        now = datetime.now()
        today = now.date()
        current_time = now.time()
        results = []

        for task in self._service.get_all_tasks():
            if task.completed or task.due_date is None:
                continue
            if task.due_date < today:
                results.append(task)
            elif task.due_date == today and task.due_time is not None and current_time > task.due_time:
                results.append(task)

        return results

    def get_upcoming_tasks(self, hours: int = 24) -> list[Task]:
        """Get all incomplete tasks due within the specified hours.

        Does not include overdue tasks.

        Args:
            hours: Number of hours ahead to check (default: 24)

        Returns:
            List of upcoming, incomplete tasks
        """
        now = datetime.now()
        today = now.date()
        current_time = now.time()
        cutoff = now + timedelta(hours=hours)
        results = []

        for task in self._service.get_all_tasks():
            if task.completed or task.due_date is None:
                continue

            # Build task datetime for comparison
            if task.due_time is not None:
                task_dt = datetime.combine(task.due_date, task.due_time)
            else:
                # Tasks without time are due at end of day
                task_dt = datetime.combine(task.due_date, datetime.max.time())

            # Skip overdue tasks
            if task.due_date < today:
                continue
            if task.due_date == today and task.due_time is not None and current_time > task.due_time:
                continue

            # Check if within window
            if now <= task_dt <= cutoff:
                results.append(task)

        return results

    def get_urgent_tasks(self, minutes: int = 60) -> list[Task]:
        """Get all incomplete tasks due within the specified minutes.

        Does not include overdue tasks.

        Args:
            minutes: Number of minutes ahead to check (default: 60)

        Returns:
            List of urgent, incomplete tasks
        """
        now = datetime.now()
        today = now.date()
        current_time = now.time()
        cutoff = now + timedelta(minutes=minutes)
        results = []

        for task in self._service.get_all_tasks():
            if task.completed or task.due_date is None:
                continue

            if task.due_time is None:
                continue  # Only tasks with specific times can be urgent

            task_dt = datetime.combine(task.due_date, task.due_time)

            # Skip overdue
            if task.due_date < today:
                continue
            if task.due_date == today and current_time > task.due_time:
                continue

            if now <= task_dt <= cutoff:
                results.append(task)

        return results
