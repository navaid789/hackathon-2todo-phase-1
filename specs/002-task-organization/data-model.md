# Data Model: Phase I Intermediate - Task Organization

**Feature**: `002-task-organization`
**Date**: 2026-02-07

## Entity: Priority (NEW)

**Module**: `src/models/priority.py`

```
Enum: Priority
├── HIGH    (weight=1, display="[H]", label="High")
├── MEDIUM  (weight=2, display="[M]", label="Medium")
└── LOW     (weight=3, display="[L]", label="Low")
```

**Properties**:
- `weight: int` — Numeric value for sorting (lower = higher priority)
- `display: str` — Short display format for list view
- `label: str` — Full text label for prompts

**Class method**:
- `from_string(value: str) -> Priority` — Parse "high"/"h"/"1" etc. to Priority enum

## Entity: Task (ENHANCED)

**Module**: `src/models/task.py` (existing, modified)

```
@dataclass Task:
├── id: int                          # (existing) Unique ID
├── title: str                       # (existing) 1-200 chars
├── description: Optional[str]       # (existing) 0-1000 chars
├── completed: bool = False          # (existing) Completion status
├── created_at: datetime             # (existing) Creation timestamp
├── priority: Priority = MEDIUM      # (NEW) Task priority level
├── tags: list[str] = []             # (NEW) Category tags, normalized
└── due_date: Optional[date] = None  # (NEW) Optional deadline
```

**New validation rules** (in `__post_init__`):
- `priority` must be a valid Priority enum value
- `tags`: each tag max 30 chars, max 10 tags total, all lowercase/trimmed
- `due_date`: must be a `date` instance if provided

**New methods**:
- `add_tag(tag: str) -> None` — Add a normalized tag (no duplicates)
- `remove_tag(tag: str) -> None` — Remove a tag by name
- `due_date_status -> str` — Property returning OVERDUE/DUE_TODAY/UPCOMING/NO_DUE_DATE
- `priority_display -> str` — Property returning [H], [M], or [L]
- `tags_display -> str` — Property returning formatted tags (e.g., "[work] [home]")

**Updated methods**:
- `update()` — Add optional `priority`, `tags`, `due_date` parameters
- `__str__()` — Include priority indicator, tags, and due date in display

## Derived: DueDateStatus

**Not a stored field** — computed at display time.

```
Comparison Logic:
  if due_date is None     → "NO_DUE_DATE" (display: "")
  if due_date < today     → "OVERDUE"     (display: "⚠ OVERDUE")
  if due_date == today    → "DUE_TODAY"   (display: "📅 Due Today")
  if due_date > today     → "UPCOMING"    (display: "📅 YYYY-MM-DD")
```

## Relationships

```
Priority (enum) ──used-by──> Task.priority
Task.tags ──list-of──> str (normalized, lowercase)
Task.due_date ──optional──> datetime.date
```

## Migration from 001-console-todo

**Impact**: Backward-compatible. All new fields have defaults.

| Field | Default | Existing code impact |
|-------|---------|---------------------|
| priority | Priority.MEDIUM | None — existing tasks get medium priority |
| tags | [] (empty list) | None — existing tasks have no tags |
| due_date | None | None — existing tasks have no deadline |

**TaskStore changes**: The `add()` method must copy new fields when creating tasks. The `update()` method signature expands to accept new fields.
