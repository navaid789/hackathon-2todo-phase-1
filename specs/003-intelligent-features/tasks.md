# Tasks: Phase I Advanced - Intelligent Features

**Input**: Design documents from `/specs/003-intelligent-features/`
**Prerequisites**: plan.md (required), spec.md (required), research.md, data-model.md, contracts/

**Tests**: Included per Constitution Principle III (Test-First Development). Tests are written first and must FAIL before implementation.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2)
- Include exact file paths in descriptions

## Path Conventions

- **Single project**: `src/`, `tests/` at repository root

---

## Phase 1: Setup

**Purpose**: New module creation and shared infrastructure for intelligent features

- [x] T001 Create RecurrenceType enum and RecurrencePattern dataclass in src/models/recurrence.py with DAILY/WEEKLY/MONTHLY/CUSTOM values, interval field (1-365), display property, from_string() classmethod, and next_due_date(current_due: date) method with month-end overflow via calendar.monthrange()
- [x] T002 Create CompletionRecord dataclass in src/models/recurrence.py with recurrence_group_id, completed_at, original_due_date, original_due_time, task_title fields
- [x] T003 Create ToggleResult dataclass in src/models/recurrence.py with completed_task and next_task (Optional[Task]) fields
- [x] T004 [P] Add validate_recurrence() and validate_due_datetime() functions to src/lib/validators.py — validate_recurrence parses "daily"/"weekly"/"monthly"/"every N days"/empty/clear; validate_due_datetime parses "YYYY-MM-DD" and "YYYY-MM-DD HH:MM" formats, returns tuple[date|None, time|None]
- [x] T005 [P] Add unit tests for RecurrenceType, RecurrencePattern (values, display, from_string, next_due_date with month-end overflow, custom intervals, validation) in tests/unit/test_recurrence.py
- [x] T006 [P] Add unit tests for CompletionRecord and ToggleResult in tests/unit/test_recurrence.py
- [x] T007 [P] Add unit tests for validate_recurrence() and validate_due_datetime() in tests/unit/test_validators.py (daily/weekly/monthly/custom/empty/clear/invalid; date-only/date+time/clear/invalid time)

**Checkpoint**: Recurrence model and validators ready. All new unit tests pass.

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Enhance Task model, TaskStore, and TaskService with new fields — MUST complete before user story work

**CRITICAL**: No user story work can begin until this phase is complete

- [x] T008 Enhance Task dataclass in src/models/task.py: add due_time (Optional[time], default=None), recurrence (Optional[RecurrencePattern], default=None), recurrence_group_id (Optional[int], default=None) fields
- [x] T009 Add Task properties in src/models/task.py: is_recurring (bool), recurrence_display (str), due_datetime_display (str combining date+time)
- [x] T010 Enhance Task.due_date_status property in src/models/task.py to consider due_time for time-aware overdue comparison (task due at 14:00 today, current time 15:00 → OVERDUE)
- [x] T011 Update Task.update() in src/models/task.py to accept recurrence and due_time parameters (using Ellipsis sentinel for due_time)
- [x] T012 Update Task.__str__() in src/models/task.py to include recurrence indicator when present
- [x] T013 Update TaskStore in src/services/task_store.py: add _next_group_id counter, _completion_records dict[int, list[CompletionRecord]], add() copies recurrence/due_time/recurrence_group_id, assign group_id for recurring tasks
- [x] T014 Update TaskStore.update() in src/services/task_store.py to accept and apply recurrence, due_time parameters
- [x] T015 Add TaskStore.add_completion_record() and get_completion_records(group_id) methods in src/services/task_store.py
- [x] T016 Update TaskService.add_task() in src/services/task_service.py to accept recurrence and due_time parameters
- [x] T017 Update TaskService.update_task() in src/services/task_service.py to accept recurrence and due_time parameters, validate due_date exists when recurrence is set
- [x] T018 Update existing unit tests in tests/unit/test_task.py for new Task fields (due_time, recurrence, recurrence_group_id), defaults, properties, and updated __str__
- [x] T019 Update test fixtures in tests/conftest.py: add recurring_task fixture, populated_service_with_recurrence fixture (mix of recurring and one-time tasks with due times)
- [x] T020 Run full existing test suite to verify backward compatibility — all 208 existing tests must pass

**Checkpoint**: Enhanced Task model complete. TaskStore and TaskService accept new fields. All existing + new unit tests pass. Zero breaking changes.

---

## Phase 3: User Story 1 - Define Recurring Tasks (Priority: P1)

**Goal**: Users can assign recurrence patterns (daily/weekly/monthly/custom) when creating tasks and see recurrence indicators in the task list.

**Independent Test**: Create a task with recurrence "weekly", view tasks, confirm recurrence indicator "[R:Weekly]" appears. Create with "every 3 days", confirm "[R:Every 3 days]".

### Tests for User Story 1

- [x] T021 [P] [US1] Write integration tests for add task with recurrence in tests/integration/test_add_task.py (daily/weekly/monthly/custom input, default none, invalid recurrence, recurrence without due date prompts for date)
- [x] T022 [P] [US1] Write integration tests for view tasks with recurrence indicator in tests/integration/test_view_tasks.py (Recur column display, [R:Daily]/[R:Weekly] indicators)

### Implementation for User Story 1

- [x] T023 [US1] Update handle_add_task() in src/cli/handlers.py to prompt for recurrence after due date, enforce due date requirement for recurring tasks
- [x] T024 [US1] Update _display_task_table() in src/cli/handlers.py to add Recur column showing recurrence display
- [x] T025 [US1] Update handle_view_tasks() in src/cli/handlers.py to include recurrence indicator in table output
- [x] T026 [US1] Verify all US1 integration tests pass

**Checkpoint**: Recurrence definition fully functional. Users can set recurrence patterns and see indicators.

---

## Phase 4: User Story 2 - Auto-Reschedule on Completion (Priority: P1)

**Goal**: Completing a recurring task automatically creates the next occurrence with the correct due date.

**Independent Test**: Create a recurring weekly task due today, mark it complete, verify a new pending task appears with due date +7 days and same attributes.

### Tests for User Story 2

- [x] T027 [P] [US2] Write unit tests for auto-reschedule logic in tests/unit/test_task_service.py (daily +1 day, weekly +7 days, monthly with overflow Jan31→Feb28, custom +N days, overdue calculation from original date, non-recurring no reschedule)
- [x] T028 [P] [US2] Write integration tests for toggle complete with auto-reschedule in tests/integration/test_toggle_complete.py (recurring task creates next instance, confirmation message shows next date, non-recurring unchanged, toggle back to incomplete note)

### Implementation for User Story 2

- [x] T029 [US2] Update TaskService.toggle_complete() in src/services/task_service.py to return ToggleResult, auto-create next task when completing a recurring task, record CompletionRecord
- [x] T030 [US2] Implement next due date calculation in TaskService using RecurrencePattern.next_due_date() — handle daily/weekly/monthly/custom, advance past today if overdue
- [x] T031 [US2] Update handle_toggle_complete() in src/cli/handlers.py to handle ToggleResult, display next occurrence message for recurring tasks
- [x] T032 [US2] Verify all US2 tests pass, verify non-recurring toggle behavior unchanged

**Checkpoint**: Auto-rescheduling fully functional. Completing recurring tasks auto-creates the next instance.

---

## Phase 5: User Story 3 - Manage Recurrence on Existing Tasks (Priority: P2)

**Goal**: Users can add, modify, or remove recurrence from existing tasks via the update flow.

**Independent Test**: Create a one-time task with due date, update to add weekly recurrence, verify indicator shows. Update to clear recurrence, verify indicator removed.

### Tests for User Story 3

- [x] T033 [P] [US3] Write integration tests for update task recurrence in tests/integration/test_update_task.py (add recurrence to one-time task, change recurrence pattern, clear recurrence, recurrence without due date error)

### Implementation for User Story 3

- [x] T034 [US3] Update handle_update_task() in src/cli/handlers.py to show current recurrence and prompt for new recurrence (daily/weekly/monthly/every N days/clear/keep)
- [x] T035 [US3] Add validation in handle_update_task() that due date must exist when adding recurrence, prompt user to set due date if missing
- [x] T036 [US3] Verify all US3 integration tests pass

**Checkpoint**: Recurrence management fully functional. Users can add, modify, and remove recurrence.

---

## Phase 6: User Story 4 - Enhanced Due Dates with Time (Priority: P2)

**Goal**: Users can set specific times on due dates and see time-aware overdue indicators.

**Independent Test**: Create a task with "2026-02-15 14:30", view tasks, confirm time displays. Create task due at past time today, verify OVERDUE.

### Tests for User Story 4

- [x] T037 [P] [US4] Write integration tests for add task with due time in tests/integration/test_add_task.py (date+time input, date-only backward compat, invalid time format)
- [x] T038 [P] [US4] Write integration tests for view tasks with due time in tests/integration/test_view_tasks.py (time display, time-aware overdue, "Due Today HH:MM")
- [x] T039 [P] [US4] Write integration tests for update task due time in tests/integration/test_update_task.py (set time, clear time, change time)

### Implementation for User Story 4

- [x] T040 [US4] Update handle_add_task() in src/cli/handlers.py to use validate_due_datetime() for parsing date+time input
- [x] T041 [US4] Update handle_update_task() in src/cli/handlers.py to display and accept due date+time format
- [x] T042 [US4] Update _display_task_table() in src/cli/handlers.py to show time in Due Date column when present
- [x] T043 [US4] Verify all US4 tests pass, verify backward compatibility with date-only tasks

**Checkpoint**: Due date+time fully functional. Time-aware overdue detection works.

---

## Phase 7: User Story 5 - Console Reminders (Priority: P3)

**Goal**: Reminder banners display on the main menu showing overdue and upcoming tasks.

**Independent Test**: Create a task due within 24 hours, return to menu, verify reminder banner appears. Create overdue task, verify alert.

### Tests for User Story 5

- [x] T044 [P] [US5] Write unit tests for reminder service in tests/unit/test_reminder_service.py (get_overdue tasks, get_upcoming within 24h, get_urgent within 1h, no tasks returns empty, mixed overdue+upcoming)
- [x] T045 [P] [US5] Write integration tests for reminder display in tests/integration/test_reminders.py (overdue alert banner, upcoming reminder banner, no reminders clean display, overdue before upcoming order)

### Implementation for User Story 5

- [x] T046 [US5] Create ReminderService in src/services/reminder_service.py with get_overdue_tasks(), get_upcoming_tasks(hours=24), get_urgent_tasks(minutes=60) methods
- [x] T047 [US5] Create display_reminders() in src/cli/reminders.py to format overdue alerts and upcoming reminder banners for console output
- [x] T048 [US5] Update run_menu() in src/cli/menu.py to call display_reminders() before display_menu() on each loop iteration
- [x] T049 [US5] Verify all US5 tests pass, verify clean display when no reminders

**Checkpoint**: Console reminders fully functional. Overdue alerts and upcoming reminders show on menu.

---

## Phase 8: User Story 6 - View Recurring Task History (Priority: P3)

**Goal**: Users can view completion history for recurring tasks showing dates and past due dates.

**Independent Test**: Create a recurring task, complete it twice, view history showing 2 completion entries with dates.

### Tests for User Story 6

- [x] T050 [P] [US6] Write unit tests for get_task_history() in tests/unit/test_task_service.py (history with completions, no completions, non-recurring task returns empty)
- [x] T051 [P] [US6] Write integration tests for view task history flow in tests/integration/test_task_history.py (history display, no history message, non-recurring task message, multiple completions)

### Implementation for User Story 6

- [x] T052 [US6] Add get_task_history(task_id) method to TaskService in src/services/task_service.py — returns list[CompletionRecord] by recurrence_group_id
- [x] T053 [US6] Add handle_task_history() function to src/cli/handlers.py (prompt for task ID, display history table, handle non-recurring and no-history cases)
- [x] T054 [US6] Add "View Task History" option (9) to menu in src/cli/menu.py, move Exit to option 10, wire handler
- [x] T055 [US6] Verify all US6 tests pass

**Checkpoint**: Task history fully functional. Users can view recurring task completion history.

---

## Phase 9: Polish & Cross-Cutting Concerns

**Purpose**: Final menu update, display enhancements, full integration validation

- [x] T056 Update src/models/__init__.py exports to include RecurrenceType, RecurrencePattern, CompletionRecord, ToggleResult
- [x] T057 Update src/services/__init__.py exports to include ReminderService if needed
- [x] T058 Update src/cli/menu.py display_menu() to show 10 options (1-9 + 10=Exit) with consistent formatting
- [x] T059 Run full test suite (all unit + integration) and verify all tests pass (target: ~300+ tests)
- [x] T060 Manual smoke test: run the application end-to-end following quickstart.md scenarios
- [x] T061 Validate all 32 functional requirements from spec.md are covered by tests
- [x] T062 Verify all 208 existing tests pass unchanged (SC-008 backward compatibility)

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies — can start immediately
- **Foundational (Phase 2)**: Depends on Phase 1 (RecurrencePattern + validators)
- **User Stories (Phases 3-8)**: All depend on Phase 2 (enhanced Task model)
  - US1 (Define Recurring) + US2 (Auto-Reschedule): Core P1 features, implement sequentially (US2 depends on US1's recurrence indicator work)
  - US3 (Manage Recurrence): Depends on US1 (recurrence model in place)
  - US4 (Due Time): Independent of US1-3 (only needs Phase 2 due_time field)
  - US5 (Reminders): Best after US4 (uses due_time for urgent reminders) but technically only needs Phase 2
  - US6 (History): Depends on US2 (auto-reschedule creates CompletionRecords)
- **Polish (Phase 9)**: Depends on all user stories complete

### User Story Dependencies

- **US1 (Define Recurring - P1)**: Phase 2 only — fully independent
- **US2 (Auto-Reschedule - P1)**: Phase 2 + US1 display work — core rescheduling logic
- **US3 (Manage Recurrence - P2)**: Phase 2 + US1 model — extends update flow
- **US4 (Due Time - P2)**: Phase 2 only — fully independent of recurrence stories
- **US5 (Reminders - P3)**: Phase 2, best after US4 — uses due_time for urgent reminders
- **US6 (History - P3)**: Phase 2 + US2 — needs CompletionRecords from auto-reschedule

### Within Each User Story

- Tests MUST be written and FAIL before implementation
- Handlers depend on service methods
- Service methods depend on model fields (completed in Phase 2)
- Menu wiring depends on handler implementation

### Parallel Opportunities

- T004, T005, T006, T007 can run in parallel (different files)
- T021, T022 can run in parallel (different test files)
- T027, T028 can run in parallel (different test files)
- T037, T038, T039 can run in parallel (different test files)
- T044, T045 can run in parallel (different test files)
- T050, T051 can run in parallel (different test files)
- US4 (Due Time) can proceed in parallel with US1-US3 (different concern)

---

## Implementation Strategy

### MVP First (US1 + US2 Only)

1. Complete Phase 1: Setup (RecurrencePattern + validators)
2. Complete Phase 2: Foundational (enhanced Task model)
3. Complete Phase 3: US1 — Define recurring tasks
4. Complete Phase 4: US2 — Auto-reschedule on completion
5. **STOP and VALIDATE**: Test US1 + US2 independently

### Incremental Delivery

1. Phase 1 + 2 → Foundation ready
2. Add US1 (Define Recurring) → Test → Demo (tasks have recurrence patterns!)
3. Add US2 (Auto-Reschedule) → Test → Demo (completing recurring tasks auto-creates next!)
4. Add US3 (Manage Recurrence) → Test → Demo (update recurrence on existing tasks!)
5. Add US4 (Due Time) → Test → Demo (tasks have time-level precision!)
6. Add US5 (Reminders) → Test → Demo (menu shows overdue alerts!)
7. Add US6 (History) → Test → Demo (view recurring task completions!)
8. Polish → Full integration validation

---

## Summary

| Metric | Count |
|--------|-------|
| Total tasks | 62 |
| Phase 1 (Setup) | 7 |
| Phase 2 (Foundational) | 13 |
| Phase 3 (US1 - Define Recurring) | 6 |
| Phase 4 (US2 - Auto-Reschedule) | 6 |
| Phase 5 (US3 - Manage Recurrence) | 4 |
| Phase 6 (US4 - Due Time) | 7 |
| Phase 7 (US5 - Reminders) | 6 |
| Phase 8 (US6 - History) | 6 |
| Phase 9 (Polish) | 7 |
| Parallelizable tasks | 20 |

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability
- Each user story should be independently completable and testable
- Constitution III mandates test-first: write tests, verify they fail, then implement
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
- Existing 208 tests must continue passing (SC-008)
