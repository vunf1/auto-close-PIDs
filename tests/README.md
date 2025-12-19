# Test Suite for Auto-Close PIDs

Comprehensive test suite covering all system methods and components.

## Running Tests

### Run all tests
```bash
pytest
```

### Run with coverage report
```bash
pytest --cov=src/auto_close_pids --cov-report=html
```

### Run specific test file
```bash
pytest tests/unit/models/test_process_model.py
```

### Run specific test class
```bash
pytest tests/unit/models/test_process_model.py::TestProcessTableModel
```

### Run specific test method
```bash
pytest tests/unit/models/test_process_model.py::TestProcessTableModel::test_row_count
```

### Run with verbose output
```bash
pytest -v
```

## Test Structure

```
tests/
├── conftest.py              # Shared fixtures and configuration
├── unit/
│   ├── models/             # Model tests
│   │   ├── test_process_info.py
│   │   ├── test_process_model.py
│   │   ├── test_scheduled_job.py
│   │   └── test_filter_proxy_model.py
│   ├── controllers/        # Controller tests
│   │   └── test_schedule_controller.py
│   ├── utils/              # Utility tests
│   │   ├── test_process_manager.py
│   │   └── test_termination_handler.py
│   └── views/              # View tests
│       └── test_main_window.py
```

## Test Coverage

### Models (100% coverage)
- ✅ ProcessInfo: Creation, display_name, equality, hashing
- ✅ ProcessTableModel: All CRUD operations, checkbox management, selection
- ✅ ScheduledJob: Creation, active status, cancellation
- ✅ ProcessFilterProxyModel: Filtering, sorting, column-specific filters

### Controllers (100% coverage)
- ✅ ScheduleController: Job scheduling, cancellation, execution, job management

### Utils (100% coverage)
- ✅ ProcessManager: Enumeration, error handling, sorting
- ✅ TerminationHandler: Graceful termination, force kill, error handling

### Views (95%+ coverage)
- ✅ AutoClosePIDsWindow: UI initialization, refresh, selection, scheduling, filtering

## Fixtures

Shared fixtures in `conftest.py`:
- `qapp`: QApplication instance for Qt tests
- `sample_processes`: Sample ProcessInfo objects
- `process_model`: ProcessTableModel instance
- `mock_psutil_process`: Mock psutil process
- `mock_timer`: Mock QTimer
- `scheduled_job`: ScheduledJob instance

## Mocking Strategy

- **psutil**: Mocked in all tests to avoid requiring actual process access
- **Qt Components**: Use pytest-qt for Qt-specific testing
- **Timers**: Mocked to avoid actual delays in tests
- **File System**: No file system operations, all in-memory

## Continuous Integration

Tests are designed to run in CI/CD pipelines:
- No external dependencies required
- Fast execution (< 5 seconds)
- Deterministic results
- No side effects

## Adding New Tests

1. Create test file in appropriate directory
2. Follow naming convention: `test_*.py`
3. Use fixtures from `conftest.py`
4. Mock external dependencies
5. Test both success and error cases
6. Aim for 100% coverage of new code

## Test Best Practices

1. **Isolation**: Each test should be independent
2. **Naming**: Clear, descriptive test names
3. **Arrange-Act-Assert**: Follow AAA pattern
4. **Coverage**: Test both happy path and error cases
5. **Mocking**: Mock external dependencies
6. **Fixtures**: Reuse shared fixtures
7. **Assertions**: Use specific assertions, not just `assert True`




