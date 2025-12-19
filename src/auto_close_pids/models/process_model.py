"""
Process table model for Qt TableView.
"""

from typing import Any, List, Optional, Set
from PySide6.QtCore import QAbstractTableModel, QModelIndex, Qt
from PySide6.QtWidgets import QWidget

from ..constants import ProcessColumns
from .process_info import ProcessInfo


class ProcessTableModel(QAbstractTableModel):
    """Table model for displaying process information with checkboxes."""

    def __init__(self, parent: Optional[QWidget] = None):
        """
        Initialize the process table model.

        Args:
            parent: Parent widget.
        """
        super().__init__(parent)
        self._processes: List[ProcessInfo] = []
        self._checked_pids: Set[int] = set()

    def rowCount(self, parent: QModelIndex = QModelIndex()) -> int:
        """
        Return the number of rows.

        Args:
            parent: Parent index (unused for table models).

        Returns:
            Number of rows.
        """
        return len(self._processes)

    def columnCount(self, parent: QModelIndex = QModelIndex()) -> int:
        """
        Return the number of columns.

        Args:
            parent: Parent index (unused for table models).

        Returns:
            Number of columns.
        """
        return ProcessColumns.COLUMN_COUNT

    def headerData(
        self, section: int, orientation: Qt.Orientation, role: int = Qt.DisplayRole
    ) -> Any:
        """
        Return header data for the table.

        Args:
            section: Section index.
            orientation: Orientation (Horizontal/Vertical).
            role: Data role.

        Returns:
            Header data or None.
        """
        if orientation == Qt.Horizontal and role == Qt.DisplayRole:
            if 0 <= section < ProcessColumns.COLUMN_COUNT:
                return ProcessColumns.COLUMN_NAMES[section]
        return None

    def flags(self, index: QModelIndex) -> Qt.ItemFlags:
        """
        Return item flags.

        Args:
            index: Model index.

        Returns:
            Item flags.
        """
        if not index.isValid():
            return Qt.NoItemFlags

        flags = Qt.ItemIsEnabled | Qt.ItemIsSelectable

        if index.column() == ProcessColumns.CHECKBOX:
            flags |= Qt.ItemIsUserCheckable

        return flags

    def data(self, index: QModelIndex, role: int = Qt.DisplayRole) -> Any:
        """
        Return data for the given index and role.

        Args:
            index: Model index.
            role: Data role.

        Returns:
            Data value or None.
        """
        if not index.isValid() or index.row() >= len(self._processes):
            return None

        process = self._processes[index.row()]

        if index.column() == ProcessColumns.CHECKBOX:
            if role == Qt.CheckStateRole:
                return (
                    Qt.Checked
                    if process.pid in self._checked_pids
                    else Qt.Unchecked
                )
            return None

        if role == Qt.DisplayRole:
            column = index.column()
            if column == ProcessColumns.PID:
                return process.pid
            elif column == ProcessColumns.NAME:
                return process.display_name
            elif column == ProcessColumns.USER:
                return process.user
            elif column == ProcessColumns.STATUS:
                return process.status
            elif column == ProcessColumns.MEMORY:
                return f"{process.memory_mb:.1f}"

        if role == Qt.TextAlignmentRole:
            if index.column() in (ProcessColumns.PID, ProcessColumns.MEMORY):
                return Qt.AlignRight | Qt.AlignVCenter
            return Qt.AlignLeft | Qt.AlignVCenter

        return None

    def setData(self, index: QModelIndex, value: Any, role: int = Qt.EditRole) -> bool:
        """
        Set data for the given index.

        Args:
            index: Model index.
            value: New value.
            role: Data role.

        Returns:
            True if successful, False otherwise.
        """
        if not index.isValid() or index.column() != ProcessColumns.CHECKBOX:
            return False

        if role == Qt.CheckStateRole:
            process = self._processes[index.row()]
            if value == Qt.Checked:
                self._checked_pids.add(process.pid)
            else:
                self._checked_pids.discard(process.pid)
            self.dataChanged.emit(index, index, [Qt.CheckStateRole])
            return True

        return False

    def update_processes(self, processes: List[ProcessInfo]) -> None:
        """
        Update the process list while preserving checkbox state.

        Args:
            processes: New list of processes.
        """
        # Preserve checked PIDs that still exist
        new_pids = {p.pid for p in processes}
        self._checked_pids &= new_pids  # Keep only PIDs that still exist

        self.beginResetModel()
        self._processes = processes
        self.endResetModel()

    def get_checked_pids(self) -> List[int]:
        """
        Get list of currently checked PIDs.

        Returns:
            Sorted list of checked PIDs.
        """
        return sorted(list(self._checked_pids))

    def select_all(self) -> None:
        """Select all processes."""
        self._checked_pids = {p.pid for p in self._processes}
        if self._processes:
            self.dataChanged.emit(
                self.index(0, ProcessColumns.CHECKBOX),
                self.index(len(self._processes) - 1, ProcessColumns.CHECKBOX),
                [Qt.CheckStateRole],
            )

    def clear_selection(self) -> None:
        """Clear all selections."""
        if self._checked_pids:
            self._checked_pids.clear()
            if self._processes:
                self.dataChanged.emit(
                    self.index(0, ProcessColumns.CHECKBOX),
                    self.index(len(self._processes) - 1, ProcessColumns.CHECKBOX),
                    [Qt.CheckStateRole],
                )

    def get_checked_count(self) -> int:
        """
        Get the number of checked processes.

        Returns:
            Number of checked processes.
        """
        return len(self._checked_pids)




