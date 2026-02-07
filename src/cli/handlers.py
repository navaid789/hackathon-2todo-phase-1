"""CLI handlers for user interactions."""

from src.services.task_service import TaskService
from src.models.priority import Priority
from src.lib.exceptions import TaskNotFoundError, ValidationError
from src.lib.validators import (
    validate_id, validate_priority, validate_tags,
    validate_due_date, validate_due_datetime, validate_recurrence,
)


def _display_task_table(tasks: list, header: str = "YOUR TASKS") -> None:
    """Display tasks in a formatted table with priority, tags, due date, and recurrence columns.

    Args:
        tasks: List of Task objects to display
        header: Table header text
    """
    width = 100
    print("\n" + "=" * width)
    print(f"{header:^{width}}")
    print("=" * width)

    if not tasks:
        print("\nNo tasks to display.\n")
    else:
        print(f"{'ID':<5}{'Pri':<6}{'Status':<10}{'Title':<22}{'Tags':<18}{'Due Date':<20}{'Recur'}")
        print("-" * width)

        for task in tasks:
            title_display = task.title[:19] + "..." if len(task.title) > 22 else task.title
            tags_display = task.tags_display[:15] + "..." if len(task.tags_display) > 18 else task.tags_display
            due_display = task.due_date_status
            recur_display = task.recurrence_display if task.is_recurring else ""
            print(
                f"{task.id:<5}"
                f"{task.priority_display:<6}"
                f"{task.status_display:<10}"
                f"{title_display:<22}"
                f"{tags_display:<18}"
                f"{due_display:<20}"
                f"{recur_display}"
            )

        print("-" * width)

    print("=" * width)


def handle_add_task(service: TaskService) -> None:
    """Handle the add task flow with priority, tags, due date/time, and recurrence."""
    print("\n--- Add New Task ---")

    while True:
        title = input("Enter task title: ").strip()
        if title:
            break
        print("Error: Title cannot be empty. Please try again.")

    description = input("Enter description (press Enter to skip): ").strip()
    description = description if description else None

    # Priority
    priority_input = input("Priority (high/medium/low) [medium]: ").strip()
    try:
        priority = validate_priority(priority_input)
    except ValidationError as e:
        print(f"\nError: {e.message}")
        return

    # Tags
    tags_input = input("Tags (comma-separated, press Enter to skip): ").strip()
    try:
        tags = validate_tags(tags_input)
    except ValidationError as e:
        print(f"\nError: {e.message}")
        return

    # Due date + time
    date_input = input("Due date (YYYY-MM-DD or YYYY-MM-DD HH:MM, press Enter to skip): ").strip()
    try:
        due_date, due_time = validate_due_datetime(date_input)
    except ValidationError as e:
        print(f"\nError: {e.message}")
        return

    # Recurrence
    recurrence_input = input("Recurrence (daily/weekly/monthly/every N days, press Enter to skip): ").strip()
    try:
        recurrence = validate_recurrence(recurrence_input)
    except ValidationError as e:
        print(f"\nError: {e.message}")
        return

    try:
        task = service.add_task(
            title, description, priority=priority, tags=tags,
            due_date=due_date, due_time=due_time, recurrence=recurrence,
        )
        print(f"\nTask created successfully! (ID: {task.id})")
        if task.is_recurring:
            print(f"Recurrence: {task.recurrence_display}")
    except ValidationError as e:
        print(f"\nError: {e.message}")


def handle_view_tasks(service: TaskService) -> None:
    """Handle the view tasks flow with enhanced display."""
    tasks = service.get_all_tasks()
    stats = service.get_stats()

    _display_task_table(tasks)

    if tasks:
        print(f"Total: {stats['total']} tasks ({stats['completed']} completed, {stats['pending']} pending)")
        print("=" * 90)


def handle_toggle_complete(service: TaskService) -> None:
    """Handle the toggle complete flow with auto-reschedule support."""
    print("\n--- Mark Task Complete/Incomplete ---")

    id_input = input("Enter task ID to toggle: ").strip()

    try:
        task_id = validate_id(id_input)
        result = service.toggle_complete(task_id)
        task = result.completed_task

        status_text = "complete" if task.completed else "incomplete"
        print(f'\nTask "{task.title}" marked as {status_text}!')

        if result.next_task is not None:
            next_due = result.next_task.due_datetime_display
            print(f"\U0001f501 Next occurrence created (ID: {result.next_task.id}, due: {next_due})")
        elif not task.completed and task.is_recurring:
            print("Note: The next occurrence was already created and remains active.")

    except ValidationError as e:
        print(f"\nError: {e.message}")
    except TaskNotFoundError as e:
        print(f"\nError: {e}")


def handle_update_task(service: TaskService) -> None:
    """Handle the update task flow with priority, tags, due date/time, and recurrence."""
    print("\n--- Update Task ---")

    id_input = input("Enter task ID to update: ").strip()

    try:
        task_id = validate_id(id_input)
        task = service.get_task(task_id)

        # Title
        print(f"\nCurrent title: {task.title}")
        new_title = input("New title (press Enter to keep): ").strip()

        # Description
        current_desc = task.description if task.description else "(none)"
        print(f"Current description: {current_desc}")
        new_desc = input("New description (press Enter to keep): ")

        # Priority
        print(f"Current priority: {task.priority.label}")
        priority_input = input("New priority (high/medium/low, press Enter to keep): ").strip()

        new_priority = None
        if priority_input:
            try:
                new_priority = validate_priority(priority_input)
            except ValidationError as e:
                print(f"\nError: {e.message}")
                return

        # Tags
        current_tags = ", ".join(task.tags) if task.tags else "(none)"
        print(f"Current tags: {current_tags}")
        tag_action = input("Manage tags (a=add, r=remove, press Enter to keep): ").strip().lower()

        new_tags = None
        if tag_action == "a":
            add_input = input("Enter tags to add (comma-separated): ").strip()
            try:
                tags_to_add = validate_tags(add_input)
                new_tags = list(task.tags)
                for t in tags_to_add:
                    if t not in new_tags:
                        new_tags.append(t)
            except ValidationError as e:
                print(f"\nError: {e.message}")
                return
        elif tag_action == "r":
            remove_input = input("Enter tags to remove (comma-separated): ").strip()
            tags_to_remove = [t.strip().lower() for t in remove_input.split(",") if t.strip()]
            new_tags = [t for t in task.tags if t not in tags_to_remove]

        # Due date + time
        current_due = task.due_datetime_display if task.due_date else "(none)"
        print(f"Current due date: {current_due}")
        date_input = input("New due date (YYYY-MM-DD [HH:MM], 'clear' to remove, press Enter to keep): ").strip()

        new_due_date = ...  # sentinel: don't update
        new_due_time = ...  # sentinel: don't update
        if date_input:
            try:
                parsed_date, parsed_time = validate_due_datetime(date_input)
                new_due_date = parsed_date
                new_due_time = parsed_time
            except ValidationError as e:
                print(f"\nError: {e.message}")
                return

        # Recurrence
        current_recur = task.recurrence_display if task.is_recurring else "(none)"
        print(f"Current recurrence: {current_recur}")
        recur_input = input("New recurrence (daily/weekly/monthly/every N days, 'clear' to remove, press Enter to keep): ").strip()

        new_recurrence = ...  # sentinel: don't update
        if recur_input:
            try:
                new_recurrence = validate_recurrence(recur_input)
            except ValidationError as e:
                print(f"\nError: {e.message}")
                return

        # Determine what to update
        title_to_update = new_title if new_title else None
        desc_to_update = new_desc if new_desc != "" else None

        if (title_to_update is None and desc_to_update is None and
                new_priority is None and new_tags is None and
                new_due_date is ... and new_due_time is ... and new_recurrence is ...):
            print("\nNo changes made.")
            return

        service.update_task(
            task_id,
            title=title_to_update,
            description=desc_to_update,
            priority=new_priority,
            tags=new_tags,
            due_date=new_due_date,
            due_time=new_due_time,
            recurrence=new_recurrence,
        )
        print("\nTask updated successfully!")

    except ValidationError as e:
        print(f"\nError: {e.message}")
    except TaskNotFoundError as e:
        print(f"\nError: {e}")


def handle_delete_task(service: TaskService) -> None:
    """Handle the delete task flow."""
    print("\n--- Delete Task ---")

    id_input = input("Enter task ID to delete: ").strip()

    try:
        task_id = validate_id(id_input)
        task = service.get_task(task_id)

        confirm = input(f'Are you sure you want to delete "{task.title}"? (y/n): ').strip().lower()

        if confirm == "y" or confirm == "yes":
            service.delete_task(task_id)
            print("\nTask deleted successfully!")
        else:
            print("\nDeletion cancelled.")

    except ValidationError as e:
        print(f"\nError: {e.message}")
    except TaskNotFoundError as e:
        print(f"\nError: {e}")


def handle_search_tasks(service: TaskService) -> None:
    """Handle the search tasks flow."""
    print("\n--- Search Tasks ---")

    keyword = input("Enter search term: ").strip()

    if not keyword:
        print("\nError: Please enter a search term.")
        return

    results = service.search_tasks(keyword)

    if results:
        _display_task_table(results, header=f'Search results for "{keyword}"')
        print(f'Found {len(results)} task(s) matching "{keyword}"')
    else:
        print(f'\nNo tasks found matching "{keyword}".')


def handle_filter_tasks(service: TaskService) -> None:
    """Handle the filter tasks flow."""
    print("\n--- Filter Tasks ---")
    print("\nFilter by:")
    print("  1. Status (complete/incomplete)")
    print("  2. Priority (high/medium/low)")
    print("  3. Tag")
    print("  4. Due Date (overdue/due today/upcoming/no due date)")
    print("  5. Clear Filter (show all)")
    print("  6. Back to Menu")

    choice = input("\nSelect filter (1-6): ").strip()

    if choice == "1":
        status_input = input("Status (complete/incomplete): ").strip().lower()
        if status_input not in ("complete", "incomplete"):
            print("\nError: Use 'complete' or 'incomplete'.")
            return
        results = service.filter_tasks(status=status_input)
        label = f"Status: {status_input.capitalize()}"

    elif choice == "2":
        priority_input = input("Priority (high/medium/low): ").strip().lower()
        try:
            priority = validate_priority(priority_input)
        except ValidationError as e:
            print(f"\nError: {e.message}")
            return
        results = service.filter_tasks(priority=priority)
        label = f"Priority: {priority.label}"

    elif choice == "3":
        tag_input = input("Enter tag: ").strip().lower()
        if not tag_input:
            print("\nError: Please enter a tag.")
            return
        results = service.filter_tasks(tag=tag_input)
        label = f"Tag: {tag_input}"

    elif choice == "4":
        print("  1. Overdue")
        print("  2. Due Today")
        print("  3. Upcoming")
        print("  4. No Due Date")
        due_choice = input("Select (1-4): ").strip()
        due_map = {"1": "overdue", "2": "due_today", "3": "upcoming", "4": "no_due_date"}
        if due_choice not in due_map:
            print("\nError: Invalid selection.")
            return
        due_status = due_map[due_choice]
        results = service.filter_tasks(due_date_status=due_status)
        label = f"Due Date: {due_status.replace('_', ' ').title()}"

    elif choice == "5":
        results = service.get_all_tasks()
        label = "All Tasks (filter cleared)"

    elif choice == "6":
        return

    else:
        print("\nError: Invalid selection.")
        return

    if results:
        _display_task_table(results, header=f"Filtered results ({label})")
        print(f"Found {len(results)} task(s) matching filter")
    else:
        print("\nNo tasks match the current filter.")


def handle_sort_tasks(service: TaskService) -> None:
    """Handle the sort tasks flow."""
    print("\n--- Sort Tasks ---")
    print("\nSort by:")
    print("  1. Due Date")
    print("  2. Priority")
    print("  3. Title (A-Z)")
    print("  4. Created Date")
    print("  5. Reset to Default (by ID)")

    choice = input("\nSelect sort (1-5): ").strip()

    sort_map = {"1": "due_date", "2": "priority", "3": "title", "4": "created_date", "5": "id"}

    if choice not in sort_map:
        print("\nError: Invalid selection.")
        return

    sort_by = sort_map[choice]

    if choice == "5":
        results = service.sort_tasks(sort_by="id", ascending=True)
        _display_task_table(results, header="Tasks (default order)")
        print(f"Showing {len(results)} task(s)")
        return

    order_input = input("Order (a=ascending, d=descending) [a]: ").strip().lower()
    ascending = order_input != "d"

    results = service.sort_tasks(sort_by=sort_by, ascending=ascending)
    order_label = "ascending" if ascending else "descending"
    sort_label = sort_by.replace("_", " ").title()

    if results:
        _display_task_table(results, header=f"Tasks sorted by {sort_label} ({order_label})")
        print(f"Showing {len(results)} task(s)")
    else:
        print("\nNo tasks to sort.")


def handle_task_history(service: TaskService) -> None:
    """Handle the view task history flow."""
    print("\n--- View Task History ---")

    id_input = input("Enter task ID to view history: ").strip()

    try:
        task_id = validate_id(id_input)
        task = service.get_task(task_id)

        if not task.is_recurring and task.recurrence_group_id is None:
            print(f'\nTask "{task.title}" is not a recurring task.')
            return

        records = service.get_task_history(task_id)

        if not records:
            print(f'\nNo completion history for "{task.title}".')
            return

        width = 80
        print(f"\n{'=' * width}")
        print(f"{'Completion History for: ' + task.title:^{width}}")
        print(f"{'=' * width}")
        print(f"{'#':<5}{'Completed At':<22}{'Due Date':<20}{'Title'}")
        print("-" * width)

        for i, record in enumerate(records, 1):
            completed_str = record.completed_at.strftime("%Y-%m-%d %H:%M")
            due_str = record.original_due_date.strftime("%Y-%m-%d")
            if record.original_due_time:
                due_str += f" {record.original_due_time.strftime('%H:%M')}"
            print(f"{i:<5}{completed_str:<22}{due_str:<20}{record.task_title}")

        print("-" * width)
        print(f"Total completions: {len(records)}")
        print(f"{'=' * width}")

    except ValidationError as e:
        print(f"\nError: {e.message}")
    except TaskNotFoundError as e:
        print(f"\nError: {e}")


def handle_exit() -> None:
    """Handle the exit flow."""
    print("\nThank you for using Todo App! Goodbye.")
