"""
Process information data models.
"""

from dataclasses import dataclass
from pathlib import Path
from typing import Optional


@dataclass
class ProcessInfo:
    """Container for process information."""

    pid: int
    name: str
    user: str
    status: str
    memory_mb: float
    exe_path: Optional[str] = None

    @property
    def display_name(self) -> str:
        """
        Get display name (executable basename if available, else name).

        Returns:
            Display name for the process.
        """
        if self.exe_path:
            try:
                return Path(self.exe_path).stem
            except (ValueError, AttributeError):
                pass
        return self.name

    def __hash__(self) -> int:
        """Make ProcessInfo hashable for use in sets."""
        return hash(self.pid)

    def __eq__(self, other: object) -> bool:
        """Compare ProcessInfo instances by PID."""
        if not isinstance(other, ProcessInfo):
            return False
        return self.pid == other.pid




