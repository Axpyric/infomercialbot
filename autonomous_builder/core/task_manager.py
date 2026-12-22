from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Iterable


class TaskStatus(str, Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"
    SKIPPED = "skipped"


@dataclass
class Task:
    task_id: str
    title: str
    description: str
    depends_on: list[str] = field(default_factory=list)
    status: TaskStatus = TaskStatus.PENDING
    attempts: int = 0
    last_error: str | None = None


class TaskManager:
    def __init__(self, tasks: Iterable[Task] | None = None) -> None:
        self._tasks: dict[str, Task] = {}
        if tasks:
            for task in tasks:
                self.add_task(task)

    def add_task(self, task: Task) -> None:
        self._tasks[task.task_id] = task

    def get(self, task_id: str) -> Task:
        return self._tasks[task_id]

    def all_tasks(self) -> list[Task]:
        return list(self._tasks.values())

    def ready_tasks(self) -> list[Task]:
        completed = {t.task_id for t in self._tasks.values() if t.status == TaskStatus.COMPLETED}
        return [
            t
            for t in self._tasks.values()
            if t.status == TaskStatus.PENDING and all(dep in completed for dep in t.depends_on)
        ]

    def mark_status(self, task_id: str, status: TaskStatus, error: str | None = None) -> Task:
        task = self._tasks[task_id]
        task.status = status
        if status == TaskStatus.IN_PROGRESS:
            task.attempts += 1
        if error is not None:
            task.last_error = error
        return task
