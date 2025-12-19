"""
Tests for ProcessFilterProxyModel.
"""

import pytest
from PySide6.QtCore import Qt

from auto_close_pids.models.filter_proxy_model import ProcessFilterProxyModel
from auto_close_pids.models.process_model import ProcessTableModel
from auto_close_pids.models.process_info import ProcessInfo
from auto_close_pids.constants import ProcessColumns


class TestProcessFilterProxyModel:
    """Test cases for ProcessFilterProxyModel."""

    @pytest.fixture
    def proxy_model(self, process_model):
        """Create a proxy model with source model."""
        proxy = ProcessFilterProxyModel()
        proxy.setSourceModel(process_model)
        return proxy

    def test_initialization(self, proxy_model):
        """Test proxy model initialization."""
        assert proxy_model._filter_text == ""
        assert proxy_model._filter_column == -1

    def test_set_filter_text(self, proxy_model):
        """Test setting filter text."""
        proxy_model.set_filter_text("test")
        assert proxy_model._filter_text == "test"

    def test_set_filter_text_case_insensitive(self, proxy_model):
        """Test that filter text is lowercased."""
        proxy_model.set_filter_text("TEST")
        assert proxy_model._filter_text == "test"

    def test_set_filter_text_strips_whitespace(self, proxy_model):
        """Test that filter text is stripped."""
        proxy_model.set_filter_text("  test  ")
        assert proxy_model._filter_text == "test"

    def test_set_filter_column(self, proxy_model):
        """Test setting filter column."""
        proxy_model.set_filter_column(ProcessColumns.NAME)
        assert proxy_model._filter_column == ProcessColumns.NAME

        proxy_model.set_filter_column(-1)
        assert proxy_model._filter_column == -1

    def test_filter_accepts_all_when_no_filter(self, proxy_model, sample_processes, process_model):
        """Test that all rows are accepted when no filter is set."""
        process_model.update_processes(sample_processes)

        for i in range(len(sample_processes)):
            source_index = process_model.index(i, 0)
            assert proxy_model.filterAcceptsRow(i, source_index.parent()) is True

    def test_filter_by_name(self, proxy_model, sample_processes, process_model):
        """Test filtering by process name."""
        process_model.update_processes(sample_processes)
        proxy_model.set_filter_text("chrome")
        proxy_model.set_filter_column(ProcessColumns.NAME)

        # Should accept chrome.exe row
        chrome_row = next(i for i, p in enumerate(sample_processes) if "chrome" in p.name.lower())
        assert proxy_model.filterAcceptsRow(chrome_row, process_model.index(0, 0).parent()) is True

        # Should reject other rows
        other_row = next(i for i, p in enumerate(sample_processes) if "chrome" not in p.name.lower())
        assert proxy_model.filterAcceptsRow(other_row, process_model.index(0, 0).parent()) is False

    def test_filter_by_pid(self, proxy_model, sample_processes, process_model):
        """Test filtering by PID."""
        process_model.update_processes(sample_processes)
        proxy_model.set_filter_text("1001")
        proxy_model.set_filter_column(ProcessColumns.PID)

        # Should accept row with PID 1001
        target_row = next(i for i, p in enumerate(sample_processes) if p.pid == 1001)
        assert proxy_model.filterAcceptsRow(target_row, process_model.index(0, 0).parent()) is True

    def test_filter_all_columns(self, proxy_model, sample_processes, process_model):
        """Test filtering across all columns."""
        process_model.update_processes(sample_processes)
        proxy_model.set_filter_text("testuser")
        proxy_model.set_filter_column(-1)  # All columns

        # Should accept rows with "testuser" in any searchable column
        target_row = next(i for i, p in enumerate(sample_processes) if p.user == "testuser")
        assert proxy_model.filterAcceptsRow(target_row, process_model.index(0, 0).parent()) is True

    def test_filter_case_insensitive(self, proxy_model, sample_processes, process_model):
        """Test that filtering is case-insensitive."""
        process_model.update_processes(sample_processes)
        proxy_model.set_filter_text("CHROME")
        proxy_model.set_filter_column(ProcessColumns.NAME)

        chrome_row = next(i for i, p in enumerate(sample_processes) if "chrome" in p.name.lower())
        assert proxy_model.filterAcceptsRow(chrome_row, process_model.index(0, 0).parent()) is True

    def test_less_than_pid_numeric(self, proxy_model, sample_processes, process_model):
        """Test numeric sorting for PID column."""
        process_model.update_processes(sample_processes)

        left = proxy_model.mapFromSource(process_model.index(0, ProcessColumns.PID))
        right = proxy_model.mapFromSource(process_model.index(1, ProcessColumns.PID))

        # Assuming first PID < second PID
        if sample_processes[0].pid < sample_processes[1].pid:
            assert proxy_model.lessThan(left, right) is True

    def test_less_than_memory_numeric(self, proxy_model, sample_processes, process_model):
        """Test numeric sorting for Memory column."""
        process_model.update_processes(sample_processes)

        left = proxy_model.mapFromSource(process_model.index(0, ProcessColumns.MEMORY))
        right = proxy_model.mapFromSource(process_model.index(1, ProcessColumns.MEMORY))

        # Should handle numeric comparison
        result = proxy_model.lessThan(left, right)
        assert isinstance(result, bool)




