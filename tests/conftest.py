"""
Pytest configuration and shared fixtures.
"""

import sys
from pathlib import Path
from unittest.mock import Mock, MagicMock
from typing import Generator

import pytest
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import QTimer

# Add src to path
src_path = Path(__file__).parent.parent / "src"
sys.path.insert(0, str(src_path))

from auto_close_pids.models.process_info import ProcessInfo
from auto_close_pids.models.process_model import ProcessTableModel
from auto_close_pids.models.scheduled_job import ScheduledJob


@pytest.fixture(scope="session")
def qapp() -> Generator[QApplication, None, None]:
    """
    Create QApplication instance for testing.

    Yields:
        QApplication instance.
    """
    app = QApplication.instance()
    if app is None:
        app = QApplication(sys.argv)
    yield app


@pytest.fixture
def sample_processes() -> list[ProcessInfo]:
    """
    Create sample process information for testing.

    Returns:
        List of ProcessInfo objects.
    """
    return [
        ProcessInfo(
            pid=1001,
            name="python.exe",
            user="testuser",
            status="running",
            memory_mb=50.5,
            exe_path="C:\\Python\\python.exe",
        ),
        ProcessInfo(
            pid=2002,
            name="chrome.exe",
            user="testuser",
            status="running",
            memory_mb=250.0,
            exe_path="C:\\Program Files\\Chrome\\chrome.exe",
        ),
        ProcessInfo(
            pid=3003,
            name="notepad.exe",
            user="testuser",
            status="sleeping",
            memory_mb=10.2,
            exe_path="C:\\Windows\\notepad.exe",
        ),
        ProcessInfo(
            pid=4004,
            name="unknown",
            user="system",
            status="zombie",
            memory_mb=0.0,
            exe_path=None,
        ),
    ]


@pytest.fixture
def process_model(qapp) -> ProcessTableModel:
    """
    Create a ProcessTableModel instance for testing.

    Args:
        qapp: QApplication fixture.

    Returns:
        ProcessTableModel instance.
    """
    return ProcessTableModel()


@pytest.fixture
def mock_psutil_process():
    """
    Create a mock psutil process.

    Returns:
        Mock psutil.Process object.
    """
    mock_proc = Mock()
    mock_proc.pid = 1234
    mock_proc.info = {
        "pid": 1234,
        "name": "test.exe",
        "username": "testuser",
        "status": "running",
        "memory_info": Mock(rss=1024 * 1024 * 100),  # 100 MB
        "exe": "C:\\test\\test.exe",
    }
    mock_proc.status.return_value = "running"
    mock_proc.is_running.return_value = True
    return mock_proc


@pytest.fixture
def mock_timer():
    """
    Create a mock QTimer.

    Returns:
        Mock QTimer object.
    """
    timer = Mock(spec=QTimer)
    timer.isActive.return_value = True
    return timer


@pytest.fixture
def scheduled_job(mock_timer) -> ScheduledJob:
    """
    Create a ScheduledJob instance for testing.

    Args:
        mock_timer: Mock QTimer fixture.

    Returns:
        ScheduledJob instance.
    """
    import time
    return ScheduledJob(
        job_id=1,
        timer=mock_timer,
        pids=[1001, 2002],
        delay_seconds=60,
        scheduled_at=time.time(),
    )




