# Feature Specification: Phase I Advanced - Intelligent Features

**Feature Branch**: `003-intelligent-features`
**Created**: 2026-02-07
**Status**: Draft
**Input**: User description: "Phase I Advanced Level (Intelligent Features): Recurring Tasks - Auto-reschedule repeating tasks (e.g., weekly meeting). Due Dates & Time Reminders - Set deadlines with date/time; console-based reminders."
**Depends On**: `002-task-organization` (Priorities, tags, due dates, search, filter, sort)

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Define Recurring Tasks (Priority: P1)

As a user, I want to mark a task as recurring with a repeat pattern so that it automatically creates a new instance when I complete the current one, saving me from manually re-creating repetitive tasks.

**Why this priority**: Recurring tasks are the core intelligence feature. Without them, users must manually recreate repetitive tasks every day/week/month, which is tedious and error-prone. This is the most impactful feature for daily task management.

**Independent Test**: Can be fully tested by creating a task with recurrence "weekly", completing it, and verifying a new task is auto-created with the next due date one week later.

**Acceptance Scenarios**:

1. **Given** I am adding a new task, **When** I set recurrence to "daily", **Then** the task is created with a recurrence indicator showing "Repeats: Daily".

2. **Given** I am adding a new task, **When** I set recurrence to "weekly", **Then** the task is created with recurrence "weekly" and the due date is required (prompted if not already set).

3. **Given** I am adding a new task, **When** I set recurrence to "monthly", **Then** the task is created with recurrence "monthly" and the due date is required.

4. **Given** I am adding a new task, **When** I set recurrence with a custom interval like "every 3 days", **Then** the task is created with a custom recurrence of 3 days.

5. **Given** I am adding a new task, **When** I skip the recurrence prompt (press Enter), **Then** the task is created as a one-time task with no recurrence.

6. **Given** I have a recurring task, **When** I view tasks, **Then** the task shows a recurrence indicator (e.g., "🔁 Daily" or "[R:Daily]") alongside other task details.

---

### User Story 2 - Auto-Reschedule on Completion (Priority: P1)

As a user, I want completing a recurring task to automatically generate the next occurrence so that my repeating responsibilities are always tracked without manual intervention.

**Why this priority**: This is the core value proposition of recurring tasks - the "intelligent" auto-rescheduling behavior. Without this, recurrence data is just decorative metadata.

**Independent Test**: Can be fully tested by creating a recurring weekly task due today, marking it complete, and verifying a new pending task appears with a due date 7 days from the original.

**Acceptance Scenarios**:

1. **Given** I have a daily recurring task due today, **When** I mark it complete, **Then** a new pending task is created with the same title, description, priority, tags, and recurrence pattern, with a due date set to tomorrow.

2. **Given** I have a weekly recurring task due 2026-02-07, **When** I mark it complete, **Then** a new task is created with due date 2026-02-14 (7 days later).

3. **Given** I have a monthly recurring task due 2026-01-31, **When** I mark it complete, **Then** a new task is created with due date 2026-02-28 (last day of next month when the day doesn't exist).

4. **Given** I have a custom recurring task set to "every 3 days" due 2026-02-07, **When** I mark it complete, **Then** a new task is created with due date 2026-02-10.

5. **Given** I have a recurring task that is overdue (past due date), **When** I mark it complete, **Then** the next occurrence is calculated from the original due date (not from today), to maintain the schedule rhythm.

6. **Given** I mark a recurring task complete, **When** the new task is created, **Then** I see a confirmation message like "Task completed! Next occurrence created (due: 2026-02-14)".

7. **Given** I have a one-time (non-recurring) task, **When** I mark it complete, **Then** no new task is created (existing behavior preserved).

---

### User Story 3 - Manage Recurrence on Existing Tasks (Priority: P2)

As a user, I want to add, modify, or remove recurrence from existing tasks so that I can adjust my recurring schedules as my routine changes.

**Why this priority**: Users' routines change. Being able to modify recurrence after creation is important for practical use but secondary to the core create-and-reschedule flow.

**Independent Test**: Can be fully tested by creating a one-time task, updating it to add weekly recurrence, verifying the recurrence shows, then removing the recurrence and verifying it's gone.

**Acceptance Scenarios**:

1. **Given** I have a one-time task with a due date, **When** I update it and set recurrence to "weekly", **Then** the task becomes recurring with weekly pattern.

2. **Given** I have a weekly recurring task, **When** I update the recurrence to "daily", **Then** the recurrence pattern changes to daily.

3. **Given** I have a recurring task, **When** I update and choose "clear" for recurrence, **Then** the task becomes a one-time task with no recurrence.

4. **Given** I have a one-time task without a due date, **When** I try to add recurrence, **Then** I am prompted to set a due date first (recurrence requires a due date).

---

### User Story 4 - Enhanced Due Dates with Time (Priority: P2)

As a user, I want to set specific times on my due dates so that I can track not just the day but the exact time something is due.

**Why this priority**: Time-level precision enhances due date functionality but the existing date-only system already provides significant value. This extends rather than replaces.

**Independent Test**: Can be fully tested by creating a task with due date+time "2026-02-15 14:30", viewing it, and confirming the time displays alongside the date.

**Acceptance Scenarios**:

1. **Given** I am adding a new task, **When** I enter due date as "2026-02-15 14:30", **Then** the task stores both date and time and displays "2026-02-15 14:30".

2. **Given** I am adding a new task, **When** I enter due date as "2026-02-15" (no time), **Then** the task stores the date without a specific time (backward compatible with existing behavior).

3. **Given** I have a task due at "2026-02-07 14:30" and the current time is 15:00 on that day, **When** I view tasks, **Then** the task shows as "OVERDUE" (past the due time).

4. **Given** I have a task due at "2026-02-07 16:00" and the current time is 14:00 on that day, **When** I view tasks, **Then** the task shows as "Due Today 16:00" (still upcoming today).

5. **Given** I am updating a task, **When** I enter a new due date with time, **Then** the time is stored and displayed alongside the date.

---

### User Story 5 - Console Reminders for Upcoming Tasks (Priority: P3)

As a user, I want to see reminder notifications in the console when I have tasks approaching their due date/time so that I don't miss deadlines.

**Why this priority**: Reminders add proactive intelligence but depend on the user actively running the app. They enhance awareness but are not core to task management functionality.

**Independent Test**: Can be fully tested by creating a task due within the reminder window, returning to the main menu, and verifying a reminder alert is displayed.

**Acceptance Scenarios**:

1. **Given** I have a task due within the next 24 hours, **When** I return to the main menu, **Then** I see a reminder banner listing upcoming tasks (e.g., "REMINDER: 2 tasks due soon").

2. **Given** I have a task due within the next 1 hour (if time is set), **When** I return to the main menu, **Then** I see an urgent reminder with the specific task title and time.

3. **Given** I have no tasks due within the reminder window, **When** I return to the main menu, **Then** no reminder banner is shown (clean menu display).

4. **Given** I have overdue tasks, **When** I return to the main menu, **Then** I see an overdue alert (e.g., "ALERT: 3 tasks are overdue!") displayed prominently.

5. **Given** I have both overdue and upcoming tasks, **When** I return to the main menu, **Then** overdue alerts are shown first, followed by upcoming reminders.

---

### User Story 6 - View Recurring Task History (Priority: P3)

As a user, I want to see completed instances of a recurring task so that I can track my consistency and see when I last completed a recurring responsibility.

**Why this priority**: Task history is a nice-to-have visibility feature. The core recurring task system works without it.

**Independent Test**: Can be fully tested by creating a recurring task, completing it twice (generating two history entries), and viewing the task's completion history.

**Acceptance Scenarios**:

1. **Given** I have a recurring task that has been completed 3 times, **When** I view its history, **Then** I see a list of completion dates for past instances.

2. **Given** I have a recurring task with no completions yet, **When** I view its history, **Then** I see a message "No completed instances yet".

3. **Given** I am viewing task details, **When** I choose to view recurrence history, **Then** I see entries showing date completed and the original due date for each past instance.

---

### Edge Cases

- What happens when a monthly recurring task is due on the 31st and the next month has only 28/30 days? System should use the last day of the next month (e.g., Jan 31 → Feb 28).
- What happens when a recurring task is deleted? The recurrence chain stops — no new instances are created. Completed history entries remain viewable.
- What happens when a user changes the due date on a recurring task? The next recurrence calculates from the new due date.
- What happens with "every N days" where N is 0 or negative? System should reject with an error message.
- What happens when entering an invalid time format? System should show an error with expected format (HH:MM in 24-hour).
- What happens when a recurring task has no due date and the user tries to complete it? System should prompt the user to set a due date first before rescheduling can occur, or complete it as a one-time task.
- What happens with very large recurrence intervals (e.g., every 9999 days)? System should accept but cap at a reasonable maximum (e.g., 365 days).

## Requirements *(mandatory)*

### Functional Requirements

**Recurrence Pattern Definition**:
- **FR-001**: System MUST allow users to set a recurrence pattern when creating a task (daily, weekly, monthly, or custom interval).
- **FR-002**: System MUST support custom recurrence intervals specified as "every N days" where N is 1-365.
- **FR-003**: System MUST require a due date when recurrence is set (prompt user if missing).
- **FR-004**: System MUST default to no recurrence (one-time task) when recurrence prompt is skipped.
- **FR-005**: System MUST display a recurrence indicator for recurring tasks in the task list view.

**Auto-Rescheduling**:
- **FR-006**: System MUST automatically create a new task instance when a recurring task is marked complete.
- **FR-007**: System MUST calculate the next due date based on the recurrence pattern and the original due date (not current date).
- **FR-008**: System MUST copy title, description, priority, tags, and recurrence pattern to the newly created task.
- **FR-009**: System MUST handle month-end overflow for monthly recurrence (e.g., Jan 31 → Feb 28).
- **FR-010**: System MUST display a confirmation message showing the next occurrence date after completing a recurring task.
- **FR-011**: System MUST NOT auto-reschedule when a non-recurring task is completed (preserve existing behavior).

**Recurrence Management**:
- **FR-012**: System MUST allow users to add recurrence to an existing task via the update flow.
- **FR-013**: System MUST allow users to modify the recurrence pattern on an existing task.
- **FR-014**: System MUST allow users to remove recurrence from a recurring task (making it one-time).
- **FR-015**: System MUST validate that a due date exists before allowing recurrence to be added.

**Enhanced Due Dates with Time**:
- **FR-016**: System MUST accept due dates in both "YYYY-MM-DD" (date only) and "YYYY-MM-DD HH:MM" (date and time) formats.
- **FR-017**: System MUST preserve backward compatibility with existing date-only due dates.
- **FR-018**: System MUST display time alongside date when a time component is set.
- **FR-019**: System MUST use time-aware comparison for overdue status when a time component is present.
- **FR-020**: System MUST validate time format (24-hour HH:MM, hours 00-23, minutes 00-59).

**Console Reminders**:
- **FR-021**: System MUST display a reminder banner on the main menu when tasks are due within 24 hours.
- **FR-022**: System MUST display an urgent reminder for tasks due within 1 hour (when time is set).
- **FR-023**: System MUST display an overdue alert for tasks past their due date/time.
- **FR-024**: System MUST show overdue alerts before upcoming reminders.
- **FR-025**: System MUST NOT show reminder banners when no tasks are due soon or overdue.

**Recurring Task History**:
- **FR-026**: System MUST track completion dates for recurring task instances.
- **FR-027**: System MUST allow users to view the completion history of a recurring task.
- **FR-028**: System MUST display history as a list of completion dates with corresponding original due dates.

**Menu Integration**:
- **FR-029**: System MUST update the Add Task flow to include a recurrence prompt.
- **FR-030**: System MUST update the Update Task flow to allow modifying recurrence settings.
- **FR-031**: System MUST update the View Tasks display to show recurrence indicators.
- **FR-032**: System MUST add a "View Task History" option accessible from the main menu or task detail.

### Key Entities

- **Task** (enhanced): Extends existing Task with:
  - **Recurrence Pattern**: Optional pattern defining repeat behavior (daily, weekly, monthly, custom N days)
  - **Due Time**: Optional time component extending the existing due date (HH:MM format)
  - **Recurrence Group ID**: Links recurring task instances together for history tracking
  - **Completion History**: Record of when past recurring instances were completed

- **RecurrencePattern**: Describes how a task repeats
  - Type: DAILY, WEEKLY, MONTHLY, CUSTOM
  - Interval: Number of days for CUSTOM type (1-365)
  - Display format: "Daily", "Weekly", "Monthly", "Every N days"

- **CompletionRecord**: Tracks a single completion event for history
  - Completion date/time
  - Original due date of the completed instance
  - Linked to a recurrence group

### Assumptions

- This feature builds on the existing 002-task-organization implementation
- All existing functionality (CRUD, priorities, tags, search, filter, sort) remains unchanged
- In-memory storage continues (completion history is lost between sessions)
- Single-user application (no multi-user considerations)
- Date/time comparisons use local system time
- Console reminders check on each menu display (no background threads or timers)
- Monthly recurrence means "same day next month" with end-of-month capping
- The recurrence interval maximum of 365 days is sufficient for practical use
- When a recurring task is deleted, no further instances are generated
- Time input uses 24-hour format for unambiguous entry

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Users can set up a recurring task in under 15 seconds during task creation.
- **SC-002**: Completing a recurring task generates the next instance within the same operation (no additional user steps).
- **SC-003**: Users can modify or remove recurrence from an existing task in under 10 seconds.
- **SC-004**: Due dates with time component display correctly with both date and time visible.
- **SC-005**: Overdue alerts appear immediately upon returning to the main menu when applicable.
- **SC-006**: Upcoming task reminders are visible without the user needing to navigate to a separate screen.
- **SC-007**: Recurring task history shows all past completions in chronological order.
- **SC-008**: All existing functionality (208 tests) continues to pass without modification.
- **SC-009**: 90% of users can set up a recurring task on their first attempt without external instructions.
- **SC-010**: Monthly recurrence correctly handles months with different day counts (28, 29, 30, 31).
