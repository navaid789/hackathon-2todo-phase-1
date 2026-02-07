# CLI Interface Contract: Phase I Intermediate - Task Organization

**Feature**: `002-task-organization`
**Date**: 2026-02-07

## Main Menu (Enhanced)

```
╔══════════════════════════════════════╗
║          TODO APPLICATION            ║
╠══════════════════════════════════════╣
║  1. Add Task                         ║
║  2. View All Tasks                   ║
║  3. Mark Task Complete               ║
║  4. Update Task                      ║
║  5. Delete Task                      ║
║  6. Search Tasks                     ║
║  7. Filter Tasks                     ║
║  8. Sort Tasks                       ║
║  9. Exit                             ║
╚══════════════════════════════════════╝

Enter your choice (1-9):
```

## Add Task Flow (Enhanced)

```
--- Add New Task ---

Enter task title: Buy groceries
Enter description (press Enter to skip): Weekly shopping list
Priority (high/medium/low) [medium]: high
Tags (comma-separated, press Enter to skip): shopping, errands
Due date (YYYY-MM-DD, press Enter to skip): 2026-02-15

✓ Task created successfully! (ID: 1)
```

**Input validation**:
- Title: Required, 1-200 chars (existing)
- Description: Optional, 0-1000 chars (existing)
- Priority: Optional, accepts "high"/"h", "medium"/"m", "low"/"l" (case-insensitive). Default: medium
- Tags: Optional, comma-separated. Each tag: 1-30 chars, normalized to lowercase. Max 10 tags.
- Due date: Optional, YYYY-MM-DD format. Invalid format shows error and re-prompts.

## View Tasks (Enhanced Display)

```
═════════════════════════════════════════════════════════════════════════════════
                              YOUR TASKS
═════════════════════════════════════════════════════════════════════════════════
ID    Pri   Status    Title                          Tags              Due Date
─────────────────────────────────────────────────────────────────────────────────
1     [H]   [ ]       Buy groceries                  [shopping]        ⚠ OVERDUE
2     [M]   [✓]       Finish report                  [work] [urgent]   📅 2026-02-15
3     [L]   [ ]       Call mom                                         📅 Due Today
4     [M]   [ ]       Read book                      [personal]
─────────────────────────────────────────────────────────────────────────────────
Total: 4 tasks (1 completed, 3 pending)
═════════════════════════════════════════════════════════════════════════════════
```

## Update Task Flow (Enhanced)

```
--- Update Task ---

Enter task ID to update: 1

Current title: Buy groceries
New title (press Enter to keep):
Current description: Weekly shopping list
New description (press Enter to keep):
Current priority: High
New priority (high/medium/low, press Enter to keep): low
Current tags: shopping
Manage tags (a=add, r=remove, press Enter to keep): a
Enter tags to add (comma-separated): food
Current due date: 2026-02-15
New due date (YYYY-MM-DD, 'clear' to remove, press Enter to keep):

✓ Task updated successfully!
```

## Search Flow (NEW)

```
--- Search Tasks ---

Enter search term: buy

Search results for "buy":
─────────────────────────────────────────────────────────────────────────────────
ID    Pri   Status    Title                          Tags              Due Date
─────────────────────────────────────────────────────────────────────────────────
1     [H]   [ ]       Buy groceries                  [shopping]        ⚠ OVERDUE
5     [M]   [ ]       Buy birthday gift              [shopping]        📅 2026-02-20
─────────────────────────────────────────────────────────────────────────────────
Found 2 task(s) matching "buy"
```

**No results**:
```
No tasks found matching "xyz123".
```

**Empty search**:
```
✗ Error: Please enter a search term.
```

## Filter Flow (NEW)

```
--- Filter Tasks ---

Filter by:
  1. Status (complete/incomplete)
  2. Priority (high/medium/low)
  3. Tag
  4. Due Date (overdue/due today/upcoming/no due date)
  5. Clear Filter
  6. Back to Menu

Select filter (1-6): 2
Select priority (high/medium/low): high

Filtered results (Priority: High):
─────────────────────────────────────────────────────────────────────────────────
ID    Pri   Status    Title                          Tags              Due Date
─────────────────────────────────────────────────────────────────────────────────
1     [H]   [ ]       Buy groceries                  [shopping]        ⚠ OVERDUE
─────────────────────────────────────────────────────────────────────────────────
Found 1 task(s) matching filter
```

**No matches**:
```
No tasks match the current filter.
```

## Sort Flow (NEW)

```
--- Sort Tasks ---

Sort by:
  1. Due Date
  2. Priority
  3. Title (A-Z)
  4. Created Date
  5. Reset to Default

Select sort (1-5): 2
Order (a=ascending, d=descending) [d]: d

Tasks sorted by Priority (descending):
─────────────────────────────────────────────────────────────────────────────────
ID    Pri   Status    Title                          Tags              Due Date
─────────────────────────────────────────────────────────────────────────────────
1     [H]   [ ]       Buy groceries                  [shopping]        ⚠ OVERDUE
2     [M]   [✓]       Finish report                  [work] [urgent]   📅 2026-02-15
4     [M]   [ ]       Read book                      [personal]
3     [L]   [ ]       Call mom                                         📅 Due Today
─────────────────────────────────────────────────────────────────────────────────
Showing 4 task(s)
```

## Error Handling

All error patterns from 001-console-todo remain unchanged. New error patterns:

| Scenario | Output |
|----------|--------|
| Invalid priority input | `✗ Error: Invalid priority. Use high, medium, or low.` |
| Tag exceeds 30 chars | `✗ Error: Tag "..." exceeds 30 characters.` |
| More than 10 tags | `✗ Error: Maximum 10 tags per task.` |
| Invalid date format | `✗ Error: Invalid date format. Use YYYY-MM-DD.` |
| Invalid date value | `✗ Error: Invalid date. Please enter a valid date.` |
| Empty search term | `✗ Error: Please enter a search term.` |
