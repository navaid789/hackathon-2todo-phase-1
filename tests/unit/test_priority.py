"""Unit tests for Priority enum."""

import pytest
from src.models.priority import Priority


class TestPriorityValues:
    """Test Priority enum values."""

    def test_high_value(self):
        assert Priority.HIGH.value == "high"

    def test_medium_value(self):
        assert Priority.MEDIUM.value == "medium"

    def test_low_value(self):
        assert Priority.LOW.value == "low"

    def test_all_values_exist(self):
        assert len(Priority) == 3


class TestPriorityWeights:
    """Test Priority sorting weights."""

    def test_high_weight(self):
        assert Priority.HIGH.weight == 1

    def test_medium_weight(self):
        assert Priority.MEDIUM.weight == 2

    def test_low_weight(self):
        assert Priority.LOW.weight == 3

    def test_high_sorts_before_medium(self):
        assert Priority.HIGH.weight < Priority.MEDIUM.weight

    def test_medium_sorts_before_low(self):
        assert Priority.MEDIUM.weight < Priority.LOW.weight


class TestPriorityDisplay:
    """Test Priority display formats."""

    def test_high_display(self):
        assert Priority.HIGH.display == "[H]"

    def test_medium_display(self):
        assert Priority.MEDIUM.display == "[M]"

    def test_low_display(self):
        assert Priority.LOW.display == "[L]"


class TestPriorityLabel:
    """Test Priority text labels."""

    def test_high_label(self):
        assert Priority.HIGH.label == "High"

    def test_medium_label(self):
        assert Priority.MEDIUM.label == "Medium"

    def test_low_label(self):
        assert Priority.LOW.label == "Low"


class TestPriorityFromString:
    """Test Priority.from_string() parsing."""

    def test_parse_high(self):
        assert Priority.from_string("high") == Priority.HIGH

    def test_parse_h(self):
        assert Priority.from_string("h") == Priority.HIGH

    def test_parse_1(self):
        assert Priority.from_string("1") == Priority.HIGH

    def test_parse_medium(self):
        assert Priority.from_string("medium") == Priority.MEDIUM

    def test_parse_m(self):
        assert Priority.from_string("m") == Priority.MEDIUM

    def test_parse_2(self):
        assert Priority.from_string("2") == Priority.MEDIUM

    def test_parse_low(self):
        assert Priority.from_string("low") == Priority.LOW

    def test_parse_l(self):
        assert Priority.from_string("l") == Priority.LOW

    def test_parse_3(self):
        assert Priority.from_string("3") == Priority.LOW

    def test_case_insensitive(self):
        assert Priority.from_string("HIGH") == Priority.HIGH
        assert Priority.from_string("Medium") == Priority.MEDIUM
        assert Priority.from_string("LOW") == Priority.LOW

    def test_whitespace_stripped(self):
        assert Priority.from_string("  high  ") == Priority.HIGH

    def test_invalid_raises_value_error(self):
        with pytest.raises(ValueError, match="Invalid priority"):
            Priority.from_string("urgent")

    def test_empty_raises_value_error(self):
        with pytest.raises(ValueError, match="Invalid priority"):
            Priority.from_string("")
