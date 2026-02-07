# Implementation Plan: Phase I Intermediate - Task Organization

**Branch**: `002-task-organization` | **Date**: 2026-02-07 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/002-task-organization/spec.md`
**Depends On**: `001-console-todo` (existing codebase)

## Summary

Enhance the Phase I console todo app with intermediate-level features: task priorities (high/medium/low), tags/categories, due dates, keyword search, attribute-based filtering, and multi-criteria sorting. All features extend the existing clean architecture (models/services/cli/lib) without breaking existing CRUD functionality.

## Technical Context

**Language/Version**: Python 3.12+ (standard library only)
**Primary Dependencies**: None (standard library: dataclasses, datetime, enum)
**Storage**: In-memory (Python dict) — extends existing TaskStore
**Testing**: pytest 8.0+ with pytest-cov
**Target Platform**: Console/CLI (cross-platform)
**Project Type**: Single project
**Performance Goals**: Instant response for all operations (< 100ms for up to 50 tasks)
**Constraints**: Standard library only, no external packages beyond dev tools
**Scale/Scope**: Single-user, in-memory, up to 50 tasks per session

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| # | Principle | Status | Evidence |
|---|-----------|--------|----------|
| I | Spec-Driven Development | PASS | Specification created via `/sp.specify`, plan via `/sp.plan` |
| II | Phased Evolution | PASS | Intermediate features within Phase I, extends 001-console-todo |
| III | Test-First Development | PASS | All new features will have unit + integration tests |
| IV | Clean Architecture | PASS | Extends existing models/services/cli/lib separation |
| V | Cloud-Native Readiness | PASS | Stateless design, configuration-ready |
| VI | Security First | PASS | Input validation on all new fields (priority, tags, dates) |

**Gate Result**: ALL PASS — proceed to Phase 0.

## Project Structure

### Documentation (this feature)

```text
specs/002-task-organization/
├── plan.md              # This file
├── research.md          # Phase 0 output
├── data-model.md        # Phase 1 output
├── quickstart.md        # Phase 1 output
├── contracts/           # Phase 1 output
│   └── cli-interface.md
└── tasks.md             # Phase 2 output (/sp.tasks)
```

### Source Code (repository root)

```text
src/
├── models/
│   ├── __init__.py
│   ├── task.py           # MODIFY: Add priority, tags, due_date fields
│   └── priority.py       # NEW: Priority enum
├── services/
│   ├── __init__.py
│   ├── task_store.py     # MODIFY: Pass new fields in add/update
│   └── task_service.py   # MODIFY: Add search, filter, sort methods
├── cli/
│   ├── __init__.py
│   ├── handlers.py       # MODIFY: Update existing + add new handlers
│   └── menu.py           # MODIFY: Add new menu options (7-9)
└── lib/
    ├── __init__.py
    ├── exceptions.py     # No changes needed
    └── validators.py     # MODIFY: Add validate_priority, validate_tags, validate_due_date

tests/
├── unit/
│   ├── test_task.py          # MODIFY: Test new fields
│   ├── test_task_service.py  # MODIFY: Test search, filter, sort
│   ├── test_validators.py    # MODIFY: Test new validators
│   └── test_priority.py      # NEW: Test Priority enum
├── integration/
│   ├── test_add_task.py      # MODIFY: Test new field prompts
│   ├── test_view_tasks.py    # MODIFY: Test enhanced display
│   ├── test_update_task.py   # MODIFY: Test priority/tags/date updates
│   ├── test_search.py        # NEW: Search integration tests
│   ├── test_filter.py        # NEW: Filter integration tests
│   └── test_sort.py          # NEW: Sort integration tests
└── conftest.py               # MODIFY: Add fixtures with new fields
```

**Structure Decision**: Extends existing single-project layout. One new module (`models/priority.py`) added. All other changes are modifications to existing files.

## Design Decisions

### D1: Priority as Enum

Add a `Priority` enum in `src/models/priority.py` with values HIGH, MEDIUM, LOW. Each has a numeric weight for sorting (HIGH=1, MEDIUM=2, LOW=3) and display format ([H], [M], [L]).

**Rationale**: Enum enforces valid values at the type level, supports sorting via weight, and is extensible for future phases.

### D2: Tags as List of Strings on Task

Store tags directly on the Task dataclass as `list[str]`. Normalize on input (lowercase, trimmed, max 30 chars). Max 10 tags per task.

**Rationale**: Simple and sufficient for in-memory Phase I. No need for a separate Tag entity until persistence is added in Phase II.

### D3: Due Date as Optional date

Add `due_date: Optional[date]` to Task. Use `datetime.date` from standard library. Calculate due date status (overdue/today/upcoming) at display time.

**Rationale**: `date` (not `datetime`) is appropriate since we only need calendar dates. Status is derived, not stored.

### D4: Search/Filter/Sort in TaskService

Add `search_tasks()`, `filter_tasks()`, and `sort_tasks()` methods to TaskService. These operate on the task list returned by the store and return filtered/sorted copies.

**Rationale**: Keeps TaskStore as a simple CRUD store. Query logic belongs in the service layer per clean architecture.

### D5: Menu Expansion (6 → 9 options)

Expand menu from 6 to 9 options: existing 1-5, then 6=Search, 7=Filter, 8=Sort, 9=Exit.

**Rationale**: Keeps menu simple and discoverable. Each intermediate feature gets its own menu entry.

### D6: Backward-Compatible Task Enhancement

New Task fields all have defaults: `priority=Priority.MEDIUM`, `tags=[]`, `due_date=None`. Existing code creating tasks without these fields continues to work.

**Rationale**: Zero breaking changes to existing 001-console-todo functionality.

## Complexity Tracking

> No complexity violations. All changes follow existing patterns.

| Decision | Justification |
|----------|---------------|
| D1: Priority enum in separate module | Keeps models/ focused; enum is reusable across services |
| D4: Query methods in service layer | Follows established pattern of TaskService wrapping TaskStore |
