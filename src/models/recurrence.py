"""Recurrence models for recurring task support."""

import calendar
from dataclasses import dataclass
from datetime import date, datetime, time
from enum import Enum
from typing import Optional

import re


class RecurrenceType(Enum):
    """Types of recurrence patterns."""

    DAILY = "daily"
    WEEKLY = "weekly"
    MONTHLY = "monthly"
    CUSTOM = "custom"


@dataclass
class RecurrencePattern:
    """Describes how a task repeats.

    Attributes:
        type: The recurrence type (daily/weekly/monthly/custom)
        interval: Days between occurrences. DAILY=1, WEEKLY=7, MONTHLY=special, CUSTOM=user value
    """

    type: RecurrenceType
    interval: int = 1

    def __post_init__(self) -> None:
        """Validate and auto-set interval for standard types."""
        if self.type == RecurrenceType.DAILY:
            self.interval = 1
        elif self.type == RecurrenceType.WEEKLY:
            self.interval = 7
        elif self.type == RecurrenceType.MONTHLY:
            self.interval = 0  # Special handling in next_due_date
        elif self.type == RecurrenceType.CUSTOM:
            if not (1 <= self.interval <= 365):
                raise ValueError("Recurrence interval must be between 1 and 365 days.")

    @property
    def display(self) -> str:
        """Return human-readable recurrence string."""
        if self.type == RecurrenceType.DAILY:
            return "Daily"
        elif self.type == RecurrenceType.WEEKLY:
            return "Weekly"
        elif self.type == RecurrenceType.MONTHLY:
            return "Monthly"
        else:
            return f"Every {self.interval} days"

    @classmethod
    def from_string(cls, value: str) -> Optional["RecurrencePattern"]:
        """Parse a recurrence string into a RecurrencePattern.

        Args:
            value: Recurrence string (daily/weekly/monthly/every N days/N/empty/clear)

        Returns:
            RecurrencePattern or None for empty/clear

        Raises:
            ValueError: If the format is invalid
        """
        if not value or not value.strip():
            return None

        value = value.strip().lower()

        if value == "clear":
            return None

        if value == "daily":
            return cls(type=RecurrenceType.DAILY)
        elif value == "weekly":
            return cls(type=RecurrenceType.WEEKLY)
        elif value == "monthly":
            return cls(type=RecurrenceType.MONTHLY)

        # Match "every N days" or "every N day"
        match = re.match(r"^every\s+(\d+)\s+days?$", value)
        if match:
            interval = int(match.group(1))
            return cls(type=RecurrenceType.CUSTOM, interval=interval)

        # Match plain number (shorthand for custom)
        if value.isdigit():
            interval = int(value)
            return cls(type=RecurrenceType.CUSTOM, interval=interval)

        raise ValueError(
            "Invalid recurrence. Use daily, weekly, monthly, or 'every N days'."
        )

    def next_due_date(self, current_due: date) -> date:
        """Calculate the next occurrence date from the current due date.

        Args:
            current_due: The current due date

        Returns:
            The next due date
        """
        if self.type == RecurrenceType.MONTHLY:
            # Advance to next month, capping day at month-end
            year = current_due.year
            month = current_due.month + 1
            if month > 12:
                month = 1
                year += 1
            max_day = calendar.monthrange(year, month)[1]
            day = min(current_due.day, max_day)
            return date(year, month, day)
        else:
            # DAILY, WEEKLY, or CUSTOM: add interval days
            from datetime import timedelta

            return current_due + timedelta(days=self.interval)


@dataclass
class CompletionRecord:
    """Tracks a single completion event for recurring task history.

    Attributes:
        recurrence_group_id: Links to the recurring task group
        completed_at: When the task was marked complete
        original_due_date: The due date of the completed instance
        original_due_time: The due time of the completed instance (if set)
        task_title: Snapshot of the task title at completion time
    """

    recurrence_group_id: int
    completed_at: datetime
    original_due_date: date
    original_due_time: Optional[time] = None
    task_title: str = ""


@dataclass
class ToggleResult:
    """Return type for toggle_complete when auto-rescheduling.

    Attributes:
        completed_task: The task that was just toggled
        next_task: The newly created next occurrence (None for non-recurring or un-completing)
    """

    completed_task: "object"  # Will be Task, forward ref avoids circular import
    next_task: Optional["object"] = None
