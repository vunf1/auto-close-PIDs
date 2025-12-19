"""
Tests for AutoClosePIDsWindow.
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import QApplication
from PySide6.QtTest import QTest

from auto_close_pids.views.main_window import AutoClosePIDsWindow
from auto_close_pids.models.process_info import ProcessInfo


class TestAutoClosePIDsWindow:
    """Test cases for AutoClosePIDsWindow."""

    @pytest.fixture
    def window(self, qapp):
        """Create a main window instance."""
        with patch('auto_close_pids.views.main_window.ProcessManager'):
            with patch('auto_close_pids.views.main_window.ScheduleController'):
                win = AutoClosePIDsWindow()
                # Don't start auto-refresh timer in tests
                if win._auto_refresh_timer:
                    win._auto_refresh_timer.stop()
                return win

    def test_initialization(self, window):
        """Test window initialization."""
        assert window is not None
        assert window._process_manager is not None
        assert window._schedule_controller is not None

    def test_window_title(self, window):
        """Test window title."""
        assert "Auto-Close PIDs" in window.windowTitle()

    def test_minimum_size(self, window):
        """Test minimum window size."""
        from auto_close_pids.constants import AppConfig
        assert window.minimumWidth() == AppConfig.WINDOW_MIN_WIDTH
        assert window.minimumHeight() == AppConfig.WINDOW_MIN_HEIGHT

    def test_refresh_processes(self, window):
        """Test refreshing processes."""
        mock_processes = [
            ProcessInfo(
                pid=1001,
                name="test.exe",
                user="testuser",
                status="running",
                memory_mb=100.0,
            )
        ]
        # Reset mock to account for initial call during window initialization
        window._process_manager.enumerate_processes.reset_mock()
        window._process_manager.enumerate_processes.return_value = mock_processes

        window._refresh_processes()

        window._process_manager.enumerate_processes.assert_called_once()
        assert window._source_model.rowCount() == 1

    def test_refresh_processes_error_handling(self, window):
        """Test error handling in refresh_processes."""
        window._process_manager.enumerate_processes.side_effect = Exception("Test error")

        # Should not raise, but handle error gracefully
        window._refresh_processes()

        # Status should be updated with error
        assert "error" in window._status_label.text().lower()

    def test_select_all(self, window):
        """Test selecting all processes."""
        mock_processes = [
            ProcessInfo(pid=1001, name="test1.exe", user="user", status="running", memory_mb=10.0),
            ProcessInfo(pid=2002, name="test2.exe", user="user", status="running", memory_mb=20.0),
        ]
        window._source_model.update_processes(mock_processes)

        window._select_all()

        assert window._source_model.get_checked_count() == 2

    def test_clear_selection(self, window):
        """Test clearing selection."""
        mock_processes = [
            ProcessInfo(pid=1001, name="test.exe", user="user", status="running", memory_mb=10.0),
        ]
        window._source_model.update_processes(mock_processes)
        window._source_model.select_all()

        window._clear_selection()

        assert window._source_model.get_checked_count() == 0

    def test_schedule_termination_no_selection(self, window):
        """Test scheduling termination with no selection."""
        window._source_model.clear_selection()

        window._schedule_termination()

        # Should not schedule anything
        window._schedule_controller.schedule_termination.assert_not_called()

    def test_schedule_termination_with_selection(self, window):
        """Test scheduling termination with selected processes."""
        mock_processes = [
            ProcessInfo(pid=1001, name="test.exe", user="user", status="running", memory_mb=10.0),
        ]
        window._source_model.update_processes(mock_processes)
        window._source_model.select_all()
        window._schedule_controller.schedule_termination.return_value = 1

        window._schedule_termination()

        window._schedule_controller.schedule_termination.assert_called_once()
        assert window._source_model.get_checked_count() == 0  # Selection cleared

    def test_cancel_all_schedules(self, window):
        """Test cancelling all schedules."""
        window._schedule_controller.cancel_all_jobs.return_value = 3

        window._cancel_all_schedules()

        window._schedule_controller.cancel_all_jobs.assert_called_once()

    def test_cancel_all_schedules_none(self, window):
        """Test cancelling all schedules when none exist."""
        window._schedule_controller.cancel_all_jobs.return_value = 0

        window._cancel_all_schedules()

        window._schedule_controller.cancel_all_jobs.assert_called_once()

    def test_filter_text_changed(self, window):
        """Test filter text change."""
        window._filter_input.setText("test")

        # Trigger the signal
        window._on_filter_changed("test")

        # Verify filter was set
        assert window._proxy_model._filter_text == "test"

    def test_filter_column_changed(self, window):
        """Test filter column change."""
        from auto_close_pids.constants import ProcessColumns

        window._filter_column_combo.setCurrentIndex(2)  # Name column
        window._on_filter_column_changed(2)

        assert window._proxy_model._filter_column == ProcessColumns.NAME

    def test_clear_filter(self, window):
        """Test clearing filter."""
        window._filter_input.setText("test")
        window._proxy_model.set_filter_text("test")

        window._clear_filter()

        assert window._filter_input.text() == ""
        assert window._proxy_model._filter_text == ""

    def test_update_process_count(self, window):
        """Test updating process count."""
        mock_processes = [
            ProcessInfo(pid=1001, name="test.exe", user="user", status="running", memory_mb=10.0),
            ProcessInfo(pid=2002, name="test2.exe", user="user", status="running", memory_mb=20.0),
        ]
        window._source_model.update_processes(mock_processes)

        window._update_process_count()

        assert "2 process" in window._process_count_label.text()

    def test_update_process_count_filtered(self, window):
        """Test updating process count with filter active."""
        mock_processes = [
            ProcessInfo(pid=1001, name="test.exe", user="user", status="running", memory_mb=10.0),
            ProcessInfo(pid=2002, name="chrome.exe", user="user", status="running", memory_mb=20.0),
        ]
        window._source_model.update_processes(mock_processes)
        window._proxy_model.set_filter_text("chrome")

        window._update_process_count()

        assert "filtered" in window._process_count_label.text().lower()

    def test_on_job_completed(self, window):
        """Test job completion handler."""
        results = {
            1001: (True, "Terminated gracefully"),
            2002: (False, "Access denied"),
        }

        with patch.object(window, '_show_termination_results') as mock_show:
            with patch.object(window, '_refresh_processes') as mock_refresh:
                window._on_job_completed(1, results)

                mock_show.assert_called_once_with(results)
                mock_refresh.assert_called_once()

    def test_update_status(self, window):
        """Test status update."""
        window._update_status("Test message", "info")

        assert window._status_label.text() == "Test message"
        assert window._status_label.property("status") == "info"

