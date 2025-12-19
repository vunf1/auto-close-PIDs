"""
Application constants and configuration.
"""

from enum import Enum
from typing import List


class TimeUnit(Enum):
    """Time unit enumeration for schedule delays."""

    SECONDS = 1
    MINUTES = 60
    HOURS = 3600

    @property
    def display_name(self) -> str:
        """Get display name for the time unit."""
        return {
            TimeUnit.SECONDS: "seconds",
            TimeUnit.MINUTES: "minutes",
            TimeUnit.HOURS: "hours",
        }[self]

    @property
    def multiplier(self) -> int:
        """Get multiplier to convert to seconds."""
        return self.value

    @classmethod
    def get_all_names(cls) -> List[str]:
        """Get all time unit display names."""
        return [unit.display_name for unit in cls]


class ProcessColumns:
    """Column definitions for the process table."""

    CHECKBOX = 0
    PID = 1
    NAME = 2
    USER = 3
    STATUS = 4
    MEMORY = 5

    COLUMN_NAMES = ["", "PID", "Name", "User", "Status", "Memory (MB)"]
    COLUMN_COUNT = len(COLUMN_NAMES)


class AppConfig:
    """Application configuration constants."""

    # UI Settings
    WINDOW_MIN_WIDTH = 1000
    WINDOW_MIN_HEIGHT = 700
    AUTO_REFRESH_INTERVAL_MS = 5000  # 5 seconds

    # Process Termination
    TERMINATION_TIMEOUT_SECONDS = 3
    TERMINATION_WAIT_TIMEOUT_SECONDS = 3

    # Process Enumeration
    PROCESS_ATTRS = ["pid", "name", "username", "status", "memory_info", "exe"]

    # UI Defaults
    DEFAULT_SCHEDULE_AMOUNT = 60
    MIN_SCHEDULE_AMOUNT = 1
    MAX_SCHEDULE_AMOUNT = 999999

