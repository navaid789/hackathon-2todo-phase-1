# Data Model: Phase I - Console Todo App

**Date**: 2026-02-07
**Branch**: `001-console-todo`
**Source**: [spec.md](./spec.md) Key Entities section

## Entities

### Task

Represents a single todo item in the user's list.

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| id | int | Immutable, unique, auto-generated | Unique identifier starting from 1 |
| title | str | Required, 1-200 chars | Short description of the task |
| description | str | Optional, 0-1000 chars | Extended details about the task |
| completed | bool | Default: False | Whether the task is done |
| created_at | datetime | Immutable, auto-set | Timestamp of task creation |

**Validation Rules**:
- `title` MUST NOT be empty or whitespace-only
- `title` MUST be 200 characters or fewer
- `description` MUST be 1000 characters or fewer (if provided)
- `id` MUST NOT be modified after creation
- `created_at` MUST NOT be modified after creation

**State Transitions**:

```
[Created] --mark_complete--> [Completed]
    ^                            |
    |                            |
    +------- toggle_complete ----+
```

## Storage

### TaskStore (In-Memory)

Manages the collection of tasks during a session.

| Component | Type | Description |
|-----------|------|-------------|
| _tasks | dict[int, Task] | Map of task ID to Task object |
| _next_id | int | Counter for next task ID (starts at 1) |

**Operations**:

| Operation | Input | Output | Notes |
|-----------|-------|--------|-------|
| add | Task (without ID) | Task (with ID) | Assigns next available ID |
| get | id: int | Task or None | Returns None if not found |
| get_all | - | list[Task] | All tasks, ordered by ID |
| update | id: int, updates: dict | Task or None | Returns updated task or None |
| delete | id: int | bool | True if deleted, False if not found |

**ID Assignment**:
- IDs are sequential integers starting from 1
- IDs are NEVER reused within a session
- Example: Tasks 1, 2, 3 created → delete task 2 → next task gets ID 4

## Relationships

```
┌─────────────────────────────────────────┐
│              TaskService                │
│  (Business logic, validation)           │
└─────────────────┬───────────────────────┘
                  │ uses
                  ▼
┌─────────────────────────────────────────┐
│              TaskStore                  │
│  (In-memory storage)                    │
│  _tasks: dict[int, Task]                │
│  _next_id: int                          │
└─────────────────┬───────────────────────┘
                  │ contains
                  ▼
┌─────────────────────────────────────────┐
│                Task                     │
│  id, title, description,                │
│  completed, created_at                  │
└─────────────────────────────────────────┘
```

## Phase II Evolution Path

This data model is designed to evolve into SQLModel/PostgreSQL:

| Phase I | Phase II |
|---------|----------|
| `Task` dataclass | `Task(SQLModel)` |
| `TaskStore._tasks` dict | PostgreSQL `tasks` table |
| `TaskStore._next_id` counter | PostgreSQL `SERIAL` primary key |
| `TaskService` methods | Same interface, different storage |

The `TaskService` interface remains unchanged, enabling seamless transition.
