"""
Tests for ScheduledJob model.
"""

import time
import pytest
from unittest.mock import Mock
from PySide6.QtCore import QTimer

from auto_close_pids.models.scheduled_job import ScheduledJob


class TestScheduledJob:
    """Test cases for ScheduledJob."""

    def test_scheduled_job_creation(self, mock_timer):
        """Test creating a ScheduledJob instance."""
        job = ScheduledJob(
            job_id=1,
            timer=mock_timer,
            pids=[1001, 2002],
            delay_seconds=60,
            scheduled_at=time.time(),
        )

        assert job.job_id == 1
        assert job.timer == mock_timer
        assert job.pids == [1001, 2002]
        assert job.delay_seconds == 60
        assert isinstance(job.scheduled_at, float)

    def test_is_active(self, mock_timer):
        """Test is_active method."""
        mock_timer.isActive.return_value = True
        job = ScheduledJob(
            job_id=1,
            timer=mock_timer,
            pids=[1001],
            delay_seconds=60,
            scheduled_at=time.time(),
        )

        assert job.is_active() is True

        mock_timer.isActive.return_value = False
        assert job.is_active() is False

    def test_cancel(self, mock_timer):
        """Test cancel method."""
        mock_timer.isActive.return_value = True
        job = ScheduledJob(
            job_id=1,
            timer=mock_timer,
            pids=[1001],
            delay_seconds=60,
            scheduled_at=time.time(),
        )

        job.cancel()
        mock_timer.stop.assert_called_once()

    def test_cancel_when_inactive(self, mock_timer):
        """Test cancel when timer is already inactive."""
        mock_timer.isActive.return_value = False
        job = ScheduledJob(
            job_id=1,
            timer=mock_timer,
            pids=[1001],
            delay_seconds=60,
            scheduled_at=time.time(),
        )

        job.cancel()
        # Should not call stop if already inactive
        mock_timer.stop.assert_not_called()




