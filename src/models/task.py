"""Task entity model for the todo application."""

from dataclasses import dataclass, field
from datetime import date, datetime, time
from typing import Optional

from src.models.priority import Priority
from src.models.recurrence import RecurrencePattern


@dataclass
class Task:
    """Represents a single todo item.

    Attributes:
        id: Unique numeric identifier (auto-generated, immutable)
        title: Required text describing the task (1-200 characters)
        description: Optional additional details (0-1000 characters)
        completed: Boolean status indicating if task is done (default: False)
        created_at: Timestamp when task was created (auto-set)
        priority: Task priority level (default: MEDIUM)
        tags: List of category tags (default: empty)
        due_date: Optional deadline date (default: None)
    """

    id: int
    title: str
    description: Optional[str] = None
    completed: bool = False
    created_at: datetime = field(default_factory=datetime.now)
    priority: Priority = Priority.MEDIUM
    tags: list[str] = field(default_factory=list)
    due_date: Optional[date] = None
    due_time: Optional[time] = None
    recurrence: Optional[RecurrencePattern] = None
    recurrence_group_id: Optional[int] = None

    def __post_init__(self) -> None:
        """Validate task data after initialization."""
        if not self.title or not self.title.strip():
            raise ValueError("Task title cannot be empty")
        if len(self.title) > 200:
            raise ValueError("Task title cannot exceed 200 characters")
        if self.description is not None and len(self.description) > 1000:
            raise ValueError("Task description cannot exceed 1000 characters")
        if not isinstance(self.priority, Priority):
            raise ValueError("Priority must be a valid Priority enum value")
        if len(self.tags) > 10:
            raise ValueError("Maximum 10 tags per task")
        for tag in self.tags:
            if len(tag) > 30:
                raise ValueError(f'Tag "{tag}" exceeds 30 characters')

    def toggle_complete(self) -> None:
        """Toggle the completion status of the task."""
        self.completed = not self.completed

    def update(
        self,
        title: Optional[str] = None,
        description: Optional[str] = None,
        priority: Optional[Priority] = None,
        tags: Optional[list[str]] = None,
        due_date: object = ...,  # sentinel: ... means not provided, None means clear
        due_time: object = ...,  # sentinel: ... means not provided, None means clear
        recurrence: object = ...,  # sentinel: ... means not provided, None means clear
    ) -> None:
        """Update task fields.

        Args:
            title: New title (if provided, cannot be empty)
            description: New description (can be None to clear)
            priority: New priority level
            tags: New tags list (replaces existing)
            due_date: New due date (None to clear, ... to skip)
            due_time: New due time (None to clear, ... to skip)
            recurrence: New recurrence pattern (None to clear, ... to skip)
        """
        if title is not None:
            if not title.strip():
                raise ValueError("Task title cannot be empty")
            if len(title) > 200:
                raise ValueError("Task title cannot exceed 200 characters")
            self.title = title.strip()

        if description is not None:
            if len(description) > 1000:
                raise ValueError("Task description cannot exceed 1000 characters")
            self.description = description if description.strip() else None

        if priority is not None:
            if not isinstance(priority, Priority):
                raise ValueError("Priority must be a valid Priority enum value")
            self.priority = priority

        if tags is not None:
            if len(tags) > 10:
                raise ValueError("Maximum 10 tags per task")
            for tag in tags:
                if len(tag) > 30:
                    raise ValueError(f'Tag "{tag}" exceeds 30 characters')
            self.tags = tags

        if due_date is not ...:
            self.due_date = due_date

        if due_time is not ...:
            self.due_time = due_time

        if recurrence is not ...:
            self.recurrence = recurrence

    def add_tag(self, tag: str) -> None:
        """Add a normalized tag (no duplicates).

        Args:
            tag: Tag to add (will be lowercased and trimmed)
        """
        normalized = tag.strip().lower()
        if not normalized:
            return
        if len(normalized) > 30:
            raise ValueError(f'Tag "{normalized}" exceeds 30 characters')
        if len(self.tags) >= 10:
            raise ValueError("Maximum 10 tags per task")
        if normalized not in self.tags:
            self.tags.append(normalized)

    def remove_tag(self, tag: str) -> None:
        """Remove a tag by name.

        Args:
            tag: Tag to remove (case-insensitive)
        """
        normalized = tag.strip().lower()
        if normalized in self.tags:
            self.tags.remove(normalized)

    @property
    def is_recurring(self) -> bool:
        """Return True if this task has a recurrence pattern."""
        return self.recurrence is not None

    @property
    def recurrence_display(self) -> str:
        """Return recurrence pattern display string or empty if non-recurring."""
        if self.recurrence is None:
            return ""
        return self.recurrence.display

    @property
    def due_datetime_display(self) -> str:
        """Return formatted due date+time string."""
        if self.due_date is None:
            return ""
        if self.due_time is not None:
            return f"{self.due_date.strftime('%Y-%m-%d')} {self.due_time.strftime('%H:%M')}"
        return self.due_date.strftime("%Y-%m-%d")

    @property
    def due_date_status(self) -> str:
        """Return the due date status string, considering time if set."""
        if self.due_date is None:
            return ""
        today = date.today()
        now = datetime.now().time()
        if self.due_date < today:
            return "OVERDUE"
        elif self.due_date == today:
            if self.due_time is not None and now > self.due_time:
                return "OVERDUE"
            return "Due Today"
        else:
            return self.due_datetime_display

    @property
    def priority_display(self) -> str:
        """Return the priority display format."""
        return self.priority.display

    @property
    def tags_display(self) -> str:
        """Return formatted tags string."""
        if not self.tags:
            return ""
        return " ".join(f"[{tag}]" for tag in self.tags)

    @property
    def status_display(self) -> str:
        """Return a display string for the task status."""
        return "[✓]" if self.completed else "[ ]"

    def __str__(self) -> str:
        """Return a string representation of the task."""
        parts = [f"{self.id}.", self.priority_display, self.status_display, self.title]
        if self.description:
            parts.append(f"- {self.description}")
        if self.tags:
            parts.append(self.tags_display)
        if self.due_date is not None:
            parts.append(f"({self.due_date_status})")
        if self.recurrence is not None:
            parts.append(f"[R:{self.recurrence_display}]")
        return " ".join(parts)
