# CLI Interface Contract: Phase I Advanced - Intelligent Features

**Feature**: 003-intelligent-features
**Date**: 2026-02-07

## Menu Display (Enhanced)

### Reminder Banner (Before Menu)

```
⚠ ALERT: 2 tasks are overdue!
  - [H] Buy groceries (was due 2026-02-05)
  - [M] Finish report (was due 2026-02-06)

⏰ REMINDER: 3 tasks due soon
  - [H] Team meeting (due today 14:00)
  - [M] Call mom (due tomorrow)
  - [L] Weekly review (due in 5 hours)
```

*Only shown when applicable. Overdue alerts appear before upcoming reminders.*

### Main Menu (10 Options)

```
+======================================+
|          TODO APPLICATION             |
+======================================+
|  1. Add Task                         |
|  2. View All Tasks                   |
|  3. Mark Task Complete               |
|  4. Update Task                      |
|  5. Delete Task                      |
|  6. Search Tasks                     |
|  7. Filter Tasks                     |
|  8. Sort Tasks                       |
|  9. View Task History                |
| 10. Exit                             |
+======================================+

Enter your choice (1-10):
```

## Add Task Flow (Enhanced)

### Input Sequence

```
--- Add New Task ---
Enter task title: Weekly team meeting
Enter description (press Enter to skip): Standup with engineering team
Priority (high/medium/low) [medium]: high
Tags (comma-separated, press Enter to skip): work, meetings
Due date (YYYY-MM-DD [HH:MM], press Enter to skip): 2026-02-14 10:00
Recurrence (daily/weekly/monthly/every N days, press Enter for none): weekly

Task created successfully! (ID: 5) [R:Weekly]
```

### Recurrence Without Due Date

```
Due date (YYYY-MM-DD [HH:MM], press Enter to skip):
Recurrence (daily/weekly/monthly/every N days, press Enter for none): weekly

⚠ Recurring tasks require a due date.
Due date (YYYY-MM-DD [HH:MM]): 2026-02-14

Task created successfully! (ID: 5) [R:Weekly]
```

### Custom Recurrence

```
Recurrence (daily/weekly/monthly/every N days, press Enter for none): every 3 days

Task created successfully! (ID: 6) [R:Every 3 days]
```

### Invalid Recurrence

```
Recurrence (daily/weekly/monthly/every N days, press Enter for none): biweekly

Error: Invalid recurrence. Use daily, weekly, monthly, or "every N days".
```

## View Tasks Display (Enhanced)

### Table with Recurrence Indicator

```
==========================================================================================
                                        YOUR TASKS
==========================================================================================
ID   Pri   Status    Title                    Tags                Due Date        Recur
------------------------------------------------------------------------------------------
1    [H]   [ ]       Weekly meeting           [work] [meetings]   2026-02-14 10:00 Weekly
2    [M]   [ ]       Buy groceries            [shopping]          2026-02-10
3    [H]   [✓]       Finish report            [work] [urgent]     2026-02-07
4    [L]   [ ]       Read book                [personal]
5    [M]   [ ]       Take vitamins            [health]            2026-02-08      Daily
------------------------------------------------------------------------------------------
==========================================================================================
Total: 5 tasks (1 completed, 4 pending)
==========================================================================================
```

## Update Task Flow (Enhanced)

### Update Recurrence

```
--- Update Task ---
Enter task ID to update: 1

Current title: Weekly meeting
New title (press Enter to keep):
Current description: Standup with engineering team
New description (press Enter to keep):
Current priority: High
New priority (high/medium/low, press Enter to keep):
Current tags: work, meetings
Manage tags (a=add, r=remove, press Enter to keep):
Current due date: 2026-02-14 10:00
New due date (YYYY-MM-DD [HH:MM], 'clear' to remove, press Enter to keep):
Current recurrence: Weekly
New recurrence (daily/weekly/monthly/every N days, 'clear' to remove, press Enter to keep): daily

Task updated successfully!
```

### Add Recurrence to Task Without Due Date

```
Current recurrence: (none)
New recurrence (daily/weekly/monthly/every N days, 'clear' to remove, press Enter to keep): weekly

⚠ Recurring tasks require a due date. Please set a due date first.
```

## Mark Task Complete (Enhanced - Auto-Reschedule)

### Recurring Task Completion

```
--- Mark Task Complete/Incomplete ---
Enter task ID to toggle: 1

Task "Weekly meeting" marked as complete!
🔁 Next occurrence created (ID: 6, due: 2026-02-21 10:00)
```

### Non-Recurring Task Completion (Unchanged)

```
--- Mark Task Complete/Incomplete ---
Enter task ID to toggle: 2

Task "Buy groceries" marked as complete!
```

### Toggle Recurring Task Back to Incomplete

```
--- Mark Task Complete/Incomplete ---
Enter task ID to toggle: 1

Task "Weekly meeting" marked as incomplete.
Note: The next occurrence (ID: 6) was already created and remains active.
```

## View Task History (New)

### Menu Option 9

```
--- View Task History ---
Enter task ID: 5

📋 Recurrence History for "Take vitamins" (Daily)
==========================================================================================
#    Completed On              Original Due Date
------------------------------------------------------------------------------------------
1    2026-02-06 08:15          2026-02-06
2    2026-02-07 07:45          2026-02-07
3    2026-02-08 08:30          2026-02-08
------------------------------------------------------------------------------------------
Total: 3 completions
Current instance due: 2026-02-09
==========================================================================================
```

### No History Yet

```
--- View Task History ---
Enter task ID: 1

📋 Recurrence History for "Weekly meeting" (Weekly)

No completed instances yet.
Current instance due: 2026-02-14 10:00
```

### Non-Recurring Task

```
--- View Task History ---
Enter task ID: 2

Task "Buy groceries" is not a recurring task. No recurrence history available.
```

## Due Date/Time Format Reference

| Input | Parsed As | Display |
|-------|-----------|---------|
| `2026-02-15` | date only | `2026-02-15` |
| `2026-02-15 14:30` | date + time | `2026-02-15 14:30` |
| (empty) | None | (blank) |
| `clear` | None | (blank) |
| `2026-13-01` | Invalid | Error: Invalid date format |
| `2026-02-15 25:00` | Invalid | Error: Invalid time. Use HH:MM (24-hour) |

## Recurrence Format Reference

| Input | Parsed As | Display |
|-------|-----------|---------|
| `daily` | DAILY | `Daily` |
| `weekly` | WEEKLY | `Weekly` |
| `monthly` | MONTHLY | `Monthly` |
| `every 3 days` | CUSTOM(3) | `Every 3 days` |
| `every 1 day` | CUSTOM(1) | `Every 1 day` |
| `14` | CUSTOM(14) | `Every 14 days` |
| (empty) | None | (no recurrence) |
| `clear` | None | (remove recurrence) |
| `every 0 days` | Invalid | Error: Interval must be 1-365 |
| `every 400 days` | Invalid | Error: Interval must be 1-365 |
| `biweekly` | Invalid | Error: Invalid recurrence |

## Error Messages

| Scenario | Message |
|----------|---------|
| Invalid recurrence format | "Error: Invalid recurrence. Use daily, weekly, monthly, or 'every N days'." |
| Custom interval out of range | "Error: Recurrence interval must be between 1 and 365 days." |
| Recurrence without due date | "Recurring tasks require a due date." |
| Invalid time format | "Error: Invalid time format. Use HH:MM (24-hour)." |
| History for non-recurring task | "Task is not a recurring task. No recurrence history available." |
