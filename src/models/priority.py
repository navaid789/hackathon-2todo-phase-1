"""Priority enum for task priority levels."""

from enum import Enum


class Priority(Enum):
    """Task priority levels with sorting weight and display format."""

    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"

    @property
    def weight(self) -> int:
        """Numeric weight for sorting (lower = higher priority)."""
        weights = {"high": 1, "medium": 2, "low": 3}
        return weights[self.value]

    @property
    def display(self) -> str:
        """Short display format for list view."""
        displays = {"high": "[H]", "medium": "[M]", "low": "[L]"}
        return displays[self.value]

    @property
    def label(self) -> str:
        """Full text label for prompts."""
        return self.value.capitalize()

    @classmethod
    def from_string(cls, value: str) -> "Priority":
        """Parse a string to Priority enum.

        Accepts: "high"/"h"/"1", "medium"/"m"/"2", "low"/"l"/"3" (case-insensitive).

        Args:
            value: The string to parse

        Returns:
            The matching Priority enum value

        Raises:
            ValueError: If the string doesn't match any priority
        """
        value = value.strip().lower()
        mapping = {
            "high": cls.HIGH,
            "h": cls.HIGH,
            "1": cls.HIGH,
            "medium": cls.MEDIUM,
            "m": cls.MEDIUM,
            "2": cls.MEDIUM,
            "low": cls.LOW,
            "l": cls.LOW,
            "3": cls.LOW,
        }
        if value in mapping:
            return mapping[value]
        raise ValueError(f"Invalid priority: '{value}'. Use high, medium, or low.")
