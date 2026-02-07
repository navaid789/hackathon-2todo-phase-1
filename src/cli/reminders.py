"""Console reminder display for overdue and upcoming tasks."""

from src.services.reminder_service import ReminderService


def display_reminders(reminder_service: ReminderService) -> None:
    """Display reminder banners for overdue and upcoming tasks.

    Shows overdue alerts first, then upcoming reminders.
    If no reminders, displays nothing.

    Args:
        reminder_service: ReminderService instance to query
    """
    overdue = reminder_service.get_overdue_tasks()
    upcoming = reminder_service.get_upcoming_tasks(hours=24)

    if not overdue and not upcoming:
        return

    print("\n" + "!" * 60)

    if overdue:
        print(f"  OVERDUE TASKS ({len(overdue)}):")
        for task in overdue:
            due_display = task.due_datetime_display
            print(f"    - [{task.id}] {task.title} (was due: {due_display})")

    if upcoming:
        print(f"  UPCOMING TASKS ({len(upcoming)}):")
        for task in upcoming:
            due_display = task.due_datetime_display
            print(f"    - [{task.id}] {task.title} (due: {due_display})")

    print("!" * 60)
