"""
Main entry point for Auto-Close PIDs application.
"""

import sys
from PySide6.QtWidgets import QApplication

from .views.main_window import AutoClosePIDsWindow


def main() -> int:
    """
    Main entry point for the application.

    Returns:
        Exit code.
    """
    app = QApplication(sys.argv)
    app.setApplicationName("Auto-Close PIDs")
    app.setOrganizationName("Auto-Close PIDs")

    window = AutoClosePIDsWindow()
    window.show()

    return app.exec()


if __name__ == "__main__":
    sys.exit(main())




