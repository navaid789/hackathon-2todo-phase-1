"""Main menu and application loop."""

import sys
from src.services.task_service import TaskService
from src.services.reminder_service import ReminderService
from src.cli.handlers import (
    handle_add_task,
    handle_view_tasks,
    handle_toggle_complete,
    handle_update_task,
    handle_delete_task,
    handle_search_tasks,
    handle_filter_tasks,
    handle_sort_tasks,
    handle_task_history,
    handle_exit,
)
from src.cli.reminders import display_reminders


def display_menu() -> None:
    """Display the main menu."""
    print("\n+======================================+")
    print("|          TODO APPLICATION             |")
    print("+======================================+")
    print("|  1. Add Task                         |")
    print("|  2. View All Tasks                   |")
    print("|  3. Mark Task Complete               |")
    print("|  4. Update Task                      |")
    print("|  5. Delete Task                      |")
    print("|  6. Search Tasks                     |")
    print("|  7. Filter Tasks                     |")
    print("|  8. Sort Tasks                       |")
    print("|  9. View Task History                |")
    print("| 10. Exit                             |")
    print("+======================================+")


def run_menu(service: TaskService | None = None) -> None:
    """Run the main application loop.

    Args:
        service: Optional TaskService instance (creates new one if not provided)
    """
    if service is None:
        service = TaskService()

    reminder_svc = ReminderService(service)

    while True:
        try:
            display_reminders(reminder_svc)
            display_menu()
            choice = input("\nEnter your choice (1-10): ").strip()

            if choice == "1":
                handle_add_task(service)
            elif choice == "2":
                handle_view_tasks(service)
            elif choice == "3":
                handle_toggle_complete(service)
            elif choice == "4":
                handle_update_task(service)
            elif choice == "5":
                handle_delete_task(service)
            elif choice == "6":
                handle_search_tasks(service)
            elif choice == "7":
                handle_filter_tasks(service)
            elif choice == "8":
                handle_sort_tasks(service)
            elif choice == "9":
                handle_task_history(service)
            elif choice == "10":
                handle_exit()
                break
            else:
                try:
                    num = int(choice)
                    print(f"\nInvalid choice. Please enter a number between 1 and 10.")
                except ValueError:
                    print("\nInvalid input. Please enter a number.")

        except KeyboardInterrupt:
            print("\n\nExiting... Goodbye!")
            sys.exit(0)
        except EOFError:
            print("\n\nExiting... Goodbye!")
            sys.exit(0)
