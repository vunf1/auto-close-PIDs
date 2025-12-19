"""
Schedule controller for managing termination jobs.
"""

import time
from typing import Dict, List, Optional
from PySide6.QtCore import QObject, QTimer, Signal

from ..models.scheduled_job import ScheduledJob
from ..utils.termination_handler import TerminationHandler


class ScheduleController(QObject):
    """Controller for managing scheduled termination jobs."""

    # Signals
    job_completed = Signal(int, dict)  # job_id, results
    job_cancelled = Signal(int)  # job_id

    def __init__(self, parent: Optional[QObject] = None):
        """
        Initialize the schedule controller.

        Args:
            parent: Parent QObject.
        """
        super().__init__(parent)
        self._next_job_id = 1
        self._scheduled_jobs: Dict[int, ScheduledJob] = {}
        self._termination_handler = TerminationHandler()

    def schedule_termination(
        self, pids: List[int], delay_seconds: int
    ) -> int:
        """
        Schedule termination for a list of processes.

        Args:
            pids: List of process IDs to terminate.
            delay_seconds: Delay in seconds before termination.

        Returns:
            Job ID for the scheduled termination.
        """
        if not pids:
            raise ValueError("Cannot schedule termination for empty PID list")

        job_id = self._next_job_id
        self._next_job_id += 1

        # Create timer for this job
        timer = QTimer(self)
        timer.setSingleShot(True)
        timer.timeout.connect(lambda: self._execute_termination(job_id))

        job = ScheduledJob(
            job_id=job_id,
            timer=timer,
            pids=pids.copy(),
            delay_seconds=delay_seconds,
            scheduled_at=time.time(),
        )

        self._scheduled_jobs[job_id] = job
        timer.start(delay_seconds * 1000)  # Convert to milliseconds

        return job_id

    def cancel_job(self, job_id: int) -> bool:
        """
        Cancel a specific scheduled job.

        Args:
            job_id: Job ID to cancel.

        Returns:
            True if job was found and cancelled, False otherwise.
        """
        if job_id not in self._scheduled_jobs:
            return False

        job = self._scheduled_jobs[job_id]
        job.cancel()
        del self._scheduled_jobs[job_id]
        self.job_cancelled.emit(job_id)
        return True

    def cancel_all_jobs(self) -> int:
        """
        Cancel all scheduled jobs.

        Returns:
            Number of jobs cancelled.
        """
        count = len(self._scheduled_jobs)
        for job in list(self._scheduled_jobs.values()):
            job.cancel()
        self._scheduled_jobs.clear()
        return count

    def get_active_job_count(self) -> int:
        """
        Get the number of active scheduled jobs.

        Returns:
            Number of active jobs.
        """
        return len([j for j in self._scheduled_jobs.values() if j.is_active()])

    def get_all_jobs(self) -> Dict[int, ScheduledJob]:
        """
        Get all scheduled jobs.

        Returns:
            Dictionary of job_id -> ScheduledJob.
        """
        return self._scheduled_jobs.copy()

    def _execute_termination(self, job_id: int) -> None:
        """
        Execute termination for a scheduled job.

        Args:
            job_id: Job ID to execute.
        """
        if job_id not in self._scheduled_jobs:
            return

        job = self._scheduled_jobs[job_id]
        results = self._termination_handler.terminate_pids(job.pids)

        # Remove job before emitting signal
        del self._scheduled_jobs[job_id]

        # Emit completion signal
        self.job_completed.emit(job_id, results)




