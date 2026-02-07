"""Shared pytest fixtures for the todo application tests."""

from datetime import date, timedelta

import pytest
from src.models.priority import Priority
from src.models.task import Task
from src.services.task_store import TaskStore
from src.services.task_service import TaskService


@pytest.fixture
def task_store() -> TaskStore:
    """Create a fresh TaskStore for each test."""
    return TaskStore()


@pytest.fixture
def task_service() -> TaskService:
    """Create a fresh TaskService for each test."""
    return TaskService()


@pytest.fixture
def sample_task() -> Task:
    """Create a sample task for testing."""
    return Task(
        id=1,
        title="Buy groceries",
        description="Milk, eggs, bread",
        completed=False,
    )


@pytest.fixture
def sample_task_with_priority() -> Task:
    """Create a sample task with priority and tags."""
    return Task(
        id=1,
        title="Finish report",
        description="Q4 sales analysis",
        completed=False,
        priority=Priority.HIGH,
        tags=["work", "urgent"],
        due_date=date.today() + timedelta(days=3),
    )


@pytest.fixture
def populated_service(task_service: TaskService) -> TaskService:
    """Create a TaskService with some sample tasks."""
    task_service.add_task("Buy groceries", "Milk, eggs, bread")
    task_service.add_task("Finish report", "Q4 sales analysis")
    task_service.add_task("Call mom", None)
    return task_service


@pytest.fixture
def populated_service_with_metadata(task_service: TaskService) -> TaskService:
    """Create a TaskService with tasks having various priorities, tags, and due dates."""
    today = date.today()
    task_service.add_task(
        "Buy groceries", "Milk, eggs, bread",
        priority=Priority.HIGH, tags=["shopping", "errands"],
        due_date=today - timedelta(days=1),  # overdue
    )
    task_service.add_task(
        "Finish report", "Q4 sales analysis",
        priority=Priority.HIGH, tags=["work", "urgent"],
        due_date=today,  # due today
    )
    task_service.add_task(
        "Call mom", None,
        priority=Priority.MEDIUM, tags=["personal"],
        due_date=today + timedelta(days=7),  # upcoming
    )
    task_service.add_task(
        "Read book", "Python patterns",
        priority=Priority.LOW, tags=["personal", "learning"],
    )  # no due date
    task_service.add_task(
        "Clean kitchen", None,
        priority=Priority.MEDIUM, tags=["home"],
        due_date=today + timedelta(days=2),  # upcoming
    )
    # Mark task 2 as complete
    task_service.toggle_complete(2)
    return task_service
