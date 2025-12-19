"""
Tests for TerminationHandler.
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
import psutil

from auto_close_pids.utils.termination_handler import TerminationHandler


class TestTerminationHandler:
    """Test cases for TerminationHandler."""

    @patch('auto_close_pids.utils.termination_handler.psutil.Process')
    def test_terminate_pids_graceful_success(self, mock_process_class):
        """Test successful graceful termination."""
        mock_proc = Mock()
        mock_proc.status.return_value = psutil.STATUS_RUNNING
        mock_proc.is_running.return_value = True
        mock_proc.wait.return_value = None  # Successfully waited
        mock_process_class.return_value = mock_proc

        results = TerminationHandler.terminate_pids([1001])

        assert len(results) == 1
        assert results[1001][0] is True  # Success
        assert "gracefully" in results[1001][1].lower()
        mock_proc.terminate.assert_called_once()
        mock_proc.wait.assert_called_once()
        mock_proc.kill.assert_not_called()

    @patch('auto_close_pids.utils.termination_handler.psutil.Process')
    def test_terminate_pids_force_kill(self, mock_process_class):
        """Test force kill when graceful termination times out."""
        mock_proc = Mock()
        mock_proc.status.return_value = psutil.STATUS_RUNNING
        mock_proc.is_running.return_value = True
        mock_proc.wait.side_effect = [
            psutil.TimeoutExpired(3),  # First wait times out
            None,  # Second wait succeeds after kill
        ]
        mock_process_class.return_value = mock_proc

        results = TerminationHandler.terminate_pids([1001])

        assert len(results) == 1
        assert results[1001][0] is True  # Success
        assert "force" in results[1001][1].lower() or "kill" in results[1001][1].lower()
        mock_proc.terminate.assert_called_once()
        mock_proc.kill.assert_called_once()
        assert mock_proc.wait.call_count == 2

    @patch('auto_close_pids.utils.termination_handler.psutil.Process')
    def test_terminate_pids_already_exited(self, mock_process_class):
        """Test handling of already exited process."""
        mock_proc = Mock()
        mock_proc.status.return_value = psutil.STATUS_ZOMBIE
        mock_proc.is_running.return_value = False
        mock_process_class.return_value = mock_proc

        results = TerminationHandler.terminate_pids([1001])

        assert len(results) == 1
        assert results[1001][0] is True  # Success
        assert "already" in results[1001][1].lower() or "exited" in results[1001][1].lower()
        mock_proc.terminate.assert_not_called()
        mock_proc.kill.assert_not_called()

    @patch('auto_close_pids.utils.termination_handler.psutil.Process')
    def test_terminate_pids_nosuchprocess(self, mock_process_class):
        """Test handling of NoSuchProcess exception."""
        mock_process_class.side_effect = psutil.NoSuchProcess(1001)

        results = TerminationHandler.terminate_pids([1001])

        assert len(results) == 1
        assert results[1001][0] is True  # Treated as success (already gone)
        assert "not found" in results[1001][1].lower() or "exited" in results[1001][1].lower()

    @patch('auto_close_pids.utils.termination_handler.psutil.Process')
    def test_terminate_pids_accessdenied(self, mock_process_class):
        """Test handling of AccessDenied exception."""
        mock_process_class.side_effect = psutil.AccessDenied(1001)

        results = TerminationHandler.terminate_pids([1001])

        assert len(results) == 1
        assert results[1001][0] is False  # Failure
        assert "denied" in results[1001][1].lower() or "access" in results[1001][1].lower()

    @patch('auto_close_pids.utils.termination_handler.psutil.Process')
    def test_terminate_pids_timeout_expired(self, mock_process_class):
        """Test handling when both terminate and kill time out."""
        mock_proc = Mock()
        mock_proc.status.return_value = psutil.STATUS_RUNNING
        mock_proc.is_running.return_value = True
        mock_proc.wait.side_effect = psutil.TimeoutExpired(3)
        mock_process_class.return_value = mock_proc

        results = TerminationHandler.terminate_pids([1001])

        assert len(results) == 1
        assert results[1001][0] is False  # Failure
        assert "timeout" in results[1001][1].lower() or "fail" in results[1001][1].lower()

    @patch('auto_close_pids.utils.termination_handler.psutil.Process')
    def test_terminate_pids_multiple_processes(self, mock_process_class):
        """Test terminating multiple processes."""
        def create_mock_proc(pid):
            mock_proc = Mock()
            mock_proc.status.return_value = psutil.STATUS_RUNNING
            mock_proc.is_running.return_value = True
            mock_proc.wait.return_value = None
            return mock_proc

        mock_process_class.side_effect = lambda pid: create_mock_proc(pid)

        results = TerminationHandler.terminate_pids([1001, 2002, 3003])

        assert len(results) == 3
        assert all(success for success, _ in results.values())

    @patch('auto_close_pids.utils.termination_handler.psutil.Process')
    def test_terminate_pids_generic_exception(self, mock_process_class):
        """Test handling of generic exceptions."""
        mock_process_class.side_effect = Exception("Unexpected error")

        results = TerminationHandler.terminate_pids([1001])

        assert len(results) == 1
        assert results[1001][0] is False  # Failure
        assert "error" in results[1001][1].lower()




