"""
Scheduled job data models.
"""

from dataclasses import dataclass
from typing import List
from PySide6.QtCore import QTimer


@dataclass
class ScheduledJob:
    """Container for a scheduled termination job."""

    job_id: int
    timer: QTimer
    pids: List[int]
    delay_seconds: int
    scheduled_at: float

    def is_active(self) -> bool:
        """
        Check if the job timer is still active.

        Returns:
            True if timer is active, False otherwise.
        """
        return self.timer.isActive()

    def cancel(self) -> None:
        """Cancel the scheduled job."""
        if self.timer.isActive():
            self.timer.stop()




