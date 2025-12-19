"""
Main application window view.
"""

from typing import Optional
from PySide6.QtWidgets import (
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QTableView,
    QPushButton,
    QSpinBox,
    QComboBox,
    QLabel,
    QMessageBox,
    QHeaderView,
    QAbstractItemView,
    QGroupBox,
    QLineEdit,
)
from PySide6.QtCore import Qt, QTimer, Signal
from PySide6.QtGui import QFont

from ..models.process_model import ProcessTableModel
from ..models.filter_proxy_model import ProcessFilterProxyModel
from ..controllers.schedule_controller import ScheduleController
from ..utils.process_manager import ProcessManager
from ..constants import (
    AppConfig,
    TimeUnit,
    ProcessColumns,
)


class AutoClosePIDsWindow(QMainWindow):
    """Main application window for Auto-Close PIDs."""

    def __init__(self, parent: Optional[QWidget] = None):
        """
        Initialize the main window.

        Args:
            parent: Parent widget.
        """
        super().__init__(parent)
        self._process_manager = ProcessManager()
        self._schedule_controller = ScheduleController(self)
        self._auto_refresh_timer: Optional[QTimer] = None

        self._init_ui()
        self._apply_premium_styling()
        self._connect_signals()
        self._refresh_processes()

    def _init_ui(self) -> None:
        """Initialize the user interface."""
        self.setWindowTitle("Auto-Close PIDs - Process Termination Scheduler")
        self.setMinimumSize(AppConfig.WINDOW_MIN_WIDTH, AppConfig.WINDOW_MIN_HEIGHT)

        # Central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        main_layout.setSpacing(15)
        main_layout.setContentsMargins(20, 20, 20, 20)

        # Title section
        title_label = QLabel("Process Termination Scheduler")
        title_font = QFont()
        title_font.setPointSize(18)
        title_font.setBold(True)
        title_label.setFont(title_font)
        title_label.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(title_label)

        # Process table
        table_group = QGroupBox("Running Processes")
        table_layout = QVBoxLayout(table_group)
        table_layout.setSpacing(10)

        # Filter bar
        filter_layout = QHBoxLayout()
        filter_layout.setSpacing(10)
        
        filter_label = QLabel("🔍 Filter:")
        filter_label.setStyleSheet("font-weight: bold; color: #2c3e50;")
        filter_layout.addWidget(filter_label)

        self._filter_input = QLineEdit()
        self._filter_input.setPlaceholderText("Search processes by name, PID, user, or status...")
        self._filter_input.setClearButtonEnabled(True)
        filter_layout.addWidget(self._filter_input, 1)

        self._filter_column_combo = QComboBox()
        self._filter_column_combo.addItems(["All Columns", "PID", "Name", "User", "Status"])
        self._filter_column_combo.setMaximumWidth(120)
        filter_layout.addWidget(self._filter_column_combo)

        self._clear_filter_btn = QPushButton("Clear")
        self._clear_filter_btn.setMaximumWidth(80)
        filter_layout.addWidget(self._clear_filter_btn)

        table_layout.addLayout(filter_layout)

        # Create source model and proxy model
        self._source_model = ProcessTableModel(self)
        self._proxy_model = ProcessFilterProxyModel(self)
        self._proxy_model.setSourceModel(self._source_model)
        self._proxy_model.setSortCaseSensitivity(Qt.CaseInsensitive)

        self._table_view = QTableView()
        self._table_view.setModel(self._proxy_model)
        self._table_view.setSelectionBehavior(QAbstractItemView.SelectRows)
        self._table_view.setAlternatingRowColors(True)
        self._table_view.verticalHeader().setVisible(False)
        self._table_view.setSortingEnabled(True)
        self._table_view.setShowGrid(False)

        # Configure columns
        header = self._table_view.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.Fixed)  # Checkbox
        header.setSectionResizeMode(1, QHeaderView.ResizeToContents)  # PID
        header.setSectionResizeMode(2, QHeaderView.Stretch)  # Name
        header.setSectionResizeMode(3, QHeaderView.ResizeToContents)  # User
        header.setSectionResizeMode(4, QHeaderView.ResizeToContents)  # Status
        header.setSectionResizeMode(5, QHeaderView.ResizeToContents)  # Memory

        self._table_view.setColumnWidth(0, 40)

        table_layout.addWidget(self._table_view)

        # Process count label
        self._process_count_label = QLabel("0 processes")
        self._process_count_label.setAlignment(Qt.AlignRight)
        self._process_count_label.setStyleSheet("color: #7f8c8d; font-style: italic; padding: 5px;")
        table_layout.addWidget(self._process_count_label)

        main_layout.addWidget(table_group)

        # Control panel
        control_group = QGroupBox("Controls")
        control_layout = QVBoxLayout(control_group)

        # Selection controls
        selection_layout = QHBoxLayout()
        self._refresh_btn = QPushButton("🔄 Refresh")
        self._select_all_btn = QPushButton("✓ Select All")
        self._clear_btn = QPushButton("✗ Clear Selection")
        selection_layout.addWidget(self._refresh_btn)
        selection_layout.addWidget(self._select_all_btn)
        selection_layout.addWidget(self._clear_btn)
        selection_layout.addStretch()
        control_layout.addLayout(selection_layout)

        # Schedule controls
        schedule_layout = QHBoxLayout()
        schedule_layout.addWidget(QLabel("Schedule termination in:"))

        self._amount_spin = QSpinBox()
        self._amount_spin.setMinimum(AppConfig.MIN_SCHEDULE_AMOUNT)
        self._amount_spin.setMaximum(AppConfig.MAX_SCHEDULE_AMOUNT)
        self._amount_spin.setValue(AppConfig.DEFAULT_SCHEDULE_AMOUNT)
        schedule_layout.addWidget(self._amount_spin)

        self._unit_combo = QComboBox()
        self._unit_combo.addItems(TimeUnit.get_all_names())
        schedule_layout.addWidget(self._unit_combo)

        self._schedule_btn = QPushButton("⏰ Schedule Terminate")
        schedule_layout.addWidget(self._schedule_btn)

        self._cancel_all_btn = QPushButton("🚫 Cancel All Schedules")
        schedule_layout.addWidget(self._cancel_all_btn)

        schedule_layout.addStretch()
        control_layout.addLayout(schedule_layout)

        # Status label
        self._status_label = QLabel("Ready")
        self._status_label.setAlignment(Qt.AlignCenter)
        control_layout.addWidget(self._status_label)

        main_layout.addWidget(control_group)

    def _connect_signals(self) -> None:
        """Connect UI signals to slots."""
        # Button signals
        self._refresh_btn.clicked.connect(self._refresh_processes)
        self._select_all_btn.clicked.connect(self._select_all)
        self._clear_btn.clicked.connect(self._clear_selection)
        self._schedule_btn.clicked.connect(self._schedule_termination)
        self._cancel_all_btn.clicked.connect(self._cancel_all_schedules)

        # Filter signals
        self._filter_input.textChanged.connect(self._on_filter_changed)
        self._filter_column_combo.currentIndexChanged.connect(self._on_filter_column_changed)
        self._clear_filter_btn.clicked.connect(self._clear_filter)

        # Schedule controller signals
        self._schedule_controller.job_completed.connect(self._on_job_completed)

        # Auto-refresh timer
        self._auto_refresh_timer = QTimer(self)
        self._auto_refresh_timer.timeout.connect(self._refresh_processes)
        self._auto_refresh_timer.start(AppConfig.AUTO_REFRESH_INTERVAL_MS)

    def _apply_premium_styling(self) -> None:
        """Apply premium styling to the application."""
        style = """
        QMainWindow {
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1, 
                stop:0 #f8f9fa, stop:1 #e9ecef);
        }
        
        QGroupBox {
            font-weight: bold;
            font-size: 12pt;
            border: 2px solid #dee2e6;
            border-radius: 12px;
            margin-top: 15px;
            padding-top: 20px;
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1, 
                stop:0 #ffffff, stop:1 #f8f9fa);
        }
        
        QGroupBox::title {
            subcontrol-origin: margin;
            left: 15px;
            padding: 0 8px;
            color: #212529;
            background-color: transparent;
        }
        
        QTableView {
            border: 2px solid #dee2e6;
            border-radius: 8px;
            background-color: #ffffff;
            selection-background-color: qlineargradient(x1:0, y1:0, x2:0, y2:1, 
                stop:0 #4a90e2, stop:1 #357abd);
            selection-color: white;
            gridline-color: #e9ecef;
            font-size: 10pt;
        }
        
        QTableView::item {
            padding: 8px;
            border: none;
        }
        
        QTableView::item:hover {
            background-color: #f0f4f8;
        }
        
        QTableView::item:alternate {
            background-color: #f8f9fa;
        }
        
        QTableView::item:selected {
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1, 
                stop:0 #4a90e2, stop:1 #357abd);
            color: white;
        }
        
        QHeaderView::section {
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1, 
                stop:0 #495057, stop:1 #343a40);
            color: white;
            padding: 10px;
            border: none;
            font-weight: bold;
            font-size: 10pt;
            border-radius: 0px;
        }
        
        QHeaderView::section:first {
            border-top-left-radius: 6px;
        }
        
        QHeaderView::section:last {
            border-top-right-radius: 6px;
        }
        
        QPushButton {
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1, 
                stop:0 #4a90e2, stop:1 #357abd);
            color: white;
            border: none;
            padding: 12px 24px;
            border-radius: 8px;
            font-weight: bold;
            font-size: 10pt;
            min-width: 130px;
        }
        
        QPushButton:hover {
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1, 
                stop:0 #5ba0f2, stop:1 #4680cd);
        }
        
        QPushButton:pressed {
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1, 
                stop:0 #357abd, stop:1 #2a5a8d);
        }
        
        QPushButton:disabled {
            background: #ced4da;
            color: #6c757d;
        }
        
        QLineEdit {
            padding: 10px 15px;
            border: 2px solid #ced4da;
            border-radius: 8px;
            background-color: white;
            font-size: 10pt;
            selection-background-color: #4a90e2;
            selection-color: white;
        }
        
        QLineEdit:focus {
            border: 2px solid #4a90e2;
            background-color: #f8f9ff;
        }
        
        QSpinBox, QComboBox {
            padding: 10px 15px;
            border: 2px solid #ced4da;
            border-radius: 8px;
            background-color: white;
            font-size: 10pt;
            min-width: 100px;
        }
        
        QSpinBox:focus, QComboBox:focus {
            border: 2px solid #4a90e2;
            background-color: #f8f9ff;
        }
        
        QComboBox::drop-down {
            border: none;
            width: 30px;
        }
        
        QComboBox::down-arrow {
            image: none;
            border-left: 5px solid transparent;
            border-right: 5px solid transparent;
            border-top: 6px solid #495057;
            width: 0;
            height: 0;
        }
        
        QComboBox QAbstractItemView {
            border: 2px solid #ced4da;
            border-radius: 8px;
            selection-background-color: #4a90e2;
            selection-color: white;
            background-color: white;
        }
        
        QLabel {
            color: #212529;
        }
        
        QLabel[status="info"] {
            color: #28a745;
            font-weight: bold;
        }
        
        QLabel[status="warning"] {
            color: #ffc107;
            font-weight: bold;
        }
        
        QLabel[status="error"] {
            color: #dc3545;
            font-weight: bold;
        }
        """
        self.setStyleSheet(style)

    def _refresh_processes(self) -> None:
        """Refresh the process list."""
        try:
            processes = self._process_manager.enumerate_processes()
            self._source_model.update_processes(processes)
            self._update_process_count()
            self._update_status(f"Loaded {len(processes)} processes", "info")
        except Exception as e:
            self._update_status(f"Error refreshing processes: {e}", "error")
            QMessageBox.warning(
                self, "Refresh Error", f"Failed to refresh processes:\n{e}"
            )

    def _select_all(self) -> None:
        """Select all processes."""
        # Select all in source model (filtered rows will be handled)
        self._source_model.select_all()
        checked_count = self._source_model.get_checked_count()
        self._update_status(f"Selected {checked_count} process(es)", "info")

    def _clear_selection(self) -> None:
        """Clear all selections."""
        self._source_model.clear_selection()
        self._update_status("Selection cleared", "info")

    def _schedule_termination(self) -> None:
        """Schedule termination for selected processes."""
        checked_pids = self._source_model.get_checked_pids()

        if not checked_pids:
            QMessageBox.information(
                self, "No Selection", "Please select at least one process to schedule."
            )
            return

        amount = self._amount_spin.value()
        unit_name = self._unit_combo.currentText()

        # Convert to seconds
        unit = next((u for u in TimeUnit if u.display_name == unit_name), TimeUnit.SECONDS)
        delay_seconds = amount * unit.multiplier

        try:
            job_id = self._schedule_controller.schedule_termination(
                checked_pids, delay_seconds
            )

            # Update status
            unit_display = unit.display_name if amount == 1 else unit.display_name
            self._update_status(
                f"Scheduled termination of {len(checked_pids)} process(es) "
                f"in {amount} {unit_display} (Job #{job_id})",
                "info",
            )

            # Clear selection after scheduling
            self._source_model.clear_selection()
        except Exception as e:
            QMessageBox.critical(
                self, "Schedule Error", f"Failed to schedule termination:\n{e}"
            )

    def _cancel_all_schedules(self) -> None:
        """Cancel all scheduled terminations."""
        count = self._schedule_controller.cancel_all_jobs()

        if count == 0:
            QMessageBox.information(
                self, "No Schedules", "No active schedules to cancel."
            )
            return

        self._update_status(f"Cancelled {count} schedule(s)", "info")
        QMessageBox.information(
            self,
            "Schedules Cancelled",
            f"All {count} scheduled termination(s) have been cancelled.",
        )

    def _on_job_completed(self, job_id: int, results: dict) -> None:
        """
        Handle job completion signal.

        Args:
            job_id: Completed job ID.
            results: Termination results dictionary.
        """
        self._show_termination_results(results)
        self._refresh_processes()

    def _show_termination_results(self, results: dict) -> None:
        """
        Show termination results in a message box.

        Args:
            results: Dictionary mapping PID to (success, message) tuple.
        """
        if not results:
            return

        success_count = sum(1 for success, _ in results.values() if success)
        total_count = len(results)

        details = []
        for pid, (success, message) in sorted(results.items()):
            status_icon = "✓" if success else "✗"
            details.append(f"{status_icon} PID {pid}: {message}")

        message_text = (
            f"Termination Results:\n\n"
            f"Success: {success_count}/{total_count}\n\n"
            f"Details:\n" + "\n".join(details)
        )

        if success_count == total_count:
            QMessageBox.information(self, "Termination Complete", message_text)
        else:
            QMessageBox.warning(self, "Termination Results", message_text)

    def _on_filter_changed(self, text: str) -> None:
        """
        Handle filter text change.

        Args:
            text: New filter text.
        """
        self._proxy_model.set_filter_text(text)
        self._update_process_count()

    def _on_filter_column_changed(self, index: int) -> None:
        """
        Handle filter column change.

        Args:
            index: New column index (0=All, 1=PID, 2=Name, 3=User, 4=Status).
        """
        if index == 0:
            self._proxy_model.set_filter_column(-1)  # All columns
        else:
            # Map combo index to column: 1->PID, 2->Name, 3->User, 4->Status
            column_map = {
                1: ProcessColumns.PID,
                2: ProcessColumns.NAME,
                3: ProcessColumns.USER,
                4: ProcessColumns.STATUS,
            }
            self._proxy_model.set_filter_column(column_map.get(index, -1))
        self._update_process_count()

    def _clear_filter(self) -> None:
        """Clear the filter."""
        self._filter_input.clear()
        self._filter_column_combo.setCurrentIndex(0)
        self._proxy_model.set_filter_text("")
        self._proxy_model.set_filter_column(-1)
        self._update_process_count()

    def _update_process_count(self) -> None:
        """Update the process count label."""
        total = self._source_model.rowCount()
        filtered = self._proxy_model.rowCount()
        
        if filtered == total:
            self._process_count_label.setText(f"{total} process{'es' if total != 1 else ''}")
        else:
            self._process_count_label.setText(
                f"{filtered} of {total} process{'es' if total != 1 else ''} (filtered)"
            )

    def _update_status(self, message: str, status_type: str = "info") -> None:
        """
        Update the status label.

        Args:
            message: Status message.
            status_type: Status type (info, warning, error).
        """
        self._status_label.setText(message)
        self._status_label.setProperty("status", status_type)
        self._status_label.style().unpolish(self._status_label)
        self._status_label.style().polish(self._status_label)

