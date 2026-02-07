# Feature Specification: Phase I Intermediate - Task Organization

**Feature Branch**: `002-task-organization`
**Created**: 2026-02-07
**Status**: Draft
**Input**: User description: "Phase I Intermediate Level (Organization & Usability): Add priorities, tags/categories, search, filter, and sort capabilities to console todo app"
**Depends On**: `001-console-todo` (Basic CRUD operations)

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Assign Priority to Tasks (Priority: P1)

As a user, I want to assign priority levels to my tasks so that I can focus on what's most important first.

**Why this priority**: Priority levels are fundamental to task management. Users need to distinguish urgent tasks from less critical ones to work effectively.

**Independent Test**: Can be fully tested by creating a task with a priority, viewing tasks grouped/marked by priority, and updating priority levels.

**Acceptance Scenarios**:

1. **Given** I am adding a new task, **When** I provide a title and select priority "high", **Then** the task is created with high priority and displays a priority indicator.

2. **Given** I have an existing task with priority "low", **When** I update it to priority "high", **Then** the task priority changes and the display reflects the new level.

3. **Given** I am adding a new task, **When** I skip the priority prompt (press Enter), **Then** the task is created with default priority "medium".

4. **Given** I am viewing my tasks, **When** I look at the task list, **Then** each task shows its priority level with a visual indicator (e.g., [H], [M], [L] or colored markers).

---

### User Story 2 - Categorize Tasks with Tags (Priority: P1)

As a user, I want to add tags/categories to my tasks so that I can organize them by context (work, home, errands, etc.).

**Why this priority**: Tags enable flexible organization beyond a flat list, essential for users managing tasks across different life areas.

**Independent Test**: Can be fully tested by creating tasks with tags, viewing tasks filtered by tag, and managing tags on existing tasks.

**Acceptance Scenarios**:

1. **Given** I am adding a new task, **When** I provide title "Finish report" with tag "work", **Then** the task is created with the "work" tag attached.

2. **Given** I am adding a new task, **When** I provide multiple tags "work, urgent", **Then** the task is created with both tags attached.

3. **Given** I have a task without tags, **When** I update it to add tag "home", **Then** the tag is added and displays when viewing the task.

4. **Given** I have a task with tag "work", **When** I remove the tag, **Then** the task no longer shows that tag.

5. **Given** I am viewing my tasks, **When** I look at the task list, **Then** each task shows its tags in a readable format (e.g., [work] [urgent]).

---

### User Story 3 - Add Due Dates to Tasks (Priority: P2)

As a user, I want to set due dates on my tasks so that I know when they need to be completed.

**Why this priority**: Due dates are important for time management but secondary to priority/tags which provide immediate organizational value.

**Independent Test**: Can be fully tested by creating tasks with due dates, viewing overdue indicators, and updating due dates.

**Acceptance Scenarios**:

1. **Given** I am adding a new task, **When** I provide a due date "2026-02-15", **Then** the task is created with that due date displayed.

2. **Given** I have a task with due date in the past, **When** I view tasks, **Then** the overdue task is visually highlighted (e.g., marked as OVERDUE).

3. **Given** I have a task with due date today, **When** I view tasks, **Then** the task shows as "Due Today".

4. **Given** I am adding a task, **When** I skip the due date prompt, **Then** the task is created without a due date (no deadline).

5. **Given** I enter an invalid date format, **When** I try to set the due date, **Then** I see an error message with the expected format (YYYY-MM-DD).

---

### User Story 4 - Search Tasks by Keyword (Priority: P2)

As a user, I want to search my tasks by keyword so that I can quickly find specific items.

**Why this priority**: Search becomes essential as task lists grow, enabling quick access without scrolling through all tasks.

**Independent Test**: Can be fully tested by adding several tasks, searching for a keyword, and verifying matching results.

**Acceptance Scenarios**:

1. **Given** I have tasks "Buy groceries", "Buy birthday gift", "Call mom", **When** I search for "buy", **Then** I see only "Buy groceries" and "Buy birthday gift" (case-insensitive).

2. **Given** I have tasks with descriptions containing "urgent meeting", **When** I search for "meeting", **Then** tasks matching in title OR description are returned.

3. **Given** I search for "xyz123" which matches no tasks, **When** the search completes, **Then** I see a message "No tasks found matching 'xyz123'".

4. **Given** I enter an empty search term, **When** I submit the search, **Then** I see an error asking for a search term.

---

### User Story 5 - Filter Tasks by Criteria (Priority: P2)

As a user, I want to filter my task list by status, priority, tag, or due date so that I can focus on relevant subsets.

**Why this priority**: Filtering complements search by allowing structured views of tasks based on attributes.

**Independent Test**: Can be fully tested by creating tasks with various attributes and applying different filters.

**Acceptance Scenarios**:

1. **Given** I have completed and incomplete tasks, **When** I filter by status "incomplete", **Then** I see only incomplete tasks.

2. **Given** I have tasks with different priorities, **When** I filter by priority "high", **Then** I see only high-priority tasks.

3. **Given** I have tasks with various tags, **When** I filter by tag "work", **Then** I see only tasks tagged "work".

4. **Given** I have tasks with due dates, **When** I filter by "overdue", **Then** I see only tasks past their due date.

5. **Given** I apply a filter that matches no tasks, **When** the filter completes, **Then** I see a message "No tasks match the current filter".

6. **Given** I have an active filter, **When** I choose "clear filter", **Then** I see all tasks again.

---

### User Story 6 - Sort Tasks (Priority: P3)

As a user, I want to sort my task list by different criteria so that I can view them in the order that helps me most.

**Why this priority**: Sorting enhances usability but users can work effectively without it; priority and filtering provide more immediate value.

**Independent Test**: Can be fully tested by creating tasks with various attributes and applying sort options.

**Acceptance Scenarios**:

1. **Given** I have tasks with different due dates, **When** I sort by "due date ascending", **Then** tasks appear with earliest due date first (tasks without due dates at the end).

2. **Given** I have tasks with different priorities, **When** I sort by "priority descending", **Then** high-priority tasks appear first, then medium, then low.

3. **Given** I have tasks with various titles, **When** I sort by "title alphabetically", **Then** tasks appear in A-Z order.

4. **Given** I have tasks with various creation dates, **When** I sort by "created date", **Then** tasks appear in chronological order (oldest or newest first based on selection).

5. **Given** I apply a sort order, **When** I choose "reset sort", **Then** tasks return to default order (by ID/creation order).

---

### Edge Cases

- What happens when searching with special characters (e.g., "@", "#")? System should treat them as literal characters in search.
- What happens when a tag name contains spaces? System should trim whitespace and treat "work project" as a single tag.
- What happens when due date is set to a past date during creation? System should accept it but mark as overdue immediately.
- How does the system handle very long tag names (over 30 characters)? System should enforce a maximum tag length.
- What happens when combining filter and sort? System should apply filter first, then sort the filtered results.
- What happens when a user tries to filter by a tag that doesn't exist? System should show "No tasks with tag 'xyz'" message.

## Requirements *(mandatory)*

### Functional Requirements

**Priority Management**:
- **FR-001**: System MUST allow users to assign priority (high, medium, low) when creating a task.
- **FR-002**: System MUST default to "medium" priority if none specified.
- **FR-003**: System MUST allow users to update task priority.
- **FR-004**: System MUST display priority indicator for each task in the list view.

**Tag/Category Management**:
- **FR-005**: System MUST allow users to add one or more tags to a task.
- **FR-006**: System MUST allow comma-separated tag input for multiple tags.
- **FR-007**: System MUST allow users to add or remove tags from existing tasks.
- **FR-008**: System MUST display all tags for each task in the list view.
- **FR-009**: System MUST enforce maximum tag length of 30 characters.
- **FR-010**: System MUST normalize tags by trimming whitespace and converting to lowercase.

**Due Date Management**:
- **FR-011**: System MUST allow users to set an optional due date when creating a task.
- **FR-012**: System MUST accept due dates in YYYY-MM-DD format.
- **FR-013**: System MUST validate date format and show error for invalid dates.
- **FR-014**: System MUST display due date with status indicator (overdue, due today, upcoming).
- **FR-015**: System MUST allow users to update or clear due dates on existing tasks.

**Search Functionality**:
- **FR-016**: System MUST provide a search option in the main menu.
- **FR-017**: System MUST search both task title and description (case-insensitive).
- **FR-018**: System MUST display matching tasks with search term highlighted or noted.
- **FR-019**: System MUST show "no results" message when search finds no matches.

**Filter Functionality**:
- **FR-020**: System MUST provide filter options: by status, by priority, by tag, by due date status.
- **FR-021**: System MUST allow filtering by completion status (complete/incomplete/all).
- **FR-022**: System MUST allow filtering by priority level.
- **FR-023**: System MUST allow filtering by specific tag.
- **FR-024**: System MUST allow filtering by due date status (overdue, due today, upcoming, no due date).
- **FR-025**: System MUST provide option to clear active filters.

**Sort Functionality**:
- **FR-026**: System MUST provide sort options: by due date, by priority, by title, by creation date.
- **FR-027**: System MUST support ascending and descending sort order.
- **FR-028**: System MUST handle null values in sorting (e.g., tasks without due dates).
- **FR-029**: System MUST provide option to reset to default sort order.

**Menu Integration**:
- **FR-030**: System MUST add new menu options for Search, Filter, and Sort.
- **FR-031**: System MUST update Add Task flow to include priority, tags, and due date prompts.
- **FR-032**: System MUST update Update Task flow to allow modifying priority, tags, and due date.
- **FR-033**: System MUST update View Tasks to show all new fields (priority, tags, due date).

### Key Entities

- **Task** (enhanced): Extends existing Task entity with:
  - **Priority**: Enumeration (high, medium, low) - default: medium
  - **Tags**: List of strings (0 or more) - each tag max 30 chars, lowercase, trimmed
  - **Due Date**: Optional date (YYYY-MM-DD format) - can be null

- **Priority**: Enumeration representing task urgency
  - Values: HIGH, MEDIUM, LOW
  - Display format: [H], [M], [L] or full words

- **DueDateStatus**: Derived status for display purposes
  - Values: OVERDUE, DUE_TODAY, UPCOMING, NO_DUE_DATE
  - Calculated based on current date comparison

### Assumptions

- This feature builds on the existing 001-console-todo implementation
- All existing CRUD functionality remains unchanged
- In-memory storage continues (no persistence between sessions)
- Single-user application (no multi-user considerations)
- Date comparisons use local system date
- Tags are case-insensitive (stored lowercase)
- Maximum of 10 tags per task to prevent abuse
- Default sort order remains by task ID (creation order)

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Users can assign priority to a task in under 5 seconds during task creation.
- **SC-002**: Users can add up to 3 tags to a task in under 15 seconds during task creation.
- **SC-003**: Users can set a due date in under 10 seconds during task creation.
- **SC-004**: Users can find a specific task via search in under 10 seconds (for lists up to 50 tasks).
- **SC-005**: Users can filter tasks by any single criterion in under 5 seconds.
- **SC-006**: Users can change sort order in under 5 seconds.
- **SC-007**: Task list view clearly displays priority, tags, and due date for each task.
- **SC-008**: Overdue tasks are immediately identifiable without reading the due date.
- **SC-009**: 90% of users can successfully use search, filter, or sort without external instructions.
- **SC-010**: All new menu options are accessible from the enhanced main menu.
