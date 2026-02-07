"""Unit tests for recurrence models."""

from datetime import date, datetime, time

import pytest

from src.models.recurrence import (
    CompletionRecord,
    RecurrencePattern,
    RecurrenceType,
    ToggleResult,
)


# ============================================================
# RecurrenceType enum tests
# ============================================================


class TestRecurrenceType:
    """Tests for RecurrenceType enum values."""

    def test_daily_value(self):
        assert RecurrenceType.DAILY.value == "daily"

    def test_weekly_value(self):
        assert RecurrenceType.WEEKLY.value == "weekly"

    def test_monthly_value(self):
        assert RecurrenceType.MONTHLY.value == "monthly"

    def test_custom_value(self):
        assert RecurrenceType.CUSTOM.value == "custom"

    def test_enum_has_four_members(self):
        assert len(RecurrenceType) == 4


# ============================================================
# RecurrencePattern creation tests
# ============================================================


class TestRecurrencePatternCreation:
    """Tests for RecurrencePattern dataclass creation and validation."""

    def test_daily_auto_sets_interval(self):
        p = RecurrencePattern(type=RecurrenceType.DAILY)
        assert p.interval == 1

    def test_weekly_auto_sets_interval(self):
        p = RecurrencePattern(type=RecurrenceType.WEEKLY)
        assert p.interval == 7

    def test_monthly_auto_sets_interval_to_zero(self):
        p = RecurrencePattern(type=RecurrenceType.MONTHLY)
        assert p.interval == 0

    def test_custom_preserves_interval(self):
        p = RecurrencePattern(type=RecurrenceType.CUSTOM, interval=14)
        assert p.interval == 14

    def test_custom_interval_min(self):
        p = RecurrencePattern(type=RecurrenceType.CUSTOM, interval=1)
        assert p.interval == 1

    def test_custom_interval_max(self):
        p = RecurrencePattern(type=RecurrenceType.CUSTOM, interval=365)
        assert p.interval == 365

    def test_custom_interval_zero_raises(self):
        with pytest.raises(ValueError, match="between 1 and 365"):
            RecurrencePattern(type=RecurrenceType.CUSTOM, interval=0)

    def test_custom_interval_negative_raises(self):
        with pytest.raises(ValueError, match="between 1 and 365"):
            RecurrencePattern(type=RecurrenceType.CUSTOM, interval=-1)

    def test_custom_interval_366_raises(self):
        with pytest.raises(ValueError, match="between 1 and 365"):
            RecurrencePattern(type=RecurrenceType.CUSTOM, interval=366)

    def test_daily_ignores_user_interval(self):
        p = RecurrencePattern(type=RecurrenceType.DAILY, interval=99)
        assert p.interval == 1


# ============================================================
# RecurrencePattern.display tests
# ============================================================


class TestRecurrencePatternDisplay:
    """Tests for RecurrencePattern.display property."""

    def test_daily_display(self):
        assert RecurrencePattern(type=RecurrenceType.DAILY).display == "Daily"

    def test_weekly_display(self):
        assert RecurrencePattern(type=RecurrenceType.WEEKLY).display == "Weekly"

    def test_monthly_display(self):
        assert RecurrencePattern(type=RecurrenceType.MONTHLY).display == "Monthly"

    def test_custom_display(self):
        p = RecurrencePattern(type=RecurrenceType.CUSTOM, interval=3)
        assert p.display == "Every 3 days"

    def test_custom_display_one_day(self):
        p = RecurrencePattern(type=RecurrenceType.CUSTOM, interval=1)
        assert p.display == "Every 1 days"


# ============================================================
# RecurrencePattern.from_string tests
# ============================================================


class TestRecurrencePatternFromString:
    """Tests for RecurrencePattern.from_string() classmethod."""

    def test_parse_daily(self):
        p = RecurrencePattern.from_string("daily")
        assert p.type == RecurrenceType.DAILY

    def test_parse_weekly(self):
        p = RecurrencePattern.from_string("weekly")
        assert p.type == RecurrenceType.WEEKLY

    def test_parse_monthly(self):
        p = RecurrencePattern.from_string("monthly")
        assert p.type == RecurrenceType.MONTHLY

    def test_parse_every_n_days(self):
        p = RecurrencePattern.from_string("every 3 days")
        assert p.type == RecurrenceType.CUSTOM
        assert p.interval == 3

    def test_parse_every_1_day(self):
        p = RecurrencePattern.from_string("every 1 day")
        assert p.type == RecurrenceType.CUSTOM
        assert p.interval == 1

    def test_parse_every_14_days(self):
        p = RecurrencePattern.from_string("every 14 days")
        assert p.type == RecurrenceType.CUSTOM
        assert p.interval == 14

    def test_parse_plain_number(self):
        p = RecurrencePattern.from_string("14")
        assert p.type == RecurrenceType.CUSTOM
        assert p.interval == 14

    def test_parse_empty_returns_none(self):
        assert RecurrencePattern.from_string("") is None

    def test_parse_whitespace_returns_none(self):
        assert RecurrencePattern.from_string("   ") is None

    def test_parse_clear_returns_none(self):
        assert RecurrencePattern.from_string("clear") is None

    def test_parse_case_insensitive(self):
        p = RecurrencePattern.from_string("DAILY")
        assert p.type == RecurrenceType.DAILY

    def test_parse_with_whitespace(self):
        p = RecurrencePattern.from_string("  weekly  ")
        assert p.type == RecurrenceType.WEEKLY

    def test_parse_invalid_raises(self):
        with pytest.raises(ValueError, match="Invalid recurrence"):
            RecurrencePattern.from_string("biweekly")

    def test_parse_every_0_days_raises(self):
        with pytest.raises(ValueError, match="between 1 and 365"):
            RecurrencePattern.from_string("every 0 days")

    def test_parse_every_400_days_raises(self):
        with pytest.raises(ValueError, match="between 1 and 365"):
            RecurrencePattern.from_string("every 400 days")


# ============================================================
# RecurrencePattern.next_due_date tests
# ============================================================


class TestRecurrencePatternNextDueDate:
    """Tests for RecurrencePattern.next_due_date() method."""

    def test_daily_adds_one_day(self):
        p = RecurrencePattern(type=RecurrenceType.DAILY)
        assert p.next_due_date(date(2026, 2, 10)) == date(2026, 2, 11)

    def test_weekly_adds_seven_days(self):
        p = RecurrencePattern(type=RecurrenceType.WEEKLY)
        assert p.next_due_date(date(2026, 2, 10)) == date(2026, 2, 17)

    def test_custom_adds_n_days(self):
        p = RecurrencePattern(type=RecurrenceType.CUSTOM, interval=3)
        assert p.next_due_date(date(2026, 2, 10)) == date(2026, 2, 13)

    def test_monthly_same_day(self):
        p = RecurrencePattern(type=RecurrenceType.MONTHLY)
        assert p.next_due_date(date(2026, 1, 15)) == date(2026, 2, 15)

    def test_monthly_jan31_to_feb28(self):
        """Month-end overflow: Jan 31 → Feb 28 (non-leap year)."""
        p = RecurrencePattern(type=RecurrenceType.MONTHLY)
        assert p.next_due_date(date(2025, 1, 31)) == date(2025, 2, 28)

    def test_monthly_jan31_to_feb29_leap_year(self):
        """Month-end overflow: Jan 31 → Feb 29 (leap year)."""
        p = RecurrencePattern(type=RecurrenceType.MONTHLY)
        assert p.next_due_date(date(2024, 1, 31)) == date(2024, 2, 29)

    def test_monthly_dec_to_jan_year_rollover(self):
        """Monthly wraps from December to January of next year."""
        p = RecurrencePattern(type=RecurrenceType.MONTHLY)
        assert p.next_due_date(date(2026, 12, 15)) == date(2027, 1, 15)

    def test_monthly_mar31_to_apr30(self):
        """March 31 → April 30 (30-day month)."""
        p = RecurrencePattern(type=RecurrenceType.MONTHLY)
        assert p.next_due_date(date(2026, 3, 31)) == date(2026, 4, 30)

    def test_daily_crosses_month_boundary(self):
        p = RecurrencePattern(type=RecurrenceType.DAILY)
        assert p.next_due_date(date(2026, 1, 31)) == date(2026, 2, 1)

    def test_weekly_crosses_year_boundary(self):
        p = RecurrencePattern(type=RecurrenceType.WEEKLY)
        assert p.next_due_date(date(2026, 12, 29)) == date(2027, 1, 5)


# ============================================================
# CompletionRecord tests
# ============================================================


class TestCompletionRecord:
    """Tests for CompletionRecord dataclass."""

    def test_creation_with_all_fields(self):
        record = CompletionRecord(
            recurrence_group_id=1,
            completed_at=datetime(2026, 2, 7, 10, 30),
            original_due_date=date(2026, 2, 7),
            original_due_time=time(14, 0),
            task_title="Weekly meeting",
        )
        assert record.recurrence_group_id == 1
        assert record.completed_at == datetime(2026, 2, 7, 10, 30)
        assert record.original_due_date == date(2026, 2, 7)
        assert record.original_due_time == time(14, 0)
        assert record.task_title == "Weekly meeting"

    def test_creation_without_optional_time(self):
        record = CompletionRecord(
            recurrence_group_id=2,
            completed_at=datetime(2026, 2, 7, 10, 30),
            original_due_date=date(2026, 2, 7),
            task_title="Take vitamins",
        )
        assert record.original_due_time is None

    def test_default_task_title_is_empty(self):
        record = CompletionRecord(
            recurrence_group_id=1,
            completed_at=datetime(2026, 2, 7),
            original_due_date=date(2026, 2, 7),
        )
        assert record.task_title == ""


# ============================================================
# ToggleResult tests
# ============================================================


class TestToggleResult:
    """Tests for ToggleResult dataclass."""

    def test_creation_with_next_task(self):
        result = ToggleResult(completed_task="task1", next_task="task2")
        assert result.completed_task == "task1"
        assert result.next_task == "task2"

    def test_creation_without_next_task(self):
        result = ToggleResult(completed_task="task1")
        assert result.completed_task == "task1"
        assert result.next_task is None

    def test_next_task_default_none(self):
        result = ToggleResult(completed_task="task1")
        assert result.next_task is None
