# Tasks: Phase I - Console Todo App

**Input**: Design documents from `/specs/001-console-todo/`
**Prerequisites**: plan.md (required), spec.md (required), research.md, data-model.md, contracts/cli-interface.md

**Tests**: Tests are included per Constitution Principle III (Test-First Development).

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

- **Single project**: `src/`, `tests/` at repository root

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and basic structure

- [x] T001 Create project directory structure per plan.md in src/
- [x] T002 Initialize UV Python project with pyproject.toml (Python 3.13+, pytest)
- [x] T003 [P] Create src/__init__.py with package metadata
- [x] T004 [P] Create src/models/__init__.py
- [x] T005 [P] Create src/services/__init__.py
- [x] T006 [P] Create src/cli/__init__.py
- [x] T007 [P] Create src/lib/__init__.py
- [x] T008 [P] Create tests/__init__.py and tests/conftest.py with shared fixtures
- [x] T009 [P] Create tests/unit/__init__.py
- [x] T010 [P] Create tests/integration/__init__.py

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**CRITICAL**: No user story work can begin until this phase is complete

- [x] T011 Create Task dataclass model in src/models/task.py with id, title, description, completed, created_at fields
- [x] T012 Create TaskNotFoundError and ValidationError exceptions in src/lib/exceptions.py
- [x] T013 Create input validators in src/lib/validators.py (validate_title, validate_description, validate_id)
- [x] T014 Create TaskStore class in src/services/task_store.py with add, get, get_all, update, delete methods
- [x] T015 Create TaskService class in src/services/task_service.py wrapping TaskStore with validation
- [x] T016 [P] Create unit tests for Task model in tests/unit/test_task.py
- [x] T017 [P] Create unit tests for validators in tests/unit/test_validators.py
- [x] T018 Create unit tests for TaskService in tests/unit/test_task_service.py

**Checkpoint**: Foundation ready - user story implementation can now begin

---

## Phase 3: User Story 1 & 2 - Add Task & View Tasks (Priority: P1)

**Goal**: Users can add tasks and view their task list - the core MVP loop

**Independent Test**: Run app, add task "Buy groceries", view tasks, verify task appears with ID and status

### Implementation for US1/US2

- [x] T019 [US1] Create add_task handler in src/cli/handlers.py (prompts for title/description, calls TaskService)
- [x] T020 [US2] Create view_tasks handler in src/cli/handlers.py (displays formatted task list)
- [x] T021 [US1] [US2] Create main menu display in src/cli/menu.py with options 1-6
- [x] T022 [US1] [US2] Create menu loop and dispatcher in src/cli/menu.py
- [x] T023 [US1] [US2] Create application entry point in src/main.py
- [x] T024 [P] [US1] Create integration test for add task flow in tests/integration/test_add_task.py
- [x] T025 [P] [US2] Create integration test for view tasks flow in tests/integration/test_view_tasks.py

**Checkpoint**: At this point, users can add tasks and view them - MVP complete!

---

## Phase 4: User Story 3 - Mark Task Complete (Priority: P2)

**Goal**: Users can toggle task completion status to track progress

**Independent Test**: Add a task, mark it complete, verify status changes to completed, toggle again to incomplete

### Implementation for US3

- [x] T026 [US3] Create toggle_complete handler in src/cli/handlers.py (prompts for ID, toggles status)
- [x] T027 [US3] Add toggle_complete method to TaskService in src/services/task_service.py
- [x] T028 [US3] Wire menu option 3 to toggle_complete handler in src/cli/menu.py
- [x] T029 [P] [US3] Create integration test for toggle complete flow in tests/integration/test_toggle_complete.py

**Checkpoint**: At this point, User Stories 1, 2, AND 3 should all work independently

---

## Phase 5: User Story 4 - Update Task (Priority: P3)

**Goal**: Users can edit task title and description to correct mistakes

**Independent Test**: Add a task, update its title, verify the change persists in view

### Implementation for US4

- [x] T030 [US4] Create update_task handler in src/cli/handlers.py (shows current values, prompts for new)
- [x] T031 [US4] Wire menu option 4 to update_task handler in src/cli/menu.py
- [x] T032 [P] [US4] Create integration test for update task flow in tests/integration/test_update_task.py

**Checkpoint**: At this point, User Stories 1-4 should all work independently

---

## Phase 6: User Story 5 - Delete Task (Priority: P3)

**Goal**: Users can remove tasks they no longer need

**Independent Test**: Add a task, delete it with confirmation, verify it no longer appears in view

### Implementation for US5

- [x] T033 [US5] Create delete_task handler in src/cli/handlers.py (prompts for ID, confirms, deletes)
- [x] T034 [US5] Wire menu option 5 to delete_task handler in src/cli/menu.py
- [x] T035 [P] [US5] Create integration test for delete task flow in tests/integration/test_delete_task.py

**Checkpoint**: All 5 user stories should now be fully functional

---

## Phase 7: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories

- [x] T036 Add graceful exit handler (menu option 6) and Ctrl+C handling in src/cli/menu.py
- [x] T037 Add input validation error messages per CLI contract in src/cli/handlers.py
- [x] T038 [P] Create README.md with setup instructions, usage examples, and project structure
- [x] T039 [P] Run all tests and verify 100% pass rate
- [x] T040 Validate application against quickstart.md scenarios

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **US1/US2 (Phase 3)**: Depends on Foundational - First MVP milestone
- **US3 (Phase 4)**: Depends on Foundational - Can run parallel with Phase 3
- **US4 (Phase 5)**: Depends on Foundational - Can run parallel with Phase 3-4
- **US5 (Phase 6)**: Depends on Foundational - Can run parallel with Phase 3-5
- **Polish (Phase 7)**: Depends on all user stories being complete

### User Story Dependencies

| Story | Depends On | Can Parallel With |
|-------|------------|-------------------|
| US1 (Add) | Phase 2 | US2, US3, US4, US5 |
| US2 (View) | Phase 2 | US1, US3, US4, US5 |
| US3 (Complete) | Phase 2 | US1, US2, US4, US5 |
| US4 (Update) | Phase 2 | US1, US2, US3, US5 |
| US5 (Delete) | Phase 2 | US1, US2, US3, US4 |

### Within Each User Story

1. Handler implementation first
2. Wire to menu
3. Integration tests (can parallel with handler)
4. Story complete before moving to next priority

### Parallel Opportunities

- T003-T010 (all __init__.py files) can run in parallel
- T016-T017 (unit tests) can run in parallel
- T024-T025 (US1/US2 integration tests) can run in parallel
- T029, T032, T035 (US3-5 integration tests) can run in parallel
- T038-T039 (documentation and test run) can run in parallel

---

## Parallel Example: Setup Phase

```bash
# Launch all init files together:
Task T003: "Create src/__init__.py"
Task T004: "Create src/models/__init__.py"
Task T005: "Create src/services/__init__.py"
Task T006: "Create src/cli/__init__.py"
Task T007: "Create src/lib/__init__.py"
```

---

## Implementation Strategy

### MVP First (US1 + US2 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational (CRITICAL - blocks all stories)
3. Complete Phase 3: US1/US2 (Add + View)
4. **STOP and VALIDATE**: Test add/view loop independently
5. Demo the MVP!

### Incremental Delivery

1. Setup + Foundational → Foundation ready
2. Add US1/US2 → Test independently → Demo (MVP!)
3. Add US3 → Test independently → Demo (completion tracking)
4. Add US4 → Test independently → Demo (editing)
5. Add US5 → Test independently → Demo (deletion)
6. Polish → Final validation → Submit

### Suggested Commit Points

- After T010: `chore: initialize project structure`
- After T018: `feat: add core Task model and TaskService`
- After T025: `feat(US1,US2): add and view tasks - MVP complete`
- After T029: `feat(US3): toggle task completion`
- After T032: `feat(US4): update task details`
- After T035: `feat(US5): delete tasks`
- After T040: `docs: add README and polish`

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability
- Each user story should be independently completable and testable
- Tests are included per Constitution III (Test-First Development)
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
