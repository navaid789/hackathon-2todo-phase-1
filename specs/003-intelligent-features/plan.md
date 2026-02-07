# Implementation Plan: Phase I Advanced - Intelligent Features

**Branch**: `003-intelligent-features` | **Date**: 2026-02-07 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/003-intelligent-features/spec.md`

## Summary

Add recurring task support (daily/weekly/monthly/custom), enhanced due dates with time component, console-based reminder banners, and recurring task completion history. Builds on existing 002-task-organization codebase (208 tests, 9-option menu). Key technical challenge: auto-rescheduling on completion with month-end overflow handling, and introducing a due_time field without breaking the existing date-only system.

## Technical Context

**Language/Version**: Python 3.12+
**Primary Dependencies**: Standard library only (no external deps except pytest for testing)
**Storage**: In-memory (dict-based TaskStore, data lost between sessions)
**Testing**: pytest
**Target Platform**: Linux/macOS/Windows console (WSL2 currently)
**Project Type**: Single project
**Performance Goals**: N/A (single-user console app)
**Constraints**: Standard library only, no external packages, Python 3.12+
**Scale/Scope**: Single-user, in-memory, ~15 source files, ~250 tests target

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

The constitution template has placeholder values. Applying the project's established principles from previous features:

| Principle | Status | Notes |
|-----------|--------|-------|
| Clean Architecture (models/services/cli/lib) | PASS | New models (RecurrencePattern) follow existing pattern |
| Standard Library Only | PASS | All features use datetime, calendar, enum — no external deps |
| Test-First Development | PASS | Tests written before implementation per established workflow |
| Integration Testing | PASS | CLI handler tests for all new user flows |
| Simplicity (YAGNI) | PASS | No over-engineering — completion history is a simple list, not a full event store |
| Backward Compatibility | PASS | SC-008 requires all 208 existing tests pass unchanged |

## Design Decisions

### D1: RecurrencePattern as Separate Dataclass (not Enum)

**Decision**: Create `RecurrencePattern` as a dataclass with `type` (Enum) and `interval` (int) rather than a flat enum.

**Rationale**: The CUSTOM type needs a configurable interval (1-365 days). A flat enum cannot carry this data. A dataclass with a `RecurrenceType` enum and an interval field cleanly separates the type from the interval.

**Alternatives rejected**:
- Flat enum with fixed intervals: Cannot support "every N days" custom patterns
- String-based pattern: Error-prone, harder to validate and sort

### D2: Due Time as Optional[time] Separate Field (not replacing due_date)

**Decision**: Add `due_time: Optional[time] = None` as a new field on Task rather than changing `due_date: Optional[date]` to `Optional[datetime]`.

**Rationale**: Preserves backward compatibility completely. Existing code that reads `due_date` as `date` continues to work. Time is additive. The `due_date_status` property checks both fields. This avoids breaking all 208 existing tests.

**Alternatives rejected**:
- Change due_date to Optional[datetime]: Breaks every existing test that sets/checks due_date as a date object
- Single string field: Loses type safety and requires parsing everywhere

### D3: Recurrence Group ID via Simple Counter

**Decision**: Use a simple auto-incrementing `recurrence_group_id: Optional[int]` on Task. When a recurring task is created, it gets a group ID. When auto-rescheduled, the new task shares the same group ID.

**Rationale**: Enables history tracking by filtering completed tasks with the same group ID. Simple to implement — just another counter on TaskStore.

**Alternatives rejected**:
- UUID-based group: Overkill for in-memory single-session app
- Parent/child task references: Adds complexity with chains of linked tasks

### D4: Completion History via CompletionRecord List on TaskStore

**Decision**: Store completion records as a list of `CompletionRecord` dataclasses on `TaskStore`, keyed by recurrence_group_id.

**Rationale**: Keeps Task dataclass clean. History is a storage concern — completed instances are recorded in the store, not carried on individual tasks. Querying history = filter by group ID.

**Alternatives rejected**:
- History on Task itself: Each task carries history of all past instances — confusing since each task is just one instance
- Separate HistoryStore: Over-engineering for in-memory storage

### D5: Reminders via check_reminders() Called Before Menu Display

**Decision**: Add a `check_reminders(service)` function called in `run_menu()` before `display_menu()` each loop iteration.

**Rationale**: No background threads, no timers, no external deps. Checks on every menu display — simple and effective for a console app. Uses the existing service to query tasks with due dates within the reminder window.

**Alternatives rejected**:
- Background thread with timer: Over-engineering, threading adds complexity
- Separate reminder command: User would have to manually check — defeats the purpose

### D6: Month-End Overflow via calendar.monthrange()

**Decision**: Use `calendar.monthrange(year, month)` from standard library to determine the last day of the target month when advancing monthly recurrence.

**Rationale**: Standard library function, well-tested, handles leap years. No need for dateutil or third-party libraries.

## Project Structure

### Documentation (this feature)

```text
specs/003-intelligent-features/
├── plan.md              # This file
├── research.md          # Phase 0 output
├── data-model.md        # Phase 1 output
├── quickstart.md        # Phase 1 output
├── contracts/           # Phase 1 output
│   └── cli-interface.md # CLI I/O contract
└── tasks.md             # Phase 2 output (/sp.tasks)
```

### Source Code (repository root)

```text
src/
├── models/
│   ├── __init__.py          # Exports: Priority, Task, RecurrenceType, RecurrencePattern
│   ├── priority.py          # Existing (unchanged)
│   ├── task.py              # Enhanced: +due_time, +recurrence, +recurrence_group_id
│   └── recurrence.py        # NEW: RecurrenceType enum + RecurrencePattern dataclass
├── services/
│   ├── __init__.py          # Exports: TaskStore, TaskService
│   ├── task_store.py        # Enhanced: +completion_records, +recurrence_group_counter
│   ├── task_service.py      # Enhanced: +toggle_complete with auto-reschedule, +get_history
│   └── reminder_service.py  # NEW: check_reminders(), get_overdue(), get_upcoming()
├── cli/
│   ├── __init__.py
│   ├── handlers.py          # Enhanced: add/update with recurrence, +handle_task_history
│   ├── menu.py              # Enhanced: +reminder banner, +history option (10 menu items)
│   └── reminders.py         # NEW: display_reminders() console output formatting
├── lib/
│   ├── __init__.py
│   ├── exceptions.py        # Existing (unchanged)
│   └── validators.py        # Enhanced: +validate_recurrence, +validate_due_datetime
└── main.py                  # Existing (unchanged)

tests/
├── unit/
│   ├── test_recurrence.py       # NEW: RecurrenceType, RecurrencePattern, next_due_date
│   ├── test_task.py             # Enhanced: new fields, due_time, recurrence
│   ├── test_task_service.py     # Enhanced: auto-reschedule, history
│   ├── test_validators.py       # Enhanced: recurrence, due datetime validation
│   ├── test_reminder_service.py # NEW: reminder window logic
│   └── test_priority.py        # Existing (unchanged)
├── integration/
│   ├── test_add_task.py         # Enhanced: +recurrence prompt
│   ├── test_update_task.py      # Enhanced: +recurrence management
│   ├── test_toggle_complete.py  # Enhanced: +auto-reschedule behavior
│   ├── test_view_tasks.py       # Enhanced: +recurrence indicator
│   ├── test_search.py           # Existing (unchanged)
│   ├── test_filter.py           # Existing (unchanged)
│   ├── test_sort.py             # Existing (unchanged)
│   ├── test_delete_task.py      # Existing (unchanged)
│   ├── test_reminders.py        # NEW: reminder banner display
│   └── test_task_history.py     # NEW: recurring task history view
└── conftest.py                  # Enhanced: +recurring task fixtures
```

**Structure Decision**: Continues single-project pattern with models/services/cli/lib. New modules: `src/models/recurrence.py`, `src/services/reminder_service.py`, `src/cli/reminders.py`. Menu expands from 9 to 10 options (adding "View Task History").

## Post-Design Constitution Re-Check

| Principle | Status | Notes |
|-----------|--------|-------|
| Clean Architecture | PASS | New modules follow existing separation |
| Standard Library Only | PASS | Uses datetime, calendar, enum — all stdlib |
| Test-First | PASS | Test files planned for every new module |
| Integration Testing | PASS | Handler tests for recurrence, reminders, history |
| Simplicity | PASS | CompletionRecord is a simple dataclass, not an event store |
| Backward Compatibility | PASS | due_time is additive, recurrence is Optional, existing tests unaffected |
