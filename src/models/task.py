"""Task entity model for the todo application."""

from dataclasses import dataclass, field
from datetime import date, datetime
from typing import Optional

from src.models.priority import Priority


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
    ) -> None:
        """Update task fields.

        Args:
            title: New title (if provided, cannot be empty)
            description: New description (can be None to clear)
            priority: New priority level
            tags: New tags list (replaces existing)
            due_date: New due date (None to clear, ... to skip)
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
    def due_date_status(self) -> str:
        """Return the due date status string."""
        if self.due_date is None:
            return ""
        today = date.today()
        if self.due_date < today:
            return "OVERDUE"
        elif self.due_date == today:
            return "Due Today"
        else:
            return self.due_date.strftime("%Y-%m-%d")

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
        return " ".join(parts)
