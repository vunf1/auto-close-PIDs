"""
Tests for ProcessTableModel.
"""

import pytest
from PySide6.QtCore import Qt, QModelIndex

from auto_close_pids.models.process_model import ProcessTableModel
from auto_close_pids.models.process_info import ProcessInfo
from auto_close_pids.constants import ProcessColumns


class TestProcessTableModel:
    """Test cases for ProcessTableModel."""

    def test_initialization(self, process_model):
        """Test model initialization."""
        assert process_model.rowCount() == 0
        assert process_model.columnCount() == ProcessColumns.COLUMN_COUNT

    def test_row_count(self, process_model, sample_processes):
        """Test row count after updating processes."""
        process_model.update_processes(sample_processes)
        assert process_model.rowCount() == len(sample_processes)

    def test_column_count(self, process_model):
        """Test column count."""
        assert process_model.columnCount() == ProcessColumns.COLUMN_COUNT

    def test_header_data(self, process_model):
        """Test header data retrieval."""
        for i, expected_name in enumerate(ProcessColumns.COLUMN_NAMES):
            header = process_model.headerData(i, Qt.Horizontal, Qt.DisplayRole)
            assert header == expected_name

    def test_flags_checkbox_column(self, process_model, sample_processes):
        """Test flags for checkbox column."""
        process_model.update_processes(sample_processes)
        index = process_model.index(0, ProcessColumns.CHECKBOX)

        flags = process_model.flags(index)
        assert flags & Qt.ItemIsUserCheckable
        assert flags & Qt.ItemIsEnabled
        assert flags & Qt.ItemIsSelectable

    def test_flags_non_checkbox_column(self, process_model, sample_processes):
        """Test flags for non-checkbox columns."""
        process_model.update_processes(sample_processes)
        index = process_model.index(0, ProcessColumns.NAME)

        flags = process_model.flags(index)
        assert not (flags & Qt.ItemIsUserCheckable)
        assert flags & Qt.ItemIsEnabled
        assert flags & Qt.ItemIsSelectable

    def test_data_display_role(self, process_model, sample_processes):
        """Test data retrieval for display role."""
        process_model.update_processes(sample_processes)
        proc = sample_processes[0]

        # Test PID
        pid_index = process_model.index(0, ProcessColumns.PID)
        assert process_model.data(pid_index, Qt.DisplayRole) == proc.pid

        # Test Name
        name_index = process_model.index(0, ProcessColumns.NAME)
        assert process_model.data(name_index, Qt.DisplayRole) == proc.display_name

        # Test User
        user_index = process_model.index(0, ProcessColumns.USER)
        assert process_model.data(user_index, Qt.DisplayRole) == proc.user

        # Test Status
        status_index = process_model.index(0, ProcessColumns.STATUS)
        assert process_model.data(status_index, Qt.DisplayRole) == proc.status

        # Test Memory
        memory_index = process_model.index(0, ProcessColumns.MEMORY)
        assert process_model.data(memory_index, Qt.DisplayRole) == f"{proc.memory_mb:.1f}"

    def test_data_checkbox_role(self, process_model, sample_processes):
        """Test checkbox data retrieval."""
        process_model.update_processes(sample_processes)
        index = process_model.index(0, ProcessColumns.CHECKBOX)

        # Initially unchecked
        assert process_model.data(index, Qt.CheckStateRole) == Qt.Unchecked

        # Check it
        process_model.setData(index, Qt.Checked, Qt.CheckStateRole)
        assert process_model.data(index, Qt.CheckStateRole) == Qt.Checked

    def test_set_data_checkbox(self, process_model, sample_processes):
        """Test setting checkbox data."""
        process_model.update_processes(sample_processes)
        index = process_model.index(0, ProcessColumns.CHECKBOX)
        proc = sample_processes[0]

        # Check
        result = process_model.setData(index, Qt.Checked, Qt.CheckStateRole)
        assert result is True
        assert proc.pid in process_model.get_checked_pids()

        # Uncheck
        result = process_model.setData(index, Qt.Unchecked, Qt.CheckStateRole)
        assert result is True
        assert proc.pid not in process_model.get_checked_pids()

    def test_set_data_invalid(self, process_model, sample_processes):
        """Test setting data on invalid index."""
        process_model.update_processes(sample_processes)
        index = process_model.index(0, ProcessColumns.NAME)  # Non-checkbox column

        result = process_model.setData(index, "test", Qt.EditRole)
        assert result is False

    def test_update_processes_preserves_checkboxes(self, process_model, sample_processes):
        """Test that checkbox state is preserved when updating processes."""
        process_model.update_processes(sample_processes)

        # Check some processes
        process_model.setData(
            process_model.index(0, ProcessColumns.CHECKBOX), Qt.Checked, Qt.CheckStateRole
        )
        process_model.setData(
            process_model.index(1, ProcessColumns.CHECKBOX), Qt.Checked, Qt.CheckStateRole
        )

        checked_before = process_model.get_checked_pids()

        # Update with same processes
        process_model.update_processes(sample_processes)

        checked_after = process_model.get_checked_pids()
        assert checked_after == checked_before

    def test_update_processes_removes_missing_pids(self, process_model, sample_processes):
        """Test that checkboxes for removed processes are cleared."""
        process_model.update_processes(sample_processes)

        # Check all processes
        for i in range(len(sample_processes)):
            process_model.setData(
                process_model.index(i, ProcessColumns.CHECKBOX), Qt.Checked, Qt.CheckStateRole
            )

        # Update with subset
        subset = sample_processes[:2]
        process_model.update_processes(subset)

        checked = process_model.get_checked_pids()
        assert all(pid in [p.pid for p in subset] for pid in checked)

    def test_get_checked_pids(self, process_model, sample_processes):
        """Test getting checked PIDs."""
        process_model.update_processes(sample_processes)

        # Check first and third
        process_model.setData(
            process_model.index(0, ProcessColumns.CHECKBOX), Qt.Checked, Qt.CheckStateRole
        )
        process_model.setData(
            process_model.index(2, ProcessColumns.CHECKBOX), Qt.Checked, Qt.CheckStateRole
        )

        checked = process_model.get_checked_pids()
        assert len(checked) == 2
        assert sample_processes[0].pid in checked
        assert sample_processes[2].pid in checked
        assert checked == sorted(checked)  # Should be sorted

    def test_select_all(self, process_model, sample_processes):
        """Test selecting all processes."""
        process_model.update_processes(sample_processes)
        process_model.select_all()

        checked = process_model.get_checked_pids()
        assert len(checked) == len(sample_processes)
        assert set(checked) == {p.pid for p in sample_processes}

    def test_clear_selection(self, process_model, sample_processes):
        """Test clearing selection."""
        process_model.update_processes(sample_processes)

        # Select all
        process_model.select_all()
        assert len(process_model.get_checked_pids()) > 0

        # Clear
        process_model.clear_selection()
        assert len(process_model.get_checked_pids()) == 0

    def test_get_checked_count(self, process_model, sample_processes):
        """Test getting checked count."""
        process_model.update_processes(sample_processes)

        assert process_model.get_checked_count() == 0

        process_model.setData(
            process_model.index(0, ProcessColumns.CHECKBOX), Qt.Checked, Qt.CheckStateRole
        )
        assert process_model.get_checked_count() == 1

        process_model.setData(
            process_model.index(1, ProcessColumns.CHECKBOX), Qt.Checked, Qt.CheckStateRole
        )
        assert process_model.get_checked_count() == 2

    def test_text_alignment(self, process_model, sample_processes):
        """Test text alignment for different columns."""
        process_model.update_processes(sample_processes)

        # Numeric columns should be right-aligned
        pid_index = process_model.index(0, ProcessColumns.PID)
        alignment = process_model.data(pid_index, Qt.TextAlignmentRole)
        assert alignment & Qt.AlignRight

        memory_index = process_model.index(0, ProcessColumns.MEMORY)
        alignment = process_model.data(memory_index, Qt.TextAlignmentRole)
        assert alignment & Qt.AlignRight

        # Text columns should be left-aligned
        name_index = process_model.index(0, ProcessColumns.NAME)
        alignment = process_model.data(name_index, Qt.TextAlignmentRole)
        assert alignment & Qt.AlignLeft




