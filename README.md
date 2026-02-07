# Todo Console App - Phase I

An in-memory Python console application for managing todo tasks with basic CRUD operations.

## Features

- **Add Task**: Create new tasks with title and optional description
- **View Tasks**: Display all tasks with status indicators
- **Mark Complete**: Toggle task completion status
- **Update Task**: Edit task title and description
- **Delete Task**: Remove tasks with confirmation

## Prerequisites

- Python 3.12+ (3.13+ recommended)
- pip or UV package manager

## Installation

### Using pip (venv)

```bash
# Clone the repository
git clone <repository-url>
cd hackathon-2todo-phase-1

# Create and activate virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -e ".[dev]"
```

### Using UV (recommended)

```bash
# Install UV if not installed
curl -LsSf https://astral.sh/uv/install.sh | sh

# Sync dependencies
uv sync

# Run with UV
uv run python -m src.main
```

## Usage

Run the application:

```bash
# Using pip/venv
python -m src.main

# Using UV
uv run python -m src.main

# Or if installed as script
todo
```

You'll see the main menu:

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

1. Press `1` to add a task, enter "Buy groceries"
2. Press `2` to view your tasks
3. Press `3` to mark the task complete (enter ID: 1)
4. Press `6` to exit

## Running Tests

```bash
# Run all tests
./venv/bin/pytest

# Run with coverage
./venv/bin/pytest --cov=src

# Run only unit tests
./venv/bin/pytest tests/unit/

# Run only integration tests
./venv/bin/pytest tests/integration/
```

## Project Structure

```
hackathon-2todo-phase-1/
├── src/
│   ├── __init__.py          # Package metadata
│   ├── main.py              # Application entry point
│   ├── models/
│   │   ├── __init__.py
│   │   └── task.py          # Task entity
│   ├── services/
│   │   ├── __init__.py
│   │   ├── task_store.py    # In-memory storage
│   │   └── task_service.py  # Business logic
│   ├── cli/
│   │   ├── __init__.py
│   │   ├── menu.py          # Menu display and loop
│   │   └── handlers.py      # CLI input handlers
│   └── lib/
│       ├── __init__.py
│       ├── exceptions.py    # Custom exceptions
│       └── validators.py    # Input validation
├── tests/
│   ├── conftest.py          # Shared fixtures
│   ├── unit/                # Unit tests
│   └── integration/         # Integration tests
├── specs/                   # SDD specifications
├── pyproject.toml           # Project configuration
└── README.md                # This file
```

## Architecture

The application follows **Clean Architecture** principles:

- **Models**: Data entities (Task)
- **Services**: Business logic (TaskService, TaskStore)
- **CLI**: User interface layer (menu, handlers)
- **Lib**: Shared utilities (validators, exceptions)

This design enables easy evolution to Phase II (Web App) by wrapping the services layer with FastAPI.

## Phase I Scope

- In-memory storage (data lost on exit)
- Single-user application
- Basic CRUD operations only
- No due dates, priorities, or tags (Phase V features)

## Hackathon Info

This is **Phase I** of the Todo Evolution Hackathon project:

| Phase | Description |
|-------|-------------|
| I | Console App (this phase) |
| II | Full-Stack Web App |
| III | AI Chatbot |
| IV | Kubernetes Deployment |
| V | Cloud Deployment |

## License

MIT
