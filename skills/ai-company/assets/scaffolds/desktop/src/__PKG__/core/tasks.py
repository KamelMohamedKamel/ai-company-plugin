from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass, field, replace
from typing import Any
from uuid import uuid4


class ValidationError(ValueError):
    pass


@dataclass(frozen=True)
class Task:
    title: str
    done: bool = False
    id: str = field(default_factory=lambda: uuid4().hex)

    def to_dict(self) -> dict[str, Any]:
        return {"id": self.id, "title": self.title, "done": self.done}

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Task:
        return cls(title=str(data["title"]), done=bool(data.get("done", False)), id=str(data["id"]))


class TaskList:
    MAX_TITLE = 200

    def __init__(self, tasks: Iterable[Task] = ()) -> None:
        self._tasks: list[Task] = list(tasks)

    @property
    def tasks(self) -> tuple[Task, ...]:
        return tuple(self._tasks)

    @property
    def remaining(self) -> int:
        return sum(not task.done for task in self._tasks)

    def add(self, title: str) -> Task:
        clean = " ".join(title.split())
        if not clean:
            raise ValidationError("Type a task title first.")
        if len(clean) > self.MAX_TITLE:
            raise ValidationError(f"Keep the title under {self.MAX_TITLE} characters.")
        task = Task(clean)
        self._tasks.append(task)
        return task

    def set_done(self, task_id: str, done: bool) -> Task:
        index = self._index(task_id)
        updated = replace(self._tasks[index], done=done)
        self._tasks[index] = updated
        return updated

    def remove(self, task_id: str) -> None:
        del self._tasks[self._index(task_id)]

    def _index(self, task_id: str) -> int:
        for index, task in enumerate(self._tasks):
            if task.id == task_id:
                return index
        raise KeyError(task_id)
