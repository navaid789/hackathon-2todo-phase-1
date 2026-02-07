"""Unit tests for input validators."""

from datetime import date, time

import pytest
from src.lib.validators import (
    validate_title,
    validate_description,
    validate_id,
    validate_priority,
    validate_tags,
    validate_due_date,
    validate_due_datetime,
    validate_recurrence,
)
from src.lib.exceptions import ValidationError
from src.models.priority import Priority
from src.models.recurrence import RecurrenceType


class TestValidateTitle:
    """Tests for validate_title()."""

    def test_valid_title(self) -> None:
        """Valid title is returned stripped."""
        assert validate_title("Buy groceries") == "Buy groceries"

    def test_title_with_whitespace(self) -> None:
        """Title with surrounding whitespace is stripped."""
        assert validate_title("  Buy groceries  ") == "Buy groceries"

    def test_empty_title_raises_error(self) -> None:
        """Empty title raises ValidationError."""
        with pytest.raises(ValidationError, match="cannot be empty"):
            validate_title("")

    def test_whitespace_only_title_raises_error(self) -> None:
        """Whitespace-only title raises ValidationError."""
        with pytest.raises(ValidationError, match="cannot be empty"):
            validate_title("   ")

    def test_title_too_long_raises_error(self) -> None:
        """Title over 200 chars raises ValidationError."""
        long_title = "x" * 201
        with pytest.raises(ValidationError, match="cannot exceed 200 characters"):
            validate_title(long_title)

    def test_title_exactly_200_chars(self) -> None:
        """Title of exactly 200 chars is valid."""
        title = "x" * 200
        assert validate_title(title) == title

    def test_title_with_special_characters(self) -> None:
        """Title with special characters is valid."""
        title = "Buy groceries! @#$%^&*()"
        assert validate_title(title) == title


class TestValidateDescription:
    """Tests for validate_description()."""

    def test_valid_description(self) -> None:
        """Valid description is returned stripped."""
        assert validate_description("Milk, eggs, bread") == "Milk, eggs, bread"

    def test_none_description(self) -> None:
        """None description returns None."""
        assert validate_description(None) is None

    def test_empty_description(self) -> None:
        """Empty description returns None."""
        assert validate_description("") is None

    def test_whitespace_only_description(self) -> None:
        """Whitespace-only description returns None."""
        assert validate_description("   ") is None

    def test_description_with_whitespace(self) -> None:
        """Description with surrounding whitespace is stripped."""
        assert validate_description("  Milk, eggs  ") == "Milk, eggs"

    def test_description_too_long_raises_error(self) -> None:
        """Description over 1000 chars raises ValidationError."""
        long_desc = "x" * 1001
        with pytest.raises(ValidationError, match="cannot exceed 1000 characters"):
            validate_description(long_desc)

    def test_description_exactly_1000_chars(self) -> None:
        """Description of exactly 1000 chars is valid."""
        desc = "x" * 1000
        assert validate_description(desc) == desc


class TestValidateId:
    """Tests for validate_id()."""

    def test_valid_id(self) -> None:
        """Valid numeric string returns integer."""
        assert validate_id("1") == 1
        assert validate_id("42") == 42
        assert validate_id("999") == 999

    def test_id_with_whitespace(self) -> None:
        """ID with surrounding whitespace is valid."""
        assert validate_id("  1  ") == 1

    def test_empty_id_raises_error(self) -> None:
        """Empty ID raises ValidationError."""
        with pytest.raises(ValidationError, match="valid number"):
            validate_id("")

    def test_whitespace_only_id_raises_error(self) -> None:
        """Whitespace-only ID raises ValidationError."""
        with pytest.raises(ValidationError, match="valid number"):
            validate_id("   ")

    def test_non_numeric_id_raises_error(self) -> None:
        """Non-numeric ID raises ValidationError."""
        with pytest.raises(ValidationError, match="valid number"):
            validate_id("abc")

    def test_float_id_raises_error(self) -> None:
        """Float ID raises ValidationError."""
        with pytest.raises(ValidationError, match="valid number"):
            validate_id("1.5")

    def test_negative_id_raises_error(self) -> None:
        """Negative ID raises ValidationError."""
        with pytest.raises(ValidationError, match="positive number"):
            validate_id("-1")

    def test_zero_id_raises_error(self) -> None:
        """Zero ID raises ValidationError."""
        with pytest.raises(ValidationError, match="positive number"):
            validate_id("0")


class TestValidatePriority:
    """Tests for validate_priority()."""

    def test_valid_high(self) -> None:
        assert validate_priority("high") == Priority.HIGH

    def test_valid_medium(self) -> None:
        assert validate_priority("medium") == Priority.MEDIUM

    def test_valid_low(self) -> None:
        assert validate_priority("low") == Priority.LOW

    def test_shorthand_h(self) -> None:
        assert validate_priority("h") == Priority.HIGH

    def test_case_insensitive(self) -> None:
        assert validate_priority("HIGH") == Priority.HIGH

    def test_empty_returns_medium_default(self) -> None:
        assert validate_priority("") == Priority.MEDIUM

    def test_whitespace_returns_medium_default(self) -> None:
        assert validate_priority("   ") == Priority.MEDIUM

    def test_none_like_empty(self) -> None:
        assert validate_priority("") == Priority.MEDIUM

    def test_invalid_raises_error(self) -> None:
        with pytest.raises(ValidationError, match="Invalid priority"):
            validate_priority("urgent")


class TestValidateTags:
    """Tests for validate_tags()."""

    def test_single_tag(self) -> None:
        assert validate_tags("work") == ["work"]

    def test_multiple_tags(self) -> None:
        assert validate_tags("work, home, urgent") == ["work", "home", "urgent"]

    def test_tags_normalized_lowercase(self) -> None:
        assert validate_tags("WORK, Home") == ["work", "home"]

    def test_tags_trimmed(self) -> None:
        assert validate_tags("  work  ,  home  ") == ["work", "home"]

    def test_empty_returns_empty_list(self) -> None:
        assert validate_tags("") == []

    def test_whitespace_returns_empty_list(self) -> None:
        assert validate_tags("   ") == []

    def test_tag_too_long_raises_error(self) -> None:
        long_tag = "x" * 31
        with pytest.raises(ValidationError, match="exceeds 30 characters"):
            validate_tags(long_tag)

    def test_tag_exactly_30_chars(self) -> None:
        tag = "x" * 30
        assert validate_tags(tag) == [tag]

    def test_too_many_tags_raises_error(self) -> None:
        tags = ", ".join([f"tag{i}" for i in range(11)])
        with pytest.raises(ValidationError, match="Maximum 10 tags"):
            validate_tags(tags)

    def test_ten_tags_ok(self) -> None:
        tags = ", ".join([f"tag{i}" for i in range(10)])
        result = validate_tags(tags)
        assert len(result) == 10

    def test_empty_tags_between_commas_filtered(self) -> None:
        assert validate_tags("work,,home") == ["work", "home"]

    def test_duplicate_tags_preserved(self) -> None:
        """Duplicates are kept as-is (dedup is handled elsewhere if needed)."""
        assert validate_tags("work, work") == ["work", "work"]


class TestValidateDueDate:
    """Tests for validate_due_date()."""

    def test_valid_date(self) -> None:
        result = validate_due_date("2026-02-15")
        assert result == date(2026, 2, 15)

    def test_empty_returns_none(self) -> None:
        assert validate_due_date("") is None

    def test_whitespace_returns_none(self) -> None:
        assert validate_due_date("   ") is None

    def test_clear_returns_none(self) -> None:
        assert validate_due_date("clear") is None

    def test_clear_case_insensitive(self) -> None:
        assert validate_due_date("CLEAR") is None

    def test_invalid_format_raises_error(self) -> None:
        with pytest.raises(ValidationError, match="Invalid date format"):
            validate_due_date("02-15-2026")

    def test_invalid_date_raises_error(self) -> None:
        with pytest.raises(ValidationError, match="Invalid date format"):
            validate_due_date("2026-13-45")

    def test_nonsense_raises_error(self) -> None:
        with pytest.raises(ValidationError, match="Invalid date format"):
            validate_due_date("not-a-date")

    def test_past_date_accepted(self) -> None:
        result = validate_due_date("2020-01-01")
        assert result == date(2020, 1, 1)


class TestValidateDueDatetime:
    """Tests for validate_due_datetime()."""

    def test_date_only(self) -> None:
        result = validate_due_datetime("2026-02-15")
        assert result == (date(2026, 2, 15), None)

    def test_date_and_time(self) -> None:
        result = validate_due_datetime("2026-02-15 14:30")
        assert result == (date(2026, 2, 15), time(14, 30))

    def test_empty_returns_none_none(self) -> None:
        assert validate_due_datetime("") == (None, None)

    def test_whitespace_returns_none_none(self) -> None:
        assert validate_due_datetime("   ") == (None, None)

    def test_clear_returns_none_none(self) -> None:
        assert validate_due_datetime("clear") == (None, None)

    def test_clear_case_insensitive(self) -> None:
        assert validate_due_datetime("CLEAR") == (None, None)

    def test_midnight_time(self) -> None:
        result = validate_due_datetime("2026-02-15 00:00")
        assert result == (date(2026, 2, 15), time(0, 0))

    def test_end_of_day_time(self) -> None:
        result = validate_due_datetime("2026-02-15 23:59")
        assert result == (date(2026, 2, 15), time(23, 59))

    def test_invalid_date_raises(self) -> None:
        with pytest.raises(ValidationError, match="Invalid date format"):
            validate_due_datetime("2026-13-01")

    def test_invalid_time_raises(self) -> None:
        with pytest.raises(ValidationError, match="Invalid time format"):
            validate_due_datetime("2026-02-15 25:00")

    def test_invalid_time_format_raises(self) -> None:
        with pytest.raises(ValidationError, match="Invalid time format"):
            validate_due_datetime("2026-02-15 abc")

    def test_invalid_date_with_time_raises(self) -> None:
        with pytest.raises(ValidationError, match="Invalid date format"):
            validate_due_datetime("not-a-date 14:30")

    def test_nonsense_raises(self) -> None:
        with pytest.raises(ValidationError, match="Invalid date format"):
            validate_due_datetime("not-a-date")

    def test_date_with_extra_whitespace(self) -> None:
        result = validate_due_datetime("  2026-02-15  14:30  ")
        assert result == (date(2026, 2, 15), time(14, 30))


class TestValidateRecurrence:
    """Tests for validate_recurrence()."""

    def test_daily(self) -> None:
        result = validate_recurrence("daily")
        assert result.type == RecurrenceType.DAILY

    def test_weekly(self) -> None:
        result = validate_recurrence("weekly")
        assert result.type == RecurrenceType.WEEKLY

    def test_monthly(self) -> None:
        result = validate_recurrence("monthly")
        assert result.type == RecurrenceType.MONTHLY

    def test_custom_every_n_days(self) -> None:
        result = validate_recurrence("every 3 days")
        assert result.type == RecurrenceType.CUSTOM
        assert result.interval == 3

    def test_empty_returns_none(self) -> None:
        assert validate_recurrence("") is None

    def test_whitespace_returns_none(self) -> None:
        assert validate_recurrence("   ") is None

    def test_clear_returns_none(self) -> None:
        assert validate_recurrence("clear") is None

    def test_invalid_raises(self) -> None:
        with pytest.raises(ValidationError, match="Invalid recurrence"):
            validate_recurrence("biweekly")

    def test_every_0_days_raises(self) -> None:
        with pytest.raises(ValidationError, match="between 1 and 365"):
            validate_recurrence("every 0 days")

    def test_every_400_days_raises(self) -> None:
        with pytest.raises(ValidationError, match="between 1 and 365"):
            validate_recurrence("every 400 days")

    def test_case_insensitive(self) -> None:
        result = validate_recurrence("DAILY")
        assert result.type == RecurrenceType.DAILY

    def test_plain_number(self) -> None:
        result = validate_recurrence("14")
        assert result.type == RecurrenceType.CUSTOM
        assert result.interval == 14
