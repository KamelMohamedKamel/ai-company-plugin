"""Agent-native command line: every core feature is scriptable, with --json output.

`python -m __PKG__` with no command opens the window; with a command it runs headless.
"""

from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Sequence
from pathlib import Path
from typing import Any

from __PKG__ import APP_NAME, __version__
from __PKG__.core.tasks import TaskList, ValidationError
from __PKG__.services.storage import JsonTaskStore


def _store(data: Path | None) -> JsonTaskStore:
    if data is not None:
        return JsonTaskStore(data)
    from __PKG__.services.paths import data_dir

    return JsonTaskStore(data_dir() / "tasks.json")


def build_parser() -> argparse.ArgumentParser:
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--json", action="store_true", help="machine-readable output")
    common.add_argument("--data", type=Path, help="tasks file (default: per-user data folder)")
    parser = argparse.ArgumentParser(
        prog="__NAME__",
        description=f"{APP_NAME}. Run without a command to open the window.",
    )
    parser.add_argument("--version", action="version", version=f"{APP_NAME} {__version__}")
    sub = parser.add_subparsers(dest="command", metavar="COMMAND")
    sub.add_parser("info", parents=[common], help="version, data file and counts")
    sub.add_parser("list", parents=[common], help="list tasks")
    add = sub.add_parser("add", parents=[common], help="add a task")
    add.add_argument("title")
    done = sub.add_parser("done", parents=[common], help="mark a task done (idempotent)")
    done.add_argument("task_id")
    done.add_argument("--undo", action="store_true", help="mark it not done instead")
    remove = sub.add_parser("remove", parents=[common], help="delete a task")
    remove.add_argument("task_id")
    return parser


def _emit(args: argparse.Namespace, payload: dict[str, Any], text: str) -> None:
    print(json.dumps(payload, ensure_ascii=False) if args.json else text)


def _fail(args: argparse.Namespace, code: str, message: str) -> int:
    payload = {"ok": False, "error": {"code": code, "message": message}}
    if args.json:
        print(json.dumps(payload, ensure_ascii=False))
    else:
        print(f"error: {message}", file=sys.stderr)
    return 1


def _execute(args: argparse.Namespace, store: JsonTaskStore, tasks: TaskList) -> int:
    if args.command == "info":
        info = {
            "app": APP_NAME,
            "version": __version__,
            "data": str(store.path),
            "total": len(tasks.tasks),
            "remaining": tasks.remaining,
        }
        _emit(args, {"ok": True, **info}, "\n".join(f"{k}: {v}" for k, v in info.items()))
    elif args.command == "list":
        rows = [task.to_dict() for task in tasks.tasks]
        lines = [f"[{'x' if t['done'] else ' '}] {t['id'][:8]}  {t['title']}" for t in rows]
        _emit(args, {"ok": True, "tasks": rows}, "\n".join(lines) or "(no tasks)")
    elif args.command == "add":
        task = tasks.add(args.title)
        store.save(tasks)
        _emit(args, {"ok": True, "task": task.to_dict()}, f"added {task.id[:8]}  {task.title}")
    elif args.command == "done":
        task = tasks.set_done(_resolve(tasks, args.task_id), not args.undo)
        store.save(tasks)
        _emit(
            args,
            {"ok": True, "task": task.to_dict()},
            f"{'done' if task.done else 'open'}  {task.title}",
        )
    elif args.command == "remove":
        task_id = _resolve(tasks, args.task_id)
        tasks.remove(task_id)
        store.save(tasks)
        _emit(args, {"ok": True, "removed": task_id}, f"removed {task_id[:8]}")
    return 0


def _resolve(tasks: TaskList, prefix: str) -> str:
    matches = [task.id for task in tasks.tasks if task.id.startswith(prefix)]
    if len(matches) != 1:
        raise KeyError(prefix if not matches else f"{prefix} is ambiguous")
    return matches[0]


def run(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.command is None:
        from __PKG__.app import main

        return main()
    store = _store(args.data)
    try:
        return _execute(args, store, store.load())
    except ValidationError as exc:
        return _fail(args, "invalid_input", str(exc))
    except KeyError as exc:
        return _fail(args, "not_found", f"no single task matches id {exc.args[0]!r}")
