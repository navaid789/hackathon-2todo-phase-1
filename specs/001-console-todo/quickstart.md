# Quickstart: Phase I - Console Todo App

**Date**: 2026-02-07
**Branch**: `001-console-todo`

## Prerequisites

- Python 3.13+
- UV package manager

### Install UV (if not installed)

```bash
# On macOS/Linux
curl -LsSf https://astral.sh/uv/install.sh | sh

# On Windows (PowerShell)
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"

# Verify installation
uv --version
```

## Setup

### 1. Clone and Navigate

```bash
cd /path/to/hackathon-2todo-phase-1
git checkout 001-console-todo
```

### 2. Initialize Python Environment

```bash
# Create virtual environment and install dependencies
uv sync
```

### 3. Run the Application

```bash
# Run the todo app
uv run python -m src.main

# Or if installed as script
uv run todo
```

## Usage

Once running, you'll see the main menu:

```
╔══════════════════════════════════════╗
║          TODO APPLICATION            ║
╠══════════════════════════════════════╣
║  1. Add Task                         ║
║  2. View All Tasks                   ║
║  3. Mark Task Complete               ║
║  4. Update Task                      ║
║  5. Delete Task                      ║
║  6. Exit                             ║
╚══════════════════════════════════════╝
```

### Quick Demo

1. **Add a task**: Press `1`, enter title "Buy milk"
2. **View tasks**: Press `2` to see your task list
3. **Complete it**: Press `3`, enter the task ID
4. **Exit**: Press `6` to quit

## Running Tests

```bash
# Run all tests
uv run pytest

# Run with coverage
uv run pytest --cov=src

# Run only unit tests
uv run pytest tests/unit/

# Run only integration tests
uv run pytest tests/integration/
```

## Project Structure

```
src/
├── main.py           # Entry point
├── models/
│   └── task.py       # Task entity
├── services/
│   └── task_service.py  # Business logic
├── cli/
│   ├── menu.py       # Menu display
│   └── handlers.py   # Input handlers
└── lib/
    └── validators.py # Input validation
```

## Troubleshooting

### "uv: command not found"

UV not installed. Run the install script above.

### "Python 3.13+ required"

Update Python or use pyenv:
```bash
pyenv install 3.13.0
pyenv local 3.13.0
```

### Tests failing

Ensure you're in the project root and UV environment is synced:
```bash
uv sync
uv run pytest -v
```

## Next Steps

After completing Phase I:
- Run `/sp.tasks` to generate implementation tasks
- Run `/sp.implement` to execute tasks
- Proceed to Phase II (Full-Stack Web App)
