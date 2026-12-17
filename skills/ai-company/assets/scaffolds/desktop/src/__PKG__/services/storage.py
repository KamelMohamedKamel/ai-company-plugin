from __future__ import annotations

import json
import logging
import os
from pathlib import Path

from __PKG__.core.tasks import Task, TaskList

log = logging.getLogger(__name__)


class JsonTaskStore:
    def __init__(self, path: Path) -> None:
        self.path = path

    def load(self) -> TaskList:
        if not self.path.exists():
            return TaskList()
        try:
            raw = json.loads(self.path.read_text(encoding="utf-8"))
            return TaskList(Task.from_dict(item) for item in raw["tasks"])
        except (OSError, ValueError, KeyError, TypeError):
            backup = self.path.with_suffix(".corrupt.json")
            log.exception("Unreadable data file; moved to %s and starting empty", backup)
            os.replace(self.path, backup)
            return TaskList()

    def save(self, tasks: TaskList) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        payload = {"version": 1, "tasks": [task.to_dict() for task in tasks.tasks]}
        tmp = self.path.with_suffix(".tmp")
        tmp.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        os.replace(tmp, self.path)
