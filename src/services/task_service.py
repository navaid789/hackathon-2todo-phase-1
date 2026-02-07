"""Business logic service for task operations."""

from datetime import date, datetime, time
from typing import Optional

from src.models.priority import Priority
from src.models.recurrence import CompletionRecord, RecurrencePattern, ToggleResult
from src.models.task import Task
from src.services.task_store import TaskStore
from src.lib.exceptions import TaskNotFoundError, ValidationError
from src.lib.validators import (
    validate_title,
    validate_description,
    validate_priority,
    validate_tags,
    validate_due_date,
)


class TaskService:
    """Service layer for task operations with validation.

    Wraps TaskStore with input validation and business rules.
    """

    def __init__(self, store: Optional[TaskStore] = None) -> None:
        """Initialize the service with a task store."""
        self._store = store if store is not None else TaskStore()

    def add_task(
        self,
        title: str,
        description: Optional[str] = None,
        priority: Priority = Priority.MEDIUM,
        tags: Optional[list[str]] = None,
        due_date: Optional[date] = None,
        due_time: Optional[time] = None,
        recurrence: Optional[RecurrencePattern] = None,
    ) -> Task:
        """Create and add a new task.

        Args:
            title: The task title (required, 1-200 chars)
            description: Optional description (0-1000 chars)
            priority: Task priority level (default: MEDIUM)
            tags: Optional list of tags
            due_date: Optional deadline date
            due_time: Optional deadline time
            recurrence: Optional recurrence pattern

        Returns:
            The created task with assigned ID

        Raises:
            ValidationError: If validation fails
        """
        validated_title = validate_title(title)
        validated_description = validate_description(description)

        if recurrence is not None and due_date is None:
            raise ValidationError("Recurring tasks require a due date.")

        task = Task(
            id=0,  # Will be assigned by store
            title=validated_title,
            description=validated_description,
            priority=priority,
            tags=tags if tags is not None else [],
            due_date=due_date,
            due_time=due_time,
            recurrence=recurrence,
        )

        return self._store.add(task)

    def get_task(self, task_id: int) -> Task:
        """Get a task by ID.

        Raises:
            TaskNotFoundError: If task with given ID doesn't exist
        """
        task = self._store.get(task_id)
        if task is None:
            raise TaskNotFoundError(task_id)
        return task

    def get_all_tasks(self) -> list[Task]:
        """Get all tasks ordered by ID."""
        return self._store.get_all()

    def update_task(
        self,
        task_id: int,
        title: Optional[str] = None,
        description: Optional[str] = None,
        priority: Optional[Priority] = None,
        tags: Optional[list[str]] = None,
        due_date: object = ...,
        due_time: object = ...,
        recurrence: object = ...,
    ) -> Task:
        """Update a task's fields.

        Args:
            task_id: The ID of the task to update
            title: New title (if provided)
            description: New description (if provided)
            priority: New priority (if provided)
            tags: New tags list (if provided, replaces existing)
            due_date: New due date (None to clear, ... to skip)
            due_time: New due time (None to clear, ... to skip)
            recurrence: New recurrence pattern (None to clear, ... to skip)

        Raises:
            TaskNotFoundError: If task doesn't exist
            ValidationError: If validation fails
        """
        task = self._store.get(task_id)
        if task is None:
            raise TaskNotFoundError(task_id)

        # Validate recurrence requires due date
        if recurrence is not ... and recurrence is not None:
            effective_due = task.due_date
            if due_date is not ...:
                effective_due = due_date
            if effective_due is None:
                raise ValidationError("Recurring tasks require a due date. Please set a due date first.")

        validated_title = None
        validated_description = None

        if title is not None:
            validated_title = validate_title(title)

        if description is not None:
            validated_description = validate_description(description) if description else ""

        updated_task = self._store.update(
            task_id,
            title=validated_title,
            description=validated_description,
            priority=priority,
            tags=tags,
            due_date=due_date,
            due_time=due_time,
            recurrence=recurrence,
        )

        return updated_task  # type: ignore

    def delete_task(self, task_id: int) -> bool:
        """Delete a task by ID.

        Raises:
            TaskNotFoundError: If task doesn't exist
        """
        if not self._store.delete(task_id):
            raise TaskNotFoundError(task_id)
        return True

    def toggle_complete(self, task_id: int) -> ToggleResult:
        """Toggle a task's completion status.

        For recurring tasks being completed, auto-creates the next occurrence
        and records a CompletionRecord.

        Returns:
            ToggleResult with the toggled task and optional next task

        Raises:
            TaskNotFoundError: If task doesn't exist
        """
        task = self._store.toggle_complete(task_id)
        if task is None:
            raise TaskNotFoundError(task_id)

        next_task = None
        # Auto-reschedule: only when completing (not un-completing) a recurring task
        if task.completed and task.is_recurring and task.due_date is not None:
            # Record the completion
            record = CompletionRecord(
                recurrence_group_id=task.recurrence_group_id,
                completed_at=datetime.now(),
                original_due_date=task.due_date,
                original_due_time=task.due_time,
                task_title=task.title,
            )
            self._store.add_completion_record(record)

            # Calculate next due date
            next_due = task.recurrence.next_due_date(task.due_date)

            # Create next occurrence with same attributes
            next_instance = Task(
                id=0,  # Will be assigned by store
                title=task.title,
                description=task.description,
                priority=task.priority,
                tags=list(task.tags),
                due_date=next_due,
                due_time=task.due_time,
                recurrence=task.recurrence,
                recurrence_group_id=task.recurrence_group_id,
            )
            next_task = self._store.add(next_instance)

        return ToggleResult(completed_task=task, next_task=next_task)

    def get_stats(self) -> dict[str, int]:
        """Get task statistics."""
        return {
            "total": self._store.count(),
            "completed": self._store.count_completed(),
            "pending": self._store.count_pending(),
        }

    def get_task_history(self, task_id: int) -> list[CompletionRecord]:
        """Get completion history for a recurring task.

        Args:
            task_id: The task ID to get history for

        Returns:
            List of CompletionRecords for the task's recurrence group

        Raises:
            TaskNotFoundError: If task doesn't exist
        """
        task = self._store.get(task_id)
        if task is None:
            raise TaskNotFoundError(task_id)

        if task.recurrence_group_id is None:
            return []

        return self._store.get_completion_records(task.recurrence_group_id)

    def search_tasks(self, keyword: str) -> list[Task]:
        """Search tasks by keyword in title and description.

        Args:
            keyword: Search term (case-insensitive)

        Returns:
            List of matching tasks
        """
        if not keyword or not keyword.strip():
            return []

        keyword_lower = keyword.strip().lower()
        results = []
        for task in self._store.get_all():
            if keyword_lower in task.title.lower():
                results.append(task)
            elif task.description and keyword_lower in task.description.lower():
                results.append(task)
        return results

    def filter_tasks(
        self,
        status: Optional[str] = None,
        priority: Optional[Priority] = None,
        tag: Optional[str] = None,
        due_date_status: Optional[str] = None,
    ) -> list[Task]:
        """Filter tasks by criteria.

        Args:
            status: "complete", "incomplete", or None for all
            priority: Priority enum value to filter by
            tag: Tag string to filter by
            due_date_status: "overdue", "due_today", "upcoming", "no_due_date"

        Returns:
            List of tasks matching all provided criteria
        """
        tasks = self._store.get_all()

        if status is not None:
            if status == "complete":
                tasks = [t for t in tasks if t.completed]
            elif status == "incomplete":
                tasks = [t for t in tasks if not t.completed]

        if priority is not None:
            tasks = [t for t in tasks if t.priority == priority]

        if tag is not None:
            tag_lower = tag.strip().lower()
            tasks = [t for t in tasks if tag_lower in t.tags]

        if due_date_status is not None:
            today = date.today()
            if due_date_status == "overdue":
                tasks = [t for t in tasks if t.due_date is not None and t.due_date < today]
            elif due_date_status == "due_today":
                tasks = [t for t in tasks if t.due_date is not None and t.due_date == today]
            elif due_date_status == "upcoming":
                tasks = [t for t in tasks if t.due_date is not None and t.due_date > today]
            elif due_date_status == "no_due_date":
                tasks = [t for t in tasks if t.due_date is None]

        return tasks

    def sort_tasks(
        self,
        tasks: Optional[list[Task]] = None,
        sort_by: str = "id",
        ascending: bool = True,
    ) -> list[Task]:
        """Sort tasks by a given criterion.

        Args:
            tasks: List of tasks to sort (defaults to all tasks)
            sort_by: Sort key - "id", "due_date", "priority", "title", "created_date"
            ascending: Sort direction (True for ascending)

        Returns:
            New sorted list of tasks
        """
        if tasks is None:
            tasks = self._store.get_all()

        if sort_by == "due_date":
            # Tasks without due dates go to the end
            def due_date_key(t: Task) -> tuple:
                if t.due_date is None:
                    return (1, date.max)
                return (0, t.due_date)
            return sorted(tasks, key=due_date_key, reverse=not ascending)

        elif sort_by == "priority":
            return sorted(tasks, key=lambda t: t.priority.weight, reverse=not ascending)

        elif sort_by == "title":
            return sorted(tasks, key=lambda t: t.title.lower(), reverse=not ascending)

        elif sort_by == "created_date":
            return sorted(tasks, key=lambda t: t.created_at, reverse=not ascending)

        else:  # default: by id
            return sorted(tasks, key=lambda t: t.id, reverse=not ascending)
