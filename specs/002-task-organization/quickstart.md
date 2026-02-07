# Quickstart: Phase I Intermediate - Task Organization

**Feature**: `002-task-organization`
**Date**: 2026-02-07

## Prerequisites

- Python 3.12+
- Existing Phase I console app (`001-console-todo`) working
- pytest and pytest-cov installed (`pip install -e ".[dev]"`)

## Running the App

```bash
# From project root
python -m src.main

# Or using the installed script
todo
```

## New Features Overview

### 1. Priority Levels

When adding or updating a task, you can now set priority:
- **high** (or `h`) — Critical tasks, shown as [H]
- **medium** (or `m`) — Normal tasks, shown as [M] (default)
- **low** (or `l`) — Low-priority tasks, shown as [L]

### 2. Tags/Categories

Organize tasks with comma-separated tags:
- Tags are normalized to lowercase
- Maximum 30 characters per tag, 10 tags per task
- Examples: `work`, `home`, `shopping, errands`

### 3. Due Dates

Set deadlines in YYYY-MM-DD format:
- Overdue tasks are marked with a warning indicator
- "Due Today" tasks are highlighted
- Enter `clear` when updating to remove a due date

### 4. Search (Menu option 6)

Find tasks by keyword (searches title and description, case-insensitive).

### 5. Filter (Menu option 7)

Filter your task list by:
- Completion status
- Priority level
- Tag
- Due date status (overdue, due today, upcoming, no due date)

### 6. Sort (Menu option 8)

Reorder tasks by:
- Due date (ascending/descending)
- Priority (ascending/descending)
- Title (A-Z or Z-A)
- Created date (oldest/newest first)

## Running Tests

```bash
# Run all tests
pytest

# Run only intermediate feature tests
pytest tests/unit/test_priority.py tests/unit/test_task.py tests/unit/test_validators.py
pytest tests/integration/test_search.py tests/integration/test_filter.py tests/integration/test_sort.py

# Run with coverage
pytest --cov=src --cov-report=term-missing
```
