"""
Filter proxy model for process table filtering.
"""

from typing import Any, Optional
from PySide6.QtCore import QSortFilterProxyModel, QModelIndex, Qt
from PySide6.QtWidgets import QWidget

from ..constants import ProcessColumns
from .process_info import ProcessInfo


class ProcessFilterProxyModel(QSortFilterProxyModel):
    """Proxy model for filtering and sorting process table."""

    def __init__(self, parent: Optional[QWidget] = None):
        """
        Initialize the filter proxy model.

        Args:
            parent: Parent widget.
        """
        super().__init__(parent)
        self._filter_text: str = ""
        self._filter_column: int = -1  # -1 means all columns

    def set_filter_text(self, text: str) -> None:
        """
        Set the filter text.

        Args:
            text: Filter text (case-insensitive search).
        """
        self._filter_text = text.lower().strip()
        self.invalidateFilter()

    def set_filter_column(self, column: int) -> None:
        """
        Set the column to filter on.

        Args:
            column: Column index to filter, or -1 for all columns.
        """
        self._filter_column = column
        self.invalidateFilter()

    def filterAcceptsRow(self, source_row: int, source_parent: QModelIndex) -> bool:
        """
        Determine if a row should be included in the filtered model.

        Args:
            source_row: Row index in source model.
            source_parent: Parent index in source model.

        Returns:
            True if row should be included, False otherwise.
        """
        if not self._filter_text:
            return True

        source_model = self.sourceModel()
        if not source_model:
            return True

        # If filtering by specific column
        if self._filter_column >= 0:
            index = source_model.index(source_row, self._filter_column, source_parent)
            data = source_model.data(index, Qt.DisplayRole)
            if data is not None:
                return self._filter_text in str(data).lower()
            return False

        # Filter across all searchable columns
        searchable_columns = [
            ProcessColumns.PID,
            ProcessColumns.NAME,
            ProcessColumns.USER,
            ProcessColumns.STATUS,
        ]

        for col in searchable_columns:
            index = source_model.index(source_row, col, source_parent)
            data = source_model.data(index, Qt.DisplayRole)
            if data is not None and self._filter_text in str(data).lower():
                return True

        return False

    def lessThan(self, left: QModelIndex, right: QModelIndex) -> bool:
        """
        Custom sorting logic.

        Args:
            left: Left index (proxy model index).
            right: Right index (proxy model index).

        Returns:
            True if left < right.
        """
        source_model = self.sourceModel()
        if not source_model:
            return super().lessThan(left, right)

        # Map proxy indices to source indices
        left_source = self.mapToSource(left)
        right_source = self.mapToSource(right)

        # For numeric columns (PID, Memory), sort numerically
        if left_source.column() == ProcessColumns.PID:
            left_data = source_model.data(left_source, Qt.DisplayRole)
            right_data = source_model.data(right_source, Qt.DisplayRole)
            try:
                return int(left_data) < int(right_data)
            except (ValueError, TypeError):
                return super().lessThan(left, right)

        if left_source.column() == ProcessColumns.MEMORY:
            left_data = source_model.data(left_source, Qt.DisplayRole)
            right_data = source_model.data(right_source, Qt.DisplayRole)
            try:
                return float(left_data) < float(right_data)
            except (ValueError, TypeError):
                return super().lessThan(left, right)

        return super().lessThan(left, right)

