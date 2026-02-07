"""In-memory storage for tasks."""

from datetime import date, time
from typing import Optional

from src.models.priority import Priority
from src.models.recurrence import CompletionRecord, RecurrencePattern
from src.models.task import Task


class TaskStore:
    """In-memory storage for Task objects.

    Manages the collection of tasks during a session.
    IDs are sequential integers starting from 1 and are never reused.
    """

    def __init__(self) -> None:
        """Initialize an empty task store."""
        self._tasks: dict[int, Task] = {}
        self._next_id: int = 1
        self._next_group_id: int = 1
        self._completion_records: dict[int, list[CompletionRecord]] = {}

    def add(self, task: Task) -> Task:
        """Add a task to the store, assigning it the next available ID.

        For recurring tasks without a group ID, a new group ID is assigned.

        Args:
            task: The task to add (id field will be overwritten)

        Returns:
            The task with its assigned ID
        """
        # Assign group ID for recurring tasks that don't already have one
        group_id = task.recurrence_group_id
        if task.recurrence is not None and group_id is None:
            group_id = self._next_group_id
            self._next_group_id += 1

        new_task = Task(
            id=self._next_id,
            title=task.title,
            description=task.description,
            completed=task.completed,
            created_at=task.created_at,
            priority=task.priority,
            tags=list(task.tags),
            due_date=task.due_date,
            due_time=task.due_time,
            recurrence=task.recurrence,
            recurrence_group_id=group_id,
        )
        self._tasks[self._next_id] = new_task
        self._next_id += 1
        return new_task

    def get(self, task_id: int) -> Optional[Task]:
        """Get a task by its ID.

        Args:
            task_id: The ID of the task to retrieve

        Returns:
            The task if found, None otherwise
        """
        return self._tasks.get(task_id)

    def get_all(self) -> list[Task]:
        """Get all tasks, ordered by ID.

        Returns:
            List of all tasks sorted by ID
        """
        return [self._tasks[task_id] for task_id in sorted(self._tasks.keys())]

    def update(
        self,
        task_id: int,
        title: Optional[str] = None,
        description: Optional[str] = None,
        priority: Optional[Priority] = None,
        tags: Optional[list[str]] = None,
        due_date: object = ...,
        due_time: object = ...,
        recurrence: object = ...,
    ) -> Optional[Task]:
        """Update a task's fields.

        Args:
            task_id: The ID of the task to update
            title: New title (if provided)
            description: New description (if provided, use empty string to clear)
            priority: New priority level (if provided)
            tags: New tags list (if provided, replaces existing)
            due_date: New due date (None to clear, ... to skip)
            due_time: New due time (None to clear, ... to skip)
            recurrence: New recurrence pattern (None to clear, ... to skip)

        Returns:
            The updated task if found, None otherwise
        """
        task = self._tasks.get(task_id)
        if task is None:
            return None

        if title is not None:
            task.title = title
        if description is not None:
            task.description = description if description else None
        if priority is not None:
            task.priority = priority
        if tags is not None:
            task.tags = tags
        if due_date is not ...:
            task.due_date = due_date
        if due_time is not ...:
            task.due_time = due_time
        if recurrence is not ...:
            task.recurrence = recurrence
            # Assign group ID when recurrence is added to a task that doesn't have one
            if recurrence is not None and task.recurrence_group_id is None:
                task.recurrence_group_id = self._next_group_id
                self._next_group_id += 1

        return task

    def delete(self, task_id: int) -> bool:
        """Delete a task by its ID.

        Args:
            task_id: The ID of the task to delete

        Returns:
            True if the task was deleted, False if not found
        """
        if task_id in self._tasks:
            del self._tasks[task_id]
            return True
        return False

    def toggle_complete(self, task_id: int) -> Optional[Task]:
        """Toggle the completion status of a task.

        Args:
            task_id: The ID of the task to toggle

        Returns:
            The updated task if found, None otherwise
        """
        task = self._tasks.get(task_id)
        if task is None:
            return None

        task.toggle_complete()
        return task

    def add_completion_record(self, record: CompletionRecord) -> None:
        """Add a completion record for a recurring task group.

        Args:
            record: The completion record to store
        """
        group_id = record.recurrence_group_id
        if group_id not in self._completion_records:
            self._completion_records[group_id] = []
        self._completion_records[group_id].append(record)

    def get_completion_records(self, group_id: int) -> list[CompletionRecord]:
        """Get all completion records for a recurrence group.

        Args:
            group_id: The recurrence group ID

        Returns:
            List of completion records, ordered by completion time
        """
        return list(self._completion_records.get(group_id, []))

    def count(self) -> int:
        """Get the total number of tasks."""
        return len(self._tasks)

    def count_completed(self) -> int:
        """Get the number of completed tasks."""
        return sum(1 for task in self._tasks.values() if task.completed)

    def count_pending(self) -> int:
        """Get the number of pending (incomplete) tasks."""
        return sum(1 for task in self._tasks.values() if not task.completed)
