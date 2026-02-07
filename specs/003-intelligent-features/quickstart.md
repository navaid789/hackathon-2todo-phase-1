# Quickstart: Phase I Advanced - Intelligent Features

**Feature**: 003-intelligent-features
**Prerequisites**: Python 3.12+, pytest installed (`pip install -e ".[dev]"`)

## Setup

```bash
# Ensure you're on the feature branch
git checkout 003-intelligent-features

# Install in dev mode
pip install -e ".[dev]"

# Run tests
python -m pytest tests/ -v
```

## Run the Application

```bash
python -m src.main
```

## Feature Walkthrough

### 1. Create a Recurring Task

```
Choose: 1 (Add Task)
Title: Weekly team meeting
Description: Standup with engineering
Priority: high
Tags: work, meetings
Due date: 2026-02-14 10:00
Recurrence: weekly
→ Task created (ID: 1) [R:Weekly]
```

### 2. Create a Daily Task

```
Choose: 1 (Add Task)
Title: Take vitamins
Description: (skip)
Priority: medium
Tags: health
Due date: 2026-02-08
Recurrence: daily
→ Task created (ID: 2) [R:Daily]
```

### 3. View Tasks (with Recurrence Indicators)

```
Choose: 2 (View All Tasks)
→ Table shows Recur column: "Weekly", "Daily"
→ Due dates show time when set: "2026-02-14 10:00"
```

### 4. Complete a Recurring Task (Auto-Reschedule)

```
Choose: 3 (Mark Task Complete)
ID: 2
→ "Take vitamins" marked as complete!
→ Next occurrence created (ID: 3, due: 2026-02-09)
```

### 5. View Task History

```
Choose: 9 (View Task History)
ID: 3 (current "Take vitamins" instance)
→ Shows 1 completion: 2026-02-08
→ Current instance due: 2026-02-09
```

### 6. Update Recurrence

```
Choose: 4 (Update Task)
ID: 1
(keep all fields)
Recurrence: every 14 days
→ Changed from Weekly to Every 14 days
```

### 7. Console Reminders

```
(Return to main menu)
→ Banner shows if any tasks are overdue or due soon
→ "⚠ ALERT: 1 task overdue!" if applicable
→ "⏰ REMINDER: 2 tasks due soon" if applicable
```

## Recurrence Options

| Input | Result |
|-------|--------|
| `daily` | Repeats every day |
| `weekly` | Repeats every 7 days |
| `monthly` | Repeats same day each month |
| `every N days` | Custom interval (1-365) |
| (empty) | No recurrence |
| `clear` | Remove recurrence |

## Due Date Formats

| Format | Example |
|--------|---------|
| Date only | `2026-02-15` |
| Date + time | `2026-02-15 14:30` |
| Clear | `clear` |

## Test Scenarios to Verify

1. Create recurring weekly task → complete it → verify new task with +7 days
2. Create monthly task due Jan 31 → complete → verify Feb 28 (month-end overflow)
3. Create task with due time → verify OVERDUE when past time on same day
4. Check reminder banner appears when tasks are due within 24 hours
5. View task history after multiple completions of same recurring task
6. Update task to add/remove/change recurrence pattern
7. Delete a recurring task → verify no new instances created
