"""Input validation utilities for the todo application."""

from datetime import date, datetime, time
from typing import Optional

from src.lib.exceptions import ValidationError
from src.models.priority import Priority
from src.models.recurrence import RecurrencePattern


def validate_title(title: str) -> str:
    """Validate and normalize a task title.

    Args:
        title: The title to validate

    Returns:
        The normalized (stripped) title

    Raises:
        ValidationError: If title is empty or exceeds 200 characters
    """
    if not title or not title.strip():
        raise ValidationError("Title cannot be empty.")

    title = title.strip()

    if len(title) > 200:
        raise ValidationError("Title cannot exceed 200 characters.")

    return title


def validate_description(description: str | None) -> str | None:
    """Validate and normalize a task description.

    Args:
        description: The description to validate (can be None or empty)

    Returns:
        The normalized description or None if empty

    Raises:
        ValidationError: If description exceeds 1000 characters
    """
    if description is None or not description.strip():
        return None

    description = description.strip()

    if len(description) > 1000:
        raise ValidationError("Description cannot exceed 1000 characters.")

    return description


def validate_id(id_input: str) -> int:
    """Validate and parse a task ID from string input.

    Args:
        id_input: The ID string to validate

    Returns:
        The parsed integer ID

    Raises:
        ValidationError: If input is not a valid positive integer
    """
    if not id_input or not id_input.strip():
        raise ValidationError("Please enter a valid number.")

    try:
        task_id = int(id_input.strip())
    except ValueError:
        raise ValidationError("Please enter a valid number.")

    if task_id <= 0:
        raise ValidationError("Task ID must be a positive number.")

    return task_id


def validate_priority(priority_input: str) -> Priority:
    """Validate and parse a priority string.

    Args:
        priority_input: The priority string (e.g., "high", "h", "1")

    Returns:
        The matching Priority enum value

    Raises:
        ValidationError: If input is not a valid priority
    """
    if not priority_input or not priority_input.strip():
        return Priority.MEDIUM

    try:
        return Priority.from_string(priority_input.strip())
    except ValueError:
        raise ValidationError("Invalid priority. Use high, medium, or low.")


def validate_tags(tags_input: str) -> list[str]:
    """Validate and normalize comma-separated tags.

    Args:
        tags_input: Comma-separated tag string

    Returns:
        List of normalized (lowercase, trimmed) tags

    Raises:
        ValidationError: If any tag exceeds 30 chars or more than 10 tags
    """
    if not tags_input or not tags_input.strip():
        return []

    raw_tags = [t.strip().lower() for t in tags_input.split(",")]
    tags = [t for t in raw_tags if t]  # Remove empty strings

    if len(tags) > 10:
        raise ValidationError("Maximum 10 tags per task.")

    for tag in tags:
        if len(tag) > 30:
            raise ValidationError(f'Tag "{tag}" exceeds 30 characters.')

    return tags


def validate_due_date(date_input: str) -> date | None:
    """Validate and parse a due date string.

    Args:
        date_input: Date string in YYYY-MM-DD format, or empty/clear

    Returns:
        Parsed date object, or None if empty or 'clear'

    Raises:
        ValidationError: If date format is invalid
    """
    if not date_input or not date_input.strip():
        return None

    date_input = date_input.strip().lower()

    if date_input == "clear":
        return None

    try:
        return datetime.strptime(date_input, "%Y-%m-%d").date()
    except ValueError:
        raise ValidationError("Invalid date format. Use YYYY-MM-DD.")


def validate_due_datetime(date_input: str) -> tuple[Optional[date], Optional[time]]:
    """Validate and parse a due date+time string.

    Supports "YYYY-MM-DD" (date only) and "YYYY-MM-DD HH:MM" (date+time).

    Args:
        date_input: Date/time string, or empty/clear

    Returns:
        Tuple of (date or None, time or None)

    Raises:
        ValidationError: If format is invalid
    """
    if not date_input or not date_input.strip():
        return (None, None)

    date_input = date_input.strip()

    if date_input.lower() == "clear":
        return (None, None)

    # Try date+time format first
    if " " in date_input:
        parts = date_input.split(" ", 1)
        date_part = parts[0]
        time_part = parts[1].strip()

        try:
            parsed_date = datetime.strptime(date_part, "%Y-%m-%d").date()
        except ValueError:
            raise ValidationError("Invalid date format. Use YYYY-MM-DD.")

        try:
            parsed_time = datetime.strptime(time_part, "%H:%M").time()
        except ValueError:
            raise ValidationError("Invalid time format. Use HH:MM (24-hour).")

        return (parsed_date, parsed_time)

    # Date-only format
    try:
        parsed_date = datetime.strptime(date_input, "%Y-%m-%d").date()
        return (parsed_date, None)
    except ValueError:
        raise ValidationError("Invalid date format. Use YYYY-MM-DD.")


def validate_recurrence(recurrence_input: str) -> Optional[RecurrencePattern]:
    """Validate and parse a recurrence string.

    Args:
        recurrence_input: Recurrence string (daily/weekly/monthly/every N days/empty/clear)

    Returns:
        RecurrencePattern or None

    Raises:
        ValidationError: If the format is invalid
    """
    if not recurrence_input or not recurrence_input.strip():
        return None

    try:
        return RecurrencePattern.from_string(recurrence_input)
    except ValueError as e:
        raise ValidationError(str(e))
