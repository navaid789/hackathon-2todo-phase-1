# CLI Interface Contract: Phase I - Console Todo App

**Date**: 2026-02-07
**Branch**: `001-console-todo`

## Application Entry

```bash
# Start the application
uv run python -m src.main

# Or via installed script (after setup)
uv run todo
```

## Main Menu

```
╔══════════════════════════════════════╗
║          TODO APPLICATION            ║
╠══════════════════════════════════════╣
║  1. Add Task                         ║
║  2. View All Tasks                   ║
║  3. Mark Task Complete               ║
║  4. Update Task                      ║
║  5. Delete Task                      ║
║  6. Exit                             ║
╚══════════════════════════════════════╝

Enter your choice (1-6): _
```

## Operations

### 1. Add Task

**Input Flow**:
```
Enter task title: Buy groceries
Enter description (press Enter to skip): Milk, eggs, bread

✓ Task created successfully! (ID: 1)
```

**Error Cases**:
```
Enter task title:
✗ Error: Title cannot be empty. Please try again.
Enter task title: _
```

### 2. View All Tasks

**Output (with tasks)**:
```
═══════════════════════════════════════════════════════════════
                         YOUR TASKS
═══════════════════════════════════════════════════════════════
ID   Status    Title                          Created
───────────────────────────────────────────────────────────────
1    [ ]       Buy groceries                  2026-02-07 10:30
2    [✓]       Finish report                  2026-02-07 09:15
3    [ ]       Call mom                       2026-02-07 11:45
═══════════════════════════════════════════════════════════════
Total: 3 tasks (1 completed, 2 pending)
```

**Output (empty list)**:
```
═══════════════════════════════════════════════════════════════
                         YOUR TASKS
═══════════════════════════════════════════════════════════════

No tasks yet. Add your first task!

═══════════════════════════════════════════════════════════════
```

### 3. Mark Task Complete

**Input Flow**:
```
Enter task ID to toggle: 1

✓ Task "Buy groceries" marked as complete!
```

**Toggle Back**:
```
Enter task ID to toggle: 1

✓ Task "Buy groceries" marked as incomplete.
```

**Error Cases**:
```
Enter task ID to toggle: 999

✗ Error: Task with ID 999 not found.
```

```
Enter task ID to toggle: abc

✗ Error: Please enter a valid number.
```

### 4. Update Task

**Input Flow**:
```
Enter task ID to update: 1

Current title: Buy groceries
New title (press Enter to keep): Buy organic groceries

Current description: Milk, eggs, bread
New description (press Enter to keep): From farmer's market

✓ Task updated successfully!
```

**Keep Original Values**:
```
Enter task ID to update: 1

Current title: Buy groceries
New title (press Enter to keep):

Current description: Milk, eggs, bread
New description (press Enter to keep):

✓ No changes made.
```

**Error Cases**:
```
Enter task ID to update: 999

✗ Error: Task with ID 999 not found.
```

### 5. Delete Task

**Input Flow**:
```
Enter task ID to delete: 2

Are you sure you want to delete "Finish report"? (y/n): y

✓ Task deleted successfully!
```

**Cancelled Deletion**:
```
Enter task ID to delete: 2

Are you sure you want to delete "Finish report"? (y/n): n

Deletion cancelled.
```

**Error Cases**:
```
Enter task ID to delete: 999

✗ Error: Task with ID 999 not found.
```

### 6. Exit

**Output**:
```
Thank you for using Todo App! Goodbye.
```

## Error Handling

### Invalid Menu Input

```
Enter your choice (1-6): 7

✗ Invalid choice. Please enter a number between 1 and 6.
```

```
Enter your choice (1-6): hello

✗ Invalid input. Please enter a number.
```

### Keyboard Interrupt (Ctrl+C)

```
^C

Exiting... Goodbye!
```

## Response Codes

| Symbol | Meaning |
|--------|---------|
| ✓ | Success |
| ✗ | Error |
| [ ] | Task incomplete |
| [✓] | Task completed |

## Character Limits

| Field | Max Length | Truncation Behavior |
|-------|------------|---------------------|
| Title (display) | 30 chars | Truncate with "..." |
| Description (input) | 1000 chars | Reject if exceeded |
| Title (input) | 200 chars | Reject if exceeded |
