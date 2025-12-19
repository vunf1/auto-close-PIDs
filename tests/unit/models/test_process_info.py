"""
Tests for ProcessInfo model.
"""

from pathlib import Path
import pytest

from auto_close_pids.models.process_info import ProcessInfo


class TestProcessInfo:
    """Test cases for ProcessInfo."""

    def test_process_info_creation(self):
        """Test creating a ProcessInfo instance."""
        proc = ProcessInfo(
            pid=1234,
            name="test.exe",
            user="testuser",
            status="running",
            memory_mb=100.5,
            exe_path="C:\\test\\test.exe",
        )

        assert proc.pid == 1234
        assert proc.name == "test.exe"
        assert proc.user == "testuser"
        assert proc.status == "running"
        assert proc.memory_mb == 100.5
        assert proc.exe_path == "C:\\test\\test.exe"

    def test_display_name_with_exe_path(self):
        """Test display_name property when exe_path is available."""
        proc = ProcessInfo(
            pid=1234,
            name="test.exe",
            user="testuser",
            status="running",
            memory_mb=100.5,
            exe_path="C:\\test\\test.exe",
        )

        assert proc.display_name == "test"

    def test_display_name_without_exe_path(self):
        """Test display_name property when exe_path is None."""
        proc = ProcessInfo(
            pid=1234,
            name="test.exe",
            user="testuser",
            status="running",
            memory_mb=100.5,
            exe_path=None,
        )

        assert proc.display_name == "test.exe"

    def test_display_name_with_invalid_exe_path(self):
        """Test display_name property with invalid exe_path."""
        proc = ProcessInfo(
            pid=1234,
            name="test.exe",
            user="testuser",
            status="running",
            memory_mb=100.5,
            exe_path="",  # Empty string
        )

        assert proc.display_name == "test.exe"

    def test_hash(self):
        """Test ProcessInfo hashability."""
        proc1 = ProcessInfo(
            pid=1234,
            name="test.exe",
            user="testuser",
            status="running",
            memory_mb=100.5,
        )
        proc2 = ProcessInfo(
            pid=1234,
            name="other.exe",
            user="otheruser",
            status="sleeping",
            memory_mb=200.0,
        )

        assert hash(proc1) == hash(proc2)  # Same PID = same hash

    def test_equality(self):
        """Test ProcessInfo equality comparison."""
        proc1 = ProcessInfo(
            pid=1234,
            name="test.exe",
            user="testuser",
            status="running",
            memory_mb=100.5,
        )
        proc2 = ProcessInfo(
            pid=1234,
            name="other.exe",
            user="otheruser",
            status="sleeping",
            memory_mb=200.0,
        )
        proc3 = ProcessInfo(
            pid=5678,
            name="test.exe",
            user="testuser",
            status="running",
            memory_mb=100.5,
        )

        assert proc1 == proc2  # Same PID
        assert proc1 != proc3  # Different PID
        assert proc1 != "not a ProcessInfo"  # Different type




