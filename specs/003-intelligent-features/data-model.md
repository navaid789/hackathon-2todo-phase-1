# Data Model: Phase I Advanced - Intelligent Features

**Feature**: 003-intelligent-features
**Date**: 2026-02-07

## Entities

### RecurrenceType (Enum)

Defines the type of recurrence pattern.

| Value | Description | Interval Meaning |
|-------|-------------|------------------|
| DAILY | Repeats every day | Fixed: 1 day |
| WEEKLY | Repeats every week | Fixed: 7 days |
| MONTHLY | Repeats every month | Same day next month (with overflow capping) |
| CUSTOM | Repeats every N days | User-defined: 1-365 days |

### RecurrencePattern (Dataclass)

Describes how a task repeats.

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| type | RecurrenceType | (required) | The recurrence type |
| interval | int | (derived) | Days between occurrences. DAILY=1, WEEKLY=7, MONTHLY=special, CUSTOM=user value |

**Methods**:
- `display` (property): Returns human-readable string ("Daily", "Weekly", "Monthly", "Every N days")
- `from_string(value: str)` (classmethod): Parses "daily", "weekly", "monthly", "every N days", "N" (shorthand for custom)
- `next_due_date(current_due: date) -> date`: Calculates the next occurrence date

**Validation**:
- CUSTOM interval must be 1-365
- DAILY/WEEKLY/MONTHLY ignore the interval field (it is auto-set)

### Task (Enhanced Dataclass)

Existing Task with new fields added.

| Field | Type | Default | Status |
|-------|------|---------|--------|
| id | int | (assigned) | Existing |
| title | str | (required) | Existing |
| description | Optional[str] | None | Existing |
| completed | bool | False | Existing |
| created_at | datetime | now() | Existing |
| priority | Priority | MEDIUM | Existing |
| tags | list[str] | [] | Existing |
| due_date | Optional[date] | None | Existing |
| **due_time** | **Optional[time]** | **None** | **NEW** |
| **recurrence** | **Optional[RecurrencePattern]** | **None** | **NEW** |
| **recurrence_group_id** | **Optional[int]** | **None** | **NEW** |

**New Properties**:
- `due_date_status` (enhanced): Now also considers `due_time` for overdue/upcoming determination
- `due_datetime_display`: Returns "YYYY-MM-DD HH:MM" when time is set, "YYYY-MM-DD" when only date
- `recurrence_display`: Returns recurrence pattern display string or "" if non-recurring
- `is_recurring` (property): Returns True if recurrence is not None

**New Methods**:
- `update()` (enhanced): Accepts `recurrence` and `due_time` parameters (using Ellipsis sentinel for due_time)

### CompletionRecord (Dataclass)

Tracks a single completion event for recurring task history.

| Field | Type | Description |
|-------|------|-------------|
| recurrence_group_id | int | Links to the recurring task group |
| completed_at | datetime | When the task was marked complete |
| original_due_date | date | The due date of the completed instance |
| original_due_time | Optional[time] | The due time of the completed instance (if set) |
| task_title | str | Snapshot of the task title at completion time |

### ToggleResult (Dataclass)

Return type for toggle_complete when auto-rescheduling.

| Field | Type | Description |
|-------|------|-------------|
| completed_task | Task | The task that was just completed |
| next_task | Optional[Task] | The newly created next occurrence (None for non-recurring) |

## Relationships

```
Task ──has─→ RecurrencePattern (optional, embedded)
Task ──has─→ recurrence_group_id (optional, links instances)
TaskStore ──stores─→ CompletionRecord[] (keyed by recurrence_group_id)
CompletionRecord ──references─→ recurrence_group_id
```

## State Transitions

### Task Completion (Recurring)

```
[Pending Recurring Task] ──toggle_complete()──→ [Completed Task]
                                                    │
                                                    ├── Record CompletionRecord
                                                    │
                                                    └── Create [New Pending Task]
                                                         (same group_id, next due date)
```

### Task Completion (Non-Recurring)

```
[Pending Task] ──toggle_complete()──→ [Completed Task]
                                     (no side effects - existing behavior)
```

### Recurrence Management

```
[One-Time Task] ──update(recurrence=weekly)──→ [Recurring Task]
                    (requires due_date)

[Recurring Task] ──update(recurrence=None)──→ [One-Time Task]
                    (recurrence_group_id preserved for history)
```
