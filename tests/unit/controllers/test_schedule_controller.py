"""
Tests for ScheduleController.
"""

import time
import pytest
from unittest.mock import Mock, patch, MagicMock
from PySide6.QtCore import QTimer, QObject

from auto_close_pids.controllers.schedule_controller import ScheduleController
from auto_close_pids.utils.termination_handler import TerminationHandler


class TestScheduleController:
    """Test cases for ScheduleController."""

    @pytest.fixture
    def controller(self, qapp):
        """Create a ScheduleController instance."""
        return ScheduleController()

    def test_initialization(self, controller):
        """Test controller initialization."""
        assert controller._next_job_id == 1
        assert len(controller._scheduled_jobs) == 0

    def test_schedule_termination(self, controller):
        """Test scheduling a termination."""
        pids = [1001, 2002]
        delay_seconds = 60

        job_id = controller.schedule_termination(pids, delay_seconds)

        assert job_id == 1
        assert job_id in controller._scheduled_jobs
        job = controller._scheduled_jobs[job_id]
        assert job.pids == pids
        assert job.delay_seconds == delay_seconds
        assert job.timer.isSingleShot() is True

    def test_schedule_termination_increments_job_id(self, controller):
        """Test that job IDs increment correctly."""
        job_id1 = controller.schedule_termination([1001], 60)
        job_id2 = controller.schedule_termination([2002], 120)

        assert job_id2 == job_id1 + 1

    def test_schedule_termination_empty_pids(self, controller):
        """Test that scheduling with empty PIDs raises error."""
        with pytest.raises(ValueError, match="Cannot schedule termination for empty PID list"):
            controller.schedule_termination([], 60)

    def test_cancel_job(self, controller):
        """Test cancelling a specific job."""
        job_id = controller.schedule_termination([1001], 60)

        result = controller.cancel_job(job_id)

        assert result is True
        assert job_id not in controller._scheduled_jobs

    def test_cancel_nonexistent_job(self, controller):
        """Test cancelling a non-existent job."""
        result = controller.cancel_job(999)

        assert result is False

    def test_cancel_all_jobs(self, controller):
        """Test cancelling all jobs."""
        controller.schedule_termination([1001], 60)
        controller.schedule_termination([2002], 120)
        controller.schedule_termination([3003], 180)

        count = controller.cancel_all_jobs()

        assert count == 3
        assert len(controller._scheduled_jobs) == 0

    def test_cancel_all_jobs_empty(self, controller):
        """Test cancelling all jobs when none exist."""
        count = controller.cancel_all_jobs()

        assert count == 0

    def test_get_active_job_count(self, controller):
        """Test getting active job count."""
        job_id1 = controller.schedule_termination([1001], 60)
        job_id2 = controller.schedule_termination([2002], 120)

        # Mock timers as active
        controller._scheduled_jobs[job_id1].timer.isActive = Mock(return_value=True)
        controller._scheduled_jobs[job_id2].timer.isActive = Mock(return_value=True)

        count = controller.get_active_job_count()
        assert count == 2

    def test_get_all_jobs(self, controller):
        """Test getting all jobs."""
        job_id1 = controller.schedule_termination([1001], 60)
        job_id2 = controller.schedule_termination([2002], 120)

        all_jobs = controller.get_all_jobs()

        assert len(all_jobs) == 2
        assert job_id1 in all_jobs
        assert job_id2 in all_jobs
        assert all_jobs[job_id1].pids == [1001]
        assert all_jobs[job_id2].pids == [2002]

    @patch('auto_close_pids.controllers.schedule_controller.TerminationHandler')
    def test_execute_termination(self, mock_handler_class, controller):
        """Test executing termination for a job."""
        mock_handler = Mock()
        mock_handler.terminate_pids.return_value = {
            1001: (True, "Terminated gracefully"),
            2002: (True, "Terminated gracefully"),
        }
        mock_handler_class.return_value = mock_handler
        controller._termination_handler = mock_handler

        job_id = controller.schedule_termination([1001, 2002], 0.001)  # Very short delay

        # Manually trigger execution (normally done by timer)
        controller._execute_termination(job_id)

        # Verify termination was called
        mock_handler.terminate_pids.assert_called_once_with([1001, 2002])
        assert job_id not in controller._scheduled_jobs

    def test_execute_termination_nonexistent_job(self, controller):
        """Test executing termination for non-existent job."""
        # Should not raise error
        controller._execute_termination(999)




