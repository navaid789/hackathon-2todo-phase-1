"""Command-line interface for the todo application."""

from src.cli.menu import run_menu
from src.cli.handlers import (
    handle_add_task,
    handle_view_tasks,
    handle_toggle_complete,
    handle_update_task,
    handle_delete_task,
)

__all__ = [
    "run_menu",
    "handle_add_task",
    "handle_view_tasks",
    "handle_toggle_complete",
    "handle_update_task",
    "handle_delete_task",
]
