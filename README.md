# Auto-Close PIDs

A premium cross-platform Qt (PySide6) desktop application for scheduling automatic termination of selected processes after a specified delay. Perfect for freeing system resources after completing tasks.

## Features

- **Modern Premium UI**: Beautiful, professional interface with modern styling
- **Process Management**: View all running processes with PID, name, user, status, and memory usage
- **Flexible Scheduling**: Schedule termination in seconds, minutes, or hours
- **Multi-Schedule Support**: Handle multiple independent schedules securely (single or multiple processes per schedule)
- **Checkbox Selection**: Easy multi-select with checkboxes that persist across refreshes
- **Graceful Termination**: Attempts graceful termination first, then force-kills if necessary
- **Cross-Platform**: Works on Windows, macOS, and Linux
- **Auto-Refresh**: Automatically refreshes process list every 5 seconds
- **Safe Operation**: Only terminates user-selected processes with clear error reporting

## Requirements

- Python 3.10 or higher
- PySide6 (Qt for Python)
- psutil

## Installation

1. Clone or download this repository
2. Install dependencies:

```bash
pip install -r requirements.txt
```

## Usage

Run the application:

```bash
python main.py
```

Or on Unix-like systems:

```bash
python3 main.py
```

### How to Use

1. **View Processes**: The table shows all running processes. Use the "Refresh" button to manually update the list.

2. **Select Processes**: 
   - Click checkboxes to select individual processes
   - Use "Select All" to select all processes
   - Use "Clear Selection" to deselect all

3. **Schedule Termination**:
   - Select one or more processes
   - Enter the delay amount and choose the unit (seconds/minutes/hours)
   - Click "Schedule Terminate"
   - You can schedule multiple independent terminations (e.g., one process in 5 minutes, another in 10 minutes)

4. **Cancel Schedules**: Click "Cancel All Schedules" to cancel all pending terminations

5. **View Results**: After scheduled termination executes, a dialog shows the results for each process

## Project Structure

```
auto-close-PIDs/
├── src/
│   └── auto_close_pids/
│       ├── __init__.py
│       ├── main.py              # Application entry point
│       ├── constants.py          # Configuration constants
│       ├── models/               # Data models
│       │   ├── __init__.py
│       │   ├── process_info.py   # ProcessInfo dataclass
│       │   ├── process_model.py  # Qt table model
│       │   └── scheduled_job.py  # ScheduledJob dataclass
│       ├── views/                # UI components
│       │   ├── __init__.py
│       │   └── main_window.py    # Main window view
│       ├── controllers/          # Business logic controllers
│       │   ├── __init__.py
│       │   └── schedule_controller.py  # Schedule management
│       └── utils/                # Utility modules
│           ├── __init__.py
│           ├── process_manager.py      # Process enumeration
│           └── termination_handler.py  # Process termination
├── main.py                       # Entry point script
├── requirements.txt              # Python dependencies
├── README.md                     # This file
└── LICENSE                       # License file
```

## Architecture

The application follows a professional MVC-like architecture:

- **Models**: Data structures and Qt models (`ProcessInfo`, `ProcessTableModel`, `ScheduledJob`)
- **Views**: UI components (`AutoClosePIDsWindow`)
- **Controllers**: Business logic (`ScheduleController`)
- **Utils**: Helper modules (`ProcessManager`, `TerminationHandler`)
- **Constants**: Configuration and constants

## Safety & Permissions

- **No Auto-Escalation**: The application does not automatically request elevated privileges
- **User Selection Only**: Only processes explicitly selected by the user are terminated
- **Error Handling**: Clear error messages for permission issues, with notes about elevated rights
- **Graceful Termination**: Attempts graceful termination before force-killing
- **Process Validation**: Checks if processes are already exited before attempting termination

### Permission Notes

- Some system processes may require elevated (administrator/root) privileges to terminate
- The application will report access denied errors clearly
- On Windows, you may need to run as Administrator for some processes
- On Linux/macOS, you may need to run with `sudo` for some processes

## Technical Details

### Termination Process

1. Check if process is already exited or zombie
2. Send terminate signal (graceful)
3. Wait up to 3 seconds
4. If still running, send kill signal (force)
5. Wait up to 3 seconds
6. Report results

### Scheduling

- Each schedule is independent and managed by a unique job ID
- Uses Qt's `QTimer` for delayed execution
- Multiple schedules can run concurrently
- All schedules can be cancelled at once

### Process Enumeration

- Uses `psutil.process_iter()` for efficient enumeration
- Handles `NoSuchProcess`, `AccessDenied`, and `ZombieProcess` exceptions gracefully
- Sorts processes by name (case-insensitive), then PID

## Development

### Code Standards

- Type hints (PEP 484)
- Google-style docstrings
- Clean architecture with separation of concerns
- Cross-platform compatibility

### Running Tests

Currently, the application is designed for direct use. Unit tests can be added following standard Python testing practices.

## License

See LICENSE file for details.

## Contributing

Contributions are welcome! Please ensure code follows the existing style and includes appropriate type hints and docstrings.

## Support

For issues, questions, or contributions, please use the repository's issue tracker.




