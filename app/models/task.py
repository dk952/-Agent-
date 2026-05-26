"""Task data models."""

from __future__ import annotations
from enum import Enum
from typing import Optional
from pydantic import BaseModel, Field
from datetime import datetime
import uuid


class TaskStatus(str, Enum):
    PENDING = "pending"
    DECOMPOSING = "decomposing"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"


class TaskPriority(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class SubTask(BaseModel):
    """A sub-task decomposed from the main task."""
    id: str = Field(default_factory=lambda: uuid.uuid4().hex[:8])
    title: str
    description: str
    agent_type: str  # Which agent should handle this
    status: TaskStatus = TaskStatus.PENDING
    dependencies: list[str] = Field(default_factory=list)
    result: Optional[str] = None
    reasoning_log: list[str] = Field(default_factory=list)
    priority: TaskPriority = TaskPriority.MEDIUM
    created_at: datetime = Field(default_factory=datetime.now)
    completed_at: Optional[datetime] = None


class Task(BaseModel):
    """Main task representation."""
    id: str = Field(default_factory=lambda: uuid.uuid4().hex[:12])
    title: str
    description: str
    status: TaskStatus = TaskStatus.PENDING
    priority: TaskPriority = TaskPriority.MEDIUM
    sub_tasks: list[SubTask] = Field(default_factory=list)
    final_result: Optional[str] = None
    error: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)
    completed_at: Optional[datetime] = None

    def update_status(self):
        """Auto-update status based on sub-tasks."""
        if not self.sub_tasks:
            return
        all_done = all(t.status in (TaskStatus.COMPLETED, TaskStatus.FAILED) for t in self.sub_tasks)
        any_failed = any(t.status == TaskStatus.FAILED for t in self.sub_tasks)
        any_running = any(t.status == TaskStatus.IN_PROGRESS for t in self.sub_tasks)
        any_decomposing = any(t.status == TaskStatus.DECOMPOSING for t in self.sub_tasks)

        if all_done:
            if any_failed:
                self.status = TaskStatus.FAILED
                self.error = "One or more sub-tasks failed"
            else:
                self.status = TaskStatus.COMPLETED
            self.completed_at = datetime.now()
        elif any_running or any_decomposing:
            self.status = TaskStatus.IN_PROGRESS
        self.updated_at = datetime.now()


class TaskStore:
    """Simple in-memory task store (replace with DB in production)."""

    def __init__(self):
        self._tasks: dict[str, Task] = {}

    def add(self, task: Task):
        self._tasks[task.id] = task

    def get(self, task_id: str) -> Task | None:
        return self._tasks.get(task_id)

    def update(self, task: Task):
        self._tasks[task.id] = task

    def list_all(self) -> list[Task]:
        return list(self._tasks.values())

    def remove(self, task_id: str):
        self._tasks.pop(task_id, None)


# Global store
task_store = TaskStore()
