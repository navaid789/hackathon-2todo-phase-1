# Research: Phase I Advanced - Intelligent Features

**Feature**: 003-intelligent-features
**Date**: 2026-02-07
**Purpose**: Resolve technical unknowns and validate design decisions

## R1: Month-End Overflow for Monthly Recurrence

**Question**: How to handle "Jan 31 → next month" when February has only 28 days?

**Decision**: Use `calendar.monthrange(year, month)` to find the last day of the target month, then `min(original_day, last_day)`.

**Rationale**: Standard library's `calendar.monthrange()` returns `(weekday_of_first_day, number_of_days_in_month)`. This correctly handles leap years (Feb 29 in leap years, Feb 28 otherwise). No external dependencies needed.

**Algorithm**:
```
next_month = current_month + 1 (with year rollover)
_, max_day = calendar.monthrange(next_year, next_month)
next_day = min(original_day, max_day)
```

**Alternatives considered**:
- `dateutil.relativedelta`: Would simplify to `due_date + relativedelta(months=1)`, but requires external dependency (violates stdlib-only constraint)
- Manual day arithmetic: Error-prone, doesn't handle leap years well

## R2: Due Time Storage Strategy

**Question**: How to add time support without breaking existing `due_date: Optional[date]`?

**Decision**: Add `due_time: Optional[time] = None` as a separate field. Keep `due_date` as `date` type.

**Rationale**: This is purely additive — existing code reading `due_date` sees the same `date` object. The `due_date_status` property is enhanced to also check `due_time` when present. Validators accept both `YYYY-MM-DD` and `YYYY-MM-DD HH:MM` formats, returning a tuple or separate values.

**Alternatives considered**:
- Replace `due_date: Optional[date]` with `due_date: Optional[datetime]`: Would break all 208 existing tests and every code path that uses `.due_date`
- Store as string: Loses type safety, requires parsing everywhere

## R3: Recurrence Calculation: From Original Date or Current Date?

**Question**: When a recurring task is completed late (overdue), should the next due date calculate from the original due date or from today?

**Decision**: Calculate from the **original due date** to maintain schedule rhythm.

**Rationale**: If a weekly task is due Monday but completed Wednesday, the next occurrence should be next Monday (7 days from original), not next Wednesday (7 days from completion). This keeps recurring tasks on their intended schedule.

**Edge case**: If multiple recurrence periods have passed (e.g., weekly task is 3 weeks overdue), calculate from original due date + N intervals until the result is in the future. This prevents creating already-overdue tasks.

**Alternatives considered**:
- Calculate from completion date: Causes schedule drift (weekly becomes 8-9 days if completed late)
- Always use today + interval: Same drift issue

## R4: Recurrence Group ID Assignment

**Question**: When should recurrence_group_id be assigned?

**Decision**: Assign when a task is first created with recurrence. Auto-rescheduled tasks inherit the same group ID.

**Rationale**: Simple counter on TaskStore (`_next_group_id`). One-time tasks have `recurrence_group_id = None`. When a recurring task is completed and a new instance is created, the new task gets the same group ID, enabling history queries.

**Workflow**:
1. User creates recurring task → store assigns group_id=1
2. User completes task → store records CompletionRecord(group_id=1, ...) → creates new task with group_id=1
3. User queries history for current task → filter CompletionRecords by group_id=1

## R5: Validator Enhancement for Due DateTime

**Question**: How should `validate_due_date()` handle the new time format?

**Decision**: Create a new `validate_due_datetime()` that returns `tuple[date | None, time | None]`. The existing `validate_due_date()` remains for backward compatibility but internal callers use the new function.

**Input formats accepted**:
- Empty / "clear" → `(None, None)`
- `YYYY-MM-DD` → `(date, None)`
- `YYYY-MM-DD HH:MM` → `(date, time)`
- Invalid → `ValidationError`

**Rationale**: Single input field from user, parsed into separate date and time values. Clean separation of concerns.

## R6: Reminder Window Thresholds

**Question**: What time windows should trigger reminders?

**Decision**:
- **Overdue alert**: Any task with due_date < today, or due_date == today and due_time < now (when time is set)
- **Urgent reminder** (1 hour): Tasks due within 60 minutes (only when due_time is set)
- **Upcoming reminder** (24 hours): Tasks due within the next 24 hours (date-only tasks: due tomorrow or today)

**Rationale**: Three tiers of urgency provide useful context without noise. Date-only tasks get "due today/tomorrow" treatment. Time-aware tasks get precise hour-based reminders.

## R7: Auto-Reschedule Integration with Existing toggle_complete

**Question**: Where should auto-rescheduling logic live?

**Decision**: In `TaskService.toggle_complete()`. When toggling a recurring task to complete:
1. Record CompletionRecord
2. Calculate next due date
3. Create new task via `add_task()`
4. Return both the completed task and the new task (or a result object)

**Rationale**: The service layer is the right place for business logic. The handler (`handle_toggle_complete`) calls the service and receives the result, then formats output accordingly. The store layer stays simple — just CRUD.

**Change to return type**: `toggle_complete()` currently returns `Task`. For recurring tasks, it needs to also return the newly created task. Options:
- Return a `ToggleResult` dataclass with `completed_task` and `next_task: Optional[Task]`
- Return a tuple `(Task, Optional[Task])`

Decision: Return a `ToggleResult` dataclass for clarity.
