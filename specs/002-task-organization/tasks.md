# Tasks: Phase I Intermediate - Task Organization

**Input**: Design documents from `/specs/002-task-organization/`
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

**Purpose**: New module creation and shared infrastructure for intermediate features

- [x] T001 Create Priority enum module in src/models/priority.py with HIGH(weight=1), MEDIUM(weight=2), LOW(weight=3) values, display properties, and from_string() class method
- [x] T002 [P] Add validate_priority(), validate_tags(), validate_due_date() functions to src/lib/validators.py
- [x] T003 [P] Add unit tests for Priority enum in tests/unit/test_priority.py (values, weights, display, from_string parsing)
- [x] T004 [P] Add unit tests for new validators in tests/unit/test_validators.py (priority, tags, due_date validation)

**Checkpoint**: Priority enum and validators ready. All new unit tests pass.

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Enhance Task model and TaskStore with new fields — MUST complete before user story work

**CRITICAL**: No user story work can begin until this phase is complete

- [x] T005 Enhance Task dataclass in src/models/task.py: add priority (Priority, default=MEDIUM), tags (list[str], default=[]), due_date (Optional[date], default=None) fields with validation in __post_init__
- [x] T006 Add Task methods in src/models/task.py: add_tag(), remove_tag(), due_date_status property, priority_display property, tags_display property
- [x] T007 Update Task.update() in src/models/task.py to accept optional priority, tags, due_date parameters
- [x] T008 Update Task.__str__() in src/models/task.py to include priority indicator, tags, and due date in display
- [x] T009 Update TaskStore.add() in src/services/task_store.py to copy priority, tags, due_date when creating tasks
- [x] T010 Update TaskStore.update() in src/services/task_store.py to accept and apply priority, tags, due_date parameters
- [x] T011 Update TaskService.add_task() in src/services/task_service.py to accept priority, tags, due_date parameters with validation
- [x] T012 Update TaskService.update_task() in src/services/task_service.py to accept priority, tags, due_date parameters with validation
- [x] T013 Update existing unit tests in tests/unit/test_task.py for new Task fields, defaults, validation, and methods
- [x] T014 Update existing unit tests in tests/unit/test_task_service.py for enhanced add_task and update_task signatures
- [x] T015 Update test fixtures in tests/conftest.py: add fixtures with priority, tags, due_date (sample_task_with_priority, populated_service_with_metadata)
- [x] T016 Run full existing test suite to verify backward compatibility — all 97 existing tests must pass

**Checkpoint**: Enhanced Task model complete. TaskStore and TaskService accept new fields. All existing + new unit tests pass. Zero breaking changes.

---

## Phase 3: User Story 1 - Assign Priority to Tasks (Priority: P1)

**Goal**: Users can assign priority levels (high/medium/low) when creating and updating tasks, and see priority indicators in the task list.

**Independent Test**: Create a task with priority "high", view tasks, confirm [H] indicator appears. Update priority to "low", confirm change.

### Tests for User Story 1

- [x] T017 [P] [US1] Write integration tests for add task with priority in tests/integration/test_add_task.py (high/medium/low input, default medium, invalid priority)
- [x] T018 [P] [US1] Write integration tests for update task priority in tests/integration/test_update_task.py (change priority, keep existing)
- [x] T019 [P] [US1] Write integration tests for view tasks with priority in tests/integration/test_view_tasks.py (priority column display, [H]/[M]/[L] indicators)

### Implementation for User Story 1

- [x] T020 [US1] Update handle_add_task() in src/cli/handlers.py to prompt for priority with default "medium"
- [x] T021 [US1] Update handle_update_task() in src/cli/handlers.py to show current priority and prompt for new priority
- [x] T022 [US1] Update handle_view_tasks() in src/cli/handlers.py to display priority column with [H]/[M]/[L] indicators
- [x] T023 [US1] Verify all US1 integration tests pass

**Checkpoint**: Priority assignment fully functional. Users can set, update, and view priorities.

---

## Phase 4: User Story 2 - Categorize Tasks with Tags (Priority: P1)

**Goal**: Users can add tags/categories to tasks for flexible organization across contexts.

**Independent Test**: Create a task with tags "work, urgent", view tasks, confirm tags display. Add/remove tags via update.

### Tests for User Story 2

- [x] T024 [P] [US2] Write integration tests for add task with tags in tests/integration/test_add_task.py (single tag, multiple tags, skip tags, tag normalization)
- [x] T025 [P] [US2] Write integration tests for update task tags in tests/integration/test_update_task.py (add tags, remove tags)
- [x] T026 [P] [US2] Write integration tests for view tasks with tags in tests/integration/test_view_tasks.py (tag display formatting)

### Implementation for User Story 2

- [x] T027 [US2] Update handle_add_task() in src/cli/handlers.py to prompt for comma-separated tags
- [x] T028 [US2] Update handle_update_task() in src/cli/handlers.py to show current tags and allow add/remove operations
- [x] T029 [US2] Update handle_view_tasks() in src/cli/handlers.py to display tags column
- [x] T030 [US2] Verify all US2 integration tests pass

**Checkpoint**: Tag management fully functional. Users can add, view, and manage tags on tasks.

---

## Phase 5: User Story 3 - Add Due Dates to Tasks (Priority: P2)

**Goal**: Users can set due dates on tasks with visual indicators for overdue, due today, and upcoming.

**Independent Test**: Create tasks with various due dates (past, today, future), view tasks, confirm correct status indicators.

### Tests for User Story 3

- [x] T031 [P] [US3] Write integration tests for add task with due date in tests/integration/test_add_task.py (valid date, skip date, invalid format)
- [x] T032 [P] [US3] Write integration tests for update task due date in tests/integration/test_update_task.py (set date, clear date)
- [x] T033 [P] [US3] Write integration tests for view tasks with due dates in tests/integration/test_view_tasks.py (overdue indicator, due today, upcoming display)

### Implementation for User Story 3

- [x] T034 [US3] Update handle_add_task() in src/cli/handlers.py to prompt for due date in YYYY-MM-DD format
- [x] T035 [US3] Update handle_update_task() in src/cli/handlers.py to show current due date and allow update/clear
- [x] T036 [US3] Update handle_view_tasks() in src/cli/handlers.py to display due date column with status indicators (OVERDUE, Due Today, date)
- [x] T037 [US3] Verify all US3 integration tests pass

**Checkpoint**: Due date management fully functional. Overdue tasks are visually highlighted.

---

## Phase 6: User Story 4 - Search Tasks by Keyword (Priority: P2)

**Goal**: Users can search tasks by keyword across title and description with case-insensitive matching.

**Independent Test**: Add several tasks, search for a keyword, verify correct matches are returned.

### Tests for User Story 4

- [x] T038 [P] [US4] Write unit tests for search_tasks() method in tests/unit/test_task_service.py (keyword match in title, description, case-insensitive, no results)
- [x] T039 [P] [US4] Write integration tests for search flow in tests/integration/test_search.py (search prompt, results display, no matches message, empty search error)

### Implementation for User Story 4

- [x] T040 [US4] Add search_tasks(keyword: str) method to TaskService in src/services/task_service.py (case-insensitive search across title and description)
- [x] T041 [US4] Add handle_search_tasks() function to src/cli/handlers.py (search prompt, results display, no-match message)
- [x] T042 [US4] Add Search option (6) to menu in src/cli/menu.py and wire to handler
- [x] T043 [US4] Verify all US4 tests pass

**Checkpoint**: Search fully functional. Users can find tasks by keyword from the main menu.

---

## Phase 7: User Story 5 - Filter Tasks by Criteria (Priority: P2)

**Goal**: Users can filter tasks by status, priority, tag, or due date status.

**Independent Test**: Create tasks with various attributes, apply each filter type, verify correct subset returned.

### Tests for User Story 5

- [x] T044 [P] [US5] Write unit tests for filter_tasks() method in tests/unit/test_task_service.py (filter by status, priority, tag, due date status, no matches, clear filter)
- [x] T045 [P] [US5] Write integration tests for filter flow in tests/integration/test_filter.py (filter submenu, each filter type, no-match message, clear filter)

### Implementation for User Story 5

- [x] T046 [US5] Add filter_tasks() method to TaskService in src/services/task_service.py (accept optional status, priority, tag, due_date_status params)
- [x] T047 [US5] Add handle_filter_tasks() function to src/cli/handlers.py (filter submenu, apply filter, display results, clear filter option)
- [x] T048 [US5] Add Filter option (7) to menu in src/cli/menu.py and wire to handler
- [x] T049 [US5] Verify all US5 tests pass

**Checkpoint**: Filtering fully functional. Users can narrow task view by any attribute.

---

## Phase 8: User Story 6 - Sort Tasks (Priority: P3)

**Goal**: Users can sort tasks by due date, priority, title, or creation date in ascending or descending order.

**Independent Test**: Create tasks with varied attributes, apply each sort criterion, verify correct ordering.

### Tests for User Story 6

- [x] T050 [P] [US6] Write unit tests for sort_tasks() method in tests/unit/test_task_service.py (sort by due date, priority, title, created date; ascending/descending; null handling)
- [x] T051 [P] [US6] Write integration tests for sort flow in tests/integration/test_sort.py (sort submenu, each sort option, order selection, reset to default)

### Implementation for User Story 6

- [x] T052 [US6] Add sort_tasks() method to TaskService in src/services/task_service.py (sort key enum/string, ascending/descending, null-value handling)
- [x] T053 [US6] Add handle_sort_tasks() function to src/cli/handlers.py (sort submenu, order selection, display sorted results, reset option)
- [x] T054 [US6] Add Sort option (8) to menu in src/cli/menu.py and wire to handler
- [x] T055 [US6] Verify all US6 tests pass

**Checkpoint**: Sorting fully functional. Users can reorder tasks by any criterion.

---

## Phase 9: Polish & Cross-Cutting Concerns

**Purpose**: Final menu update, display enhancements, full integration validation

- [x] T056 Update display_menu() in src/cli/menu.py: expand to 9 options (1-5 existing, 6=Search, 7=Filter, 8=Sort, 9=Exit), update choice range
- [x] T057 Update run_menu() in src/cli/menu.py: wire choices 6-9 to new handlers, update Exit to option 9
- [x] T058 Widen task display table in handle_view_tasks() in src/cli/handlers.py to accommodate priority, tags, and due date columns per contracts/cli-interface.md
- [x] T059 Update models/__init__.py and services/__init__.py exports to include new Priority enum and methods
- [x] T060 Run full test suite (all unit + integration) and verify all tests pass
- [x] T061 Manual smoke test: run the application end-to-end following quickstart.md scenarios
- [x] T062 Validate all 33 functional requirements from spec.md are covered by tests

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies — can start immediately
- **Foundational (Phase 2)**: Depends on Phase 1 (Priority enum + validators)
- **User Stories (Phases 3-8)**: All depend on Phase 2 (enhanced Task model)
  - US1 (Priority) + US2 (Tags) + US3 (Due Dates): Can proceed in parallel after Phase 2
  - US4 (Search): Can proceed after Phase 2 (no dependency on US1-3)
  - US5 (Filter): Recommended after US1-3 (filters use priority/tags/dates), but technically only depends on Phase 2
  - US6 (Sort): Recommended after US1-3 (sorts use priority/dates), but technically only depends on Phase 2
- **Polish (Phase 9)**: Depends on all user stories complete

### User Story Dependencies

- **US1 (Priority - P1)**: Phase 2 only — fully independent
- **US2 (Tags - P1)**: Phase 2 only — fully independent
- **US3 (Due Dates - P2)**: Phase 2 only — fully independent
- **US4 (Search - P2)**: Phase 2 only — fully independent
- **US5 (Filter - P2)**: Phase 2 only — best after US1-3 for full filter coverage
- **US6 (Sort - P3)**: Phase 2 only — best after US1-3 for full sort coverage

### Within Each User Story

- Tests MUST be written and FAIL before implementation
- Handlers depend on service methods
- Service methods depend on model fields (completed in Phase 2)
- Menu wiring depends on handler implementation

### Parallel Opportunities

- T002, T003, T004 can run in parallel (different files)
- T017, T018, T019 can run in parallel (different test files)
- T024, T025, T026 can run in parallel (different test files)
- T031, T032, T033 can run in parallel (different test files)
- T038, T039 can run in parallel (different test files)
- T044, T045 can run in parallel (different test files)
- T050, T051 can run in parallel (different test files)
- US1, US2, US3 can all proceed in parallel after Phase 2
- US4 can proceed in parallel with US1-3

---

## Parallel Example: User Story 1 (Priority)

```bash
# Launch all tests for US1 together:
Task: "Integration tests for add task with priority in tests/integration/test_add_task.py"
Task: "Integration tests for update task priority in tests/integration/test_update_task.py"
Task: "Integration tests for view tasks with priority in tests/integration/test_view_tasks.py"

# Then implement handlers sequentially (same file):
Task: "Update handle_add_task() in src/cli/handlers.py"
Task: "Update handle_update_task() in src/cli/handlers.py"
Task: "Update handle_view_tasks() in src/cli/handlers.py"
```

---

## Implementation Strategy

### MVP First (US1 + US2 Only)

1. Complete Phase 1: Setup (Priority enum + validators)
2. Complete Phase 2: Foundational (enhanced Task model)
3. Complete Phase 3: US1 — Priority assignment
4. Complete Phase 4: US2 — Tag management
5. **STOP and VALIDATE**: Test US1 + US2 independently

### Incremental Delivery

1. Phase 1 + 2 → Foundation ready
2. Add US1 (Priority) → Test → Demo (tasks have priorities!)
3. Add US2 (Tags) → Test → Demo (tasks are categorized!)
4. Add US3 (Due Dates) → Test → Demo (tasks have deadlines!)
5. Add US4 (Search) → Test → Demo (find tasks fast!)
6. Add US5 (Filter) → Test → Demo (focus on what matters!)
7. Add US6 (Sort) → Test → Demo (tasks in preferred order!)
8. Polish → Full integration validation

---

## Summary

| Metric | Count |
|--------|-------|
| Total tasks | 62 |
| Phase 1 (Setup) | 4 |
| Phase 2 (Foundational) | 12 |
| Phase 3 (US1 - Priority) | 7 |
| Phase 4 (US2 - Tags) | 7 |
| Phase 5 (US3 - Due Dates) | 7 |
| Phase 6 (US4 - Search) | 6 |
| Phase 7 (US5 - Filter) | 6 |
| Phase 8 (US6 - Sort) | 6 |
| Phase 9 (Polish) | 7 |
| Parallelizable tasks | 22 |

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability
- Each user story should be independently completable and testable
- Constitution III mandates test-first: write tests, verify they fail, then implement
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
