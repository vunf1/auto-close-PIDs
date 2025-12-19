"""
Tests for ProcessManager.
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
import psutil

from auto_close_pids.utils.process_manager import ProcessManager
from auto_close_pids.models.process_info import ProcessInfo


class TestProcessManager:
    """Test cases for ProcessManager."""

    @patch('auto_close_pids.utils.process_manager.psutil.process_iter')
    def test_enumerate_processes_success(self, mock_process_iter):
        """Test successful process enumeration."""
        # Create mock processes
        mock_proc1 = Mock()
        mock_proc1.info = {
            "pid": 1001,
            "name": "test.exe",
            "username": "testuser",
            "status": "running",
            "memory_info": Mock(rss=1024 * 1024 * 100),  # 100 MB
            "exe": "C:\\test\\test.exe",
        }

        mock_proc2 = Mock()
        mock_proc2.info = {
            "pid": 2002,
            "name": "chrome.exe",
            "username": "testuser",
            "status": "running",
            "memory_info": Mock(rss=1024 * 1024 * 250),  # 250 MB
            "exe": "C:\\Program Files\\Chrome\\chrome.exe",
        }

        mock_process_iter.return_value = [mock_proc1, mock_proc2]

        processes = ProcessManager.enumerate_processes()

        assert len(processes) == 2
        assert isinstance(processes[0], ProcessInfo)
        # Processes are sorted by name (case-insensitive), so chrome.exe comes before test.exe
        # Find processes by PID instead of assuming order
        proc_by_pid = {p.pid: p for p in processes}
        assert 1001 in proc_by_pid
        assert 2002 in proc_by_pid
        assert proc_by_pid[1001].name == "test.exe"
        assert proc_by_pid[1001].memory_mb == 100.0
        assert proc_by_pid[2002].name == "chrome.exe"
        assert proc_by_pid[2002].memory_mb == 250.0
        # Verify sorting: chrome should come before test alphabetically
        assert processes[0].name == "chrome.exe"
        assert processes[1].name == "test.exe"

    @patch('auto_close_pids.utils.process_manager.psutil.process_iter')
    def test_enumerate_processes_handles_nosuchprocess(self, mock_process_iter):
        """Test that NoSuchProcess exceptions are handled."""
        mock_proc = Mock()
        mock_proc.info = Mock(side_effect=psutil.NoSuchProcess(1001))

        mock_process_iter.return_value = [mock_proc]

        processes = ProcessManager.enumerate_processes()

        assert len(processes) == 0

    @patch('auto_close_pids.utils.process_manager.psutil.process_iter')
    def test_enumerate_processes_handles_accessdenied(self, mock_process_iter):
        """Test that AccessDenied exceptions are handled."""
        mock_proc = Mock()
        mock_proc.info = Mock(side_effect=psutil.AccessDenied(1001))

        mock_process_iter.return_value = [mock_proc]

        processes = ProcessManager.enumerate_processes()

        assert len(processes) == 0

    @patch('auto_close_pids.utils.process_manager.psutil.process_iter')
    def test_enumerate_processes_handles_zombieprocess(self, mock_process_iter):
        """Test that ZombieProcess exceptions are handled."""
        mock_proc = Mock()
        mock_proc.info = Mock(side_effect=psutil.ZombieProcess(1001))

        mock_process_iter.return_value = [mock_proc]

        processes = ProcessManager.enumerate_processes()

        assert len(processes) == 0

    @patch('auto_close_pids.utils.process_manager.psutil.process_iter')
    def test_enumerate_processes_handles_missing_fields(self, mock_process_iter):
        """Test handling of processes with missing fields."""
        mock_proc = Mock()
        mock_proc.info = {
            "pid": 1001,
            "name": None,
            "username": None,
            "status": None,
            "memory_info": None,
            "exe": None,
        }

        mock_process_iter.return_value = [mock_proc]

        processes = ProcessManager.enumerate_processes()

        assert len(processes) == 1
        assert processes[0].name == "Unknown"
        assert processes[0].user == "N/A"
        assert processes[0].status == "unknown"
        assert processes[0].memory_mb == 0.0

    @patch('auto_close_pids.utils.process_manager.psutil.process_iter')
    def test_enumerate_processes_sorts_by_name_then_pid(self, mock_process_iter):
        """Test that processes are sorted by name then PID."""
        mock_proc1 = Mock()
        mock_proc1.info = {
            "pid": 2002,
            "name": "chrome.exe",
            "username": "user",
            "status": "running",
            "memory_info": Mock(rss=1024 * 1024 * 100),
            "exe": "C:\\chrome.exe",
        }

        mock_proc2 = Mock()
        mock_proc2.info = {
            "pid": 1001,
            "name": "chrome.exe",
            "username": "user",
            "status": "running",
            "memory_info": Mock(rss=1024 * 1024 * 100),
            "exe": "C:\\chrome.exe",
        }

        mock_proc3 = Mock()
        mock_proc3.info = {
            "pid": 3003,
            "name": "notepad.exe",
            "username": "user",
            "status": "running",
            "memory_info": Mock(rss=1024 * 1024 * 100),
            "exe": "C:\\notepad.exe",
        }

        mock_process_iter.return_value = [mock_proc1, mock_proc2, mock_proc3]

        processes = ProcessManager.enumerate_processes()

        # Should be sorted: chrome (1001), chrome (2002), notepad (3003)
        assert processes[0].name == "chrome.exe"
        assert processes[0].pid == 1001
        assert processes[1].name == "chrome.exe"
        assert processes[1].pid == 2002
        assert processes[2].name == "notepad.exe"

