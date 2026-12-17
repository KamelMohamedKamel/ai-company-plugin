# Scaffold bundle: desktop

Python desktop app: PySide6 (Qt 6 Widgets), pytest-qt, PyInstaller packaging, CI on three OSes.

Read by `scaffold.py desktop`, which writes each block below to the path in its heading, after replacing the `__PKG__`, `__NAME__`, `__TITLE__` and similar placeholders. Lines marked `TODO(scaffold)` are install steps that Claude fills in for the project's package manager and shows to the client.

### `.github/workflows/ci.yml`
~~~~yaml
name: ci
on:
  push:
    branches: [main]
    tags: ["v*"]
  pull_request:
  workflow_dispatch:
concurrency:
  group: ci-${{ github.ref }}
  cancel-in-progress: true
jobs:
  lint:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
          cache: pip
      - run: echo "TODO(scaffold): add the Qt runtime libraries libegl1 libxkbcommon0 libgl1 with the runner's system package manager" && exit 1
      - run: echo "TODO(scaffold): install the project in editable mode with its dev extras (https://pip.pypa.io/en/stable/cli/pip_install/)" && exit 1
      - run: ruff check . && ruff format --check .
      - run: mypy
  test:
    needs: lint
    strategy:
      fail-fast: false
      matrix:
        os: [ubuntu-latest, windows-latest, macos-latest]
    runs-on: ${{ matrix.os }}
    env:
      QT_QPA_PLATFORM: offscreen
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
          cache: pip
      - if: runner.os == 'Linux'
        run: echo "TODO(scaffold): add the Qt runtime libraries libegl1 libxkbcommon0 libgl1 libfontconfig1 libdbus-1-3 with the runner's system package manager" && exit 1
      - run: echo "TODO(scaffold): install the project in editable mode with its dev extras (https://pip.pypa.io/en/stable/cli/pip_install/)" && exit 1
      - run: pytest --cov=src --cov-report=term-missing
  build:
    if: startsWith(github.ref, 'refs/tags/v') || github.event_name == 'workflow_dispatch'
    needs: test
    strategy:
      matrix:
        os: [ubuntu-latest, windows-latest, macos-latest]
    runs-on: ${{ matrix.os }}
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
          cache: pip
      - run: echo "TODO(scaffold): install the project in editable mode with its dev extras (https://pip.pypa.io/en/stable/cli/pip_install/)" && exit 1
      - run: python packaging/build.py
      - name: Smoke-test the built artifact
        shell: bash
        run: test -n "$(ls dist/*/ 2>/dev/null)" || { echo "dist/ is empty"; exit 1; }
      - uses: actions/upload-artifact@v4
        with:
          name: __NAME__-${{ matrix.os }}
          path: dist/
~~~~

### `packaging/build.py`
~~~~python
"""Build a one-folder distributable with PyInstaller: python packaging/build.py"""

from __future__ import annotations

import os
from pathlib import Path

import PyInstaller.__main__

ROOT = Path(__file__).resolve().parent.parent
PKG = ROOT / "src" / "__PKG__"

PyInstaller.__main__.run(
    [
        str(PKG / "__main__.py"),
        "--name",
        "__TITLE_SLUG__",
        "--windowed",
        "--onedir",
        "--noconfirm",
        "--clean",
        "--paths",
        str(ROOT / "src"),
        "--add-data",
        f"{PKG / 'resources'}{os.pathsep}__PKG__/resources",
        "--distpath",
        str(ROOT / "dist"),
        "--workpath",
        str(ROOT / "build"),
        "--specpath",
        str(ROOT / "build"),
    ]
)
~~~~

### `pyproject.toml`
~~~~toml
[build-system]
requires = ["setuptools>=69"]
build-backend = "setuptools.build_meta"

[project]
name = "__NAME__"
dynamic = ["version"]
description = "__TITLE__"
readme = "README.md"
requires-python = ">=3.10"
dependencies = [
    "PySide6-Essentials>=6.6",
    "platformdirs>=4.0",
]

[project.optional-dependencies]
dev = [
    "pytest>=8",
    "pytest-qt>=4.4",
    "pytest-cov>=5",
    "ruff>=0.6",
    "mypy>=1.10",
    "pyinstaller>=6.6",
]

[project.gui-scripts]
__NAME__ = "__PKG__.app:main"

[project.scripts]
__NAME__-cli = "__PKG__.cli:run"

[tool.setuptools.dynamic]
version = { attr = "__PKG__.__version__" }

[tool.setuptools.packages.find]
where = ["src"]

[tool.setuptools.package-data]
__PKG__ = ["resources/*"]

[tool.ruff]
line-length = 100
src = ["src", "tests"]

[tool.ruff.lint]
select = ["E", "F", "W", "I", "B", "UP", "SIM", "N", "RUF"]

[tool.ruff.lint.pep8-naming]
extend-ignore-names = ["closeEvent", "setUp", "tearDown"]

[tool.mypy]
python_version = "3.10"
strict = true
files = ["src"]

[tool.coverage.run]
omit = ["*/__main__.py"]

[tool.pytest.ini_options]
testpaths = ["tests"]
pythonpath = ["src"]
qt_api = "pyside6"
~~~~

### `README.md`
~~~~markdown
# __TITLE__

<one-line description> · Python __PYVER__+ · PySide6 (Qt 6)

## Run from source
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate    macOS/Linux: source .venv/bin/activate
# TODO(scaffold): install the project in editable mode with its dev extras (https://pip.pypa.io/en/stable/cli/pip_install/)
python -m __PKG__
```

## Test and check
```bash
pytest                      # UI tests run headless (QT_QPA_PLATFORM=offscreen is set in conftest)
ruff check . && ruff format --check . && mypy
```

## Build a distributable
```bash
python packaging/build.py   # → dist/__TITLE_SLUG__/ (one-folder app)
```
Installers (Inno Setup / dmg / AppImage) and code signing: see the release checklist.

## Project structure
```
src/__PKG__/
  core/       domain logic, pure Python, no Qt imports
  services/   storage and OS paths behind small interfaces
  ui/         main window, theme (from DESIGN.md tokens), background workers
  resources/  app icon (SVG markup in __init__.py) and other bundled data
tests/        unit tests (core, services) and pytest-qt UI tests
packaging/    PyInstaller build script
```
Dependency rule: `ui → services → core`.

## Where data and logs live
User data and logs live in the per-user OS folders from `platformdirs` (see `services/paths.py`).
~~~~

### `src/__PKG__/__init__.py`
~~~~python
__version__ = "0.1.0"
APP_NAME = "__TITLE__"
APP_ID = "__NAME__"
~~~~

### `src/__PKG__/__main__.py`
~~~~python
from __PKG__.cli import run

raise SystemExit(run())
~~~~

### `src/__PKG__/app.py`
~~~~python
from __future__ import annotations

import logging
import sys
from logging.handlers import RotatingFileHandler
from pathlib import Path
from types import TracebackType

from PySide6.QtCore import QSettings
from PySide6.QtGui import QIcon, QPixmap
from PySide6.QtWidgets import QApplication, QMessageBox

from __PKG__ import APP_ID, APP_NAME, __version__
from __PKG__.resources import APP_ICON_SVG
from __PKG__.services.paths import data_dir, log_dir
from __PKG__.services.storage import JsonTaskStore
from __PKG__.ui.main_window import MainWindow
from __PKG__.ui.theme import apply_theme

log = logging.getLogger(__name__)


def configure_logging() -> None:
    handler = RotatingFileHandler(
        log_dir() / f"{APP_ID}.log", maxBytes=1_000_000, backupCount=3, encoding="utf-8"
    )
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
        handlers=[handler, logging.StreamHandler()],
    )


def install_excepthook() -> None:
    def handle(exc_type: type[BaseException], exc: BaseException, tb: TracebackType | None) -> None:
        log.critical("Unhandled exception", exc_info=(exc_type, exc, tb))
        if QApplication.instance() is not None:
            box = QMessageBox(QMessageBox.Icon.Critical, APP_NAME, "Something went wrong.")
            box.setInformativeText(f"Details were saved to the log folder:\n{log_dir()}")
            box.setDetailedText(f"{exc_type.__name__}: {exc}")
            box.exec()

    sys.excepthook = handle


def app_icon() -> QIcon:
    """Render the bundled SVG icon (needs a QApplication)."""
    pixmap = QPixmap()
    pixmap.loadFromData(APP_ICON_SVG.encode(), "SVG")
    return QIcon(pixmap)


def build_window(
    app: QApplication, data_path: Path, settings: QSettings | None = None
) -> MainWindow:
    app.setApplicationName(APP_NAME)
    app.setOrganizationName(APP_ID)
    app.setApplicationVersion(__version__)
    app.setWindowIcon(app_icon())
    apply_theme(app)
    return MainWindow(JsonTaskStore(data_path), settings)


def main() -> int:
    configure_logging()
    install_excepthook()
    app = QApplication(sys.argv)
    window = build_window(app, data_dir() / "tasks.json")
    window.show()
    log.info("%s %s started", APP_NAME, __version__)
    return app.exec()
~~~~

### `src/__PKG__/cli.py`
~~~~python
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
~~~~

### `src/__PKG__/core/__init__.py`
~~~~python
~~~~

### `src/__PKG__/core/tasks.py`
~~~~python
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
~~~~

### `src/__PKG__/resources/__init__.py`
~~~~python
"""Bundled resources. The app icon is SVG markup, rendered by Qt at start-up."""

APP_ICON_SVG = (
    '<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256" viewBox="0 0 64 64">'
    '<rect width="64" height="64" rx="14" fill="#1E3A2F"/>'
    '<path d="M18 33l9 9 19-20" fill="none" stroke="#F7F5F0" stroke-width="6"'
    ' stroke-linecap="round" stroke-linejoin="round"/>'
    '</svg>'
)
~~~~

### `src/__PKG__/services/__init__.py`
~~~~python
~~~~

### `src/__PKG__/services/paths.py`
~~~~python
from __future__ import annotations

from pathlib import Path

from platformdirs import user_data_path, user_log_path

from __PKG__ import APP_ID


def data_dir() -> Path:
    path = user_data_path(APP_ID, appauthor=False)
    path.mkdir(parents=True, exist_ok=True)
    return path


def log_dir() -> Path:
    path = user_log_path(APP_ID, appauthor=False)
    path.mkdir(parents=True, exist_ok=True)
    return path
~~~~

### `src/__PKG__/services/storage.py`
~~~~python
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
~~~~

### `src/__PKG__/ui/__init__.py`
~~~~python
~~~~

### `src/__PKG__/ui/main_window.py`
~~~~python
from __future__ import annotations

from typing import TypeVar

from PySide6.QtCore import QByteArray, QSettings, Qt
from PySide6.QtGui import QAction, QCloseEvent, QKeySequence
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from __PKG__ import APP_NAME, __version__
from __PKG__.core.tasks import TaskList, ValidationError
from __PKG__.services.storage import JsonTaskStore

TASK_ID_ROLE = Qt.ItemDataRole.UserRole
W = TypeVar("W", bound=QWidget)


def named(widget: W, name: str) -> W:
    widget.setObjectName(name)
    return widget


class MainWindow(QMainWindow):
    def __init__(self, store: JsonTaskStore, settings: QSettings | None = None) -> None:
        super().__init__()
        self.store = store
        self.settings = settings or QSettings()
        self.tasks: TaskList = store.load()
        self.setWindowTitle(APP_NAME)
        self.setMinimumSize(420, 480)
        self._build_ui()
        self._build_actions()
        self._refresh()
        geometry = self.settings.value("window/geometry")
        if isinstance(geometry, QByteArray):
            self.restoreGeometry(geometry)

    def _build_ui(self) -> None:
        heading = named(QLabel(APP_NAME), "heading")
        self.input = named(QLineEdit(placeholderText="What needs doing?"), "taskInput")
        self.input.setAccessibleName("New task title")
        self.input.returnPressed.connect(self.add_task)
        self.add_button = named(QPushButton("&Add"), "addButton")
        self.add_button.setProperty("primary", True)
        self.add_button.clicked.connect(self.add_task)

        entry_row = QHBoxLayout()
        entry_row.addWidget(self.input, 1)
        entry_row.addWidget(self.add_button)

        self.error_label = named(QLabel(""), "errorLabel")
        self.error_label.setAccessibleName("Input error")
        self.list = named(QListWidget(), "taskList")
        self.list.setAccessibleName("Tasks")
        self.list.itemChanged.connect(self._on_item_changed)
        self.empty_state = named(QLabel("No tasks yet. Add your first one above."), "emptyState")
        self.empty_state.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.remaining_label = named(QLabel(""), "remainingLabel")

        layout = QVBoxLayout()
        layout.setContentsMargins(24, 24, 24, 16)
        layout.setSpacing(12)
        layout.addWidget(heading)
        layout.addLayout(entry_row)
        layout.addWidget(self.error_label)
        layout.addWidget(self.list, 1)
        layout.addWidget(self.empty_state, 1)
        layout.addWidget(self.remaining_label)
        central = QWidget()
        central.setLayout(layout)
        self.setCentralWidget(central)

    def _build_actions(self) -> None:
        file_menu = self.menuBar().addMenu("&File")
        quit_action = QAction("&Quit", self, shortcut=QKeySequence(QKeySequence.StandardKey.Quit))
        quit_action.triggered.connect(self.close)
        file_menu.addAction(quit_action)

        edit_menu = self.menuBar().addMenu("&Edit")
        self.delete_action = QAction(
            "&Delete task", self, shortcut=QKeySequence(QKeySequence.StandardKey.Delete)
        )
        self.delete_action.setObjectName("deleteAction")
        self.delete_action.triggered.connect(self.delete_selected)
        edit_menu.addAction(self.delete_action)
        self.list.addAction(self.delete_action)

        help_menu = self.menuBar().addMenu("&Help")
        about_action = QAction(f"&About {APP_NAME}", self)
        about_action.triggered.connect(
            lambda: QMessageBox.about(self, APP_NAME, f"{APP_NAME} {__version__}")
        )
        help_menu.addAction(about_action)

    def add_task(self) -> None:
        try:
            self.tasks.add(self.input.text())
        except ValidationError as exc:
            self.error_label.setText(str(exc))
            self.input.setFocus()
            return
        self.error_label.clear()
        self.input.clear()
        self._persist()

    def delete_selected(self) -> None:
        item = self.list.currentItem()
        if item is None:
            return
        self.tasks.remove(str(item.data(TASK_ID_ROLE)))
        self._persist()

    def _on_item_changed(self, item: QListWidgetItem) -> None:
        done = item.checkState() == Qt.CheckState.Checked
        self.tasks.set_done(str(item.data(TASK_ID_ROLE)), done)
        self._persist()

    def _persist(self) -> None:
        self.store.save(self.tasks)
        self._refresh()

    def _refresh(self) -> None:
        self.list.blockSignals(True)
        self.list.clear()
        for task in self.tasks.tasks:
            item = QListWidgetItem(task.title)
            item.setData(TASK_ID_ROLE, task.id)
            item.setFlags(item.flags() | Qt.ItemFlag.ItemIsUserCheckable)
            item.setCheckState(Qt.CheckState.Checked if task.done else Qt.CheckState.Unchecked)
            self.list.addItem(item)
        self.list.blockSignals(False)
        has_tasks = bool(self.tasks.tasks)
        self.list.setVisible(has_tasks)
        self.empty_state.setVisible(not has_tasks)
        self.delete_action.setEnabled(has_tasks)
        self.remaining_label.setText(f"{self.tasks.remaining} of {len(self.tasks.tasks)} remaining")

    def closeEvent(self, event: QCloseEvent) -> None:
        self.settings.setValue("window/geometry", self.saveGeometry())
        super().closeEvent(event)
~~~~

### `src/__PKG__/ui/theme.py`
~~~~python
from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QGuiApplication, QPalette
from PySide6.QtWidgets import QApplication

from __PKG__.ui.tokens import DARK, FONT_SIZE_PX, FONT_STACK, LIGHT, RADIUS, SPACE


def build_stylesheet(t: dict[str, str]) -> str:
    return f"""
    QWidget {{
        background: {t["bg"]}; color: {t["ink"]};
        font-family: {FONT_STACK}; font-size: {FONT_SIZE_PX}px;
    }}
    QLabel#heading {{ font-size: 26px; font-weight: 600; }}
    QLabel#muted, QLabel#remainingLabel, QLabel#emptyState {{ color: {t["muted"]}; }}
    QLabel#errorLabel {{ color: {t["danger"]}; }}
    QLineEdit, QListWidget {{
        background: {t["surface"]}; border: 1px solid {t["border"]};
        border-radius: {RADIUS}px; padding: {SPACE}px;
    }}
    QLineEdit:focus, QListWidget:focus {{ border: 2px solid {t["accent"]}; }}
    QListWidget::item {{ padding: {SPACE}px; border-radius: {RADIUS // 2}px; }}
    QListWidget::item:selected {{ background: {t["accent"]}; color: {t["on_accent"]}; }}
    QPushButton {{
        background: transparent; border: 1px solid {t["border"]};
        border-radius: {RADIUS}px; padding: {SPACE}px {SPACE * 2}px;
    }}
    QPushButton[primary="true"] {{
        background: {t["accent"]}; color: {t["on_accent"]}; border: none; font-weight: 600;
    }}
    QPushButton[primary="true"]:hover {{ background: {t["accent_hover"]}; }}
    QPushButton:focus {{ outline: none; border: 2px solid {t["accent_hover"]}; }}
    QStatusBar {{ color: {t["muted"]}; }}
    """


def system_prefers_dark() -> bool:
    hints = QGuiApplication.styleHints()
    return hints.colorScheme() == Qt.ColorScheme.Dark


def apply_theme(app: QApplication, dark: bool | None = None) -> dict[str, str]:
    tokens = DARK if (system_prefers_dark() if dark is None else dark) else LIGHT
    app.setStyle("Fusion")
    palette = QPalette()
    palette.setColor(QPalette.ColorRole.Window, QColor(tokens["bg"]))
    palette.setColor(QPalette.ColorRole.WindowText, QColor(tokens["ink"]))
    palette.setColor(QPalette.ColorRole.Base, QColor(tokens["surface"]))
    palette.setColor(QPalette.ColorRole.Text, QColor(tokens["ink"]))
    palette.setColor(QPalette.ColorRole.Highlight, QColor(tokens["accent"]))
    palette.setColor(QPalette.ColorRole.HighlightedText, QColor(tokens["on_accent"]))
    app.setPalette(palette)
    app.setStyleSheet(build_stylesheet(tokens))
    return tokens
~~~~

### `src/__PKG__/ui/workers.py`
~~~~python
from __future__ import annotations

import logging
from collections.abc import Callable
from typing import Any

from PySide6.QtCore import QObject, QRunnable, Signal

log = logging.getLogger(__name__)


class WorkerSignals(QObject):
    finished = Signal(object)
    failed = Signal(str)


class Worker(QRunnable):
    """Run a blocking callable on QThreadPool; results come back as signals on the GUI thread."""

    def __init__(self, fn: Callable[..., Any], *args: Any, **kwargs: Any) -> None:
        super().__init__()
        self.fn = fn
        self.args = args
        self.kwargs = kwargs
        self.signals = WorkerSignals()

    def run(self) -> None:
        try:
            result = self.fn(*self.args, **self.kwargs)
        except Exception as exc:
            log.exception("Background task failed")
            self.signals.failed.emit(str(exc))
        else:
            self.signals.finished.emit(result)
~~~~

### `tests/conftest.py`
~~~~python
import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
~~~~

### `tests/test_app.py`
~~~~python
from pathlib import Path

import pytest
from PySide6.QtCore import QSettings
from PySide6.QtWidgets import QApplication
from pytestqt.qtbot import QtBot

from __PKG__ import APP_NAME, app
from __PKG__.services import paths
from __PKG__.ui.theme import apply_theme
from __PKG__.ui.tokens import DARK, LIGHT


def test_build_window_applies_identity_and_theme(
    qapp: QApplication, qtbot: QtBot, tmp_path: Path
) -> None:
    settings = QSettings(str(tmp_path / "settings.ini"), QSettings.Format.IniFormat)
    window = app.build_window(qapp, tmp_path / "tasks.json", settings)
    qtbot.addWidget(window)
    assert qapp.applicationName() == APP_NAME
    assert window.windowTitle() == APP_NAME
    assert not qapp.windowIcon().isNull()


@pytest.mark.parametrize(("dark", "expected"), [(True, DARK), (False, LIGHT)])
def test_apply_theme_choice(qapp: QApplication, dark: bool, expected: dict[str, str]) -> None:
    assert apply_theme(qapp, dark=dark) is expected


def test_window_geometry_restored(qapp: QApplication, qtbot: QtBot, tmp_path: Path) -> None:
    settings = QSettings(str(tmp_path / "settings.ini"), QSettings.Format.IniFormat)
    first = app.build_window(qapp, tmp_path / "tasks.json", settings)
    qtbot.addWidget(first)
    first.resize(640, 700)
    first.close()
    second = app.build_window(qapp, tmp_path / "tasks.json", settings)
    qtbot.addWidget(second)
    assert second.width() == 640


def test_user_dirs_are_created(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.setattr(paths, "user_data_path", lambda *a, **k: tmp_path / "data")
    monkeypatch.setattr(paths, "user_log_path", lambda *a, **k: tmp_path / "logs")
    assert paths.data_dir().is_dir()
    assert paths.log_dir().is_dir()


def test_logging_and_excepthook_install(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.setattr(app, "log_dir", lambda: tmp_path)
    monkeypatch.setattr(app.sys, "excepthook", app.sys.excepthook)
    app.configure_logging()
    app.install_excepthook()
    assert app.sys.excepthook is not app.sys.__excepthook__
~~~~

### `tests/test_cli.py`
~~~~python
import json
from pathlib import Path

import pytest

from __PKG__.cli import run


def call(capsys: pytest.CaptureFixture[str], data: Path, *argv: str) -> tuple[int, dict]:
    code = run([*argv, "--json", "--data", str(data)])
    return code, json.loads(capsys.readouterr().out)


def test_add_list_done_remove_round_trip(
    capsys: pytest.CaptureFixture[str], tmp_path: Path
) -> None:
    data = tmp_path / "tasks.json"
    code, added = call(capsys, data, "add", "Write the brief")
    assert code == 0 and added["ok"]
    task_id = added["task"]["id"]

    _, listed = call(capsys, data, "list")
    assert [t["title"] for t in listed["tasks"]] == ["Write the brief"]

    _, done = call(capsys, data, "done", task_id[:6])
    assert done["task"]["done"] is True
    _, again = call(capsys, data, "done", task_id[:6])
    assert again["task"]["done"] is True

    _, info = call(capsys, data, "info")
    assert (info["total"], info["remaining"]) == (1, 0)

    _, removed = call(capsys, data, "remove", task_id)
    assert removed["removed"] == task_id


def test_blank_title_fails_loudly(capsys: pytest.CaptureFixture[str], tmp_path: Path) -> None:
    code, out = call(capsys, tmp_path / "t.json", "add", "   ")
    assert code == 1
    assert out["error"]["code"] == "invalid_input"


def test_unknown_id_fails_loudly(capsys: pytest.CaptureFixture[str], tmp_path: Path) -> None:
    code, out = call(capsys, tmp_path / "t.json", "remove", "nope")
    assert code == 1
    assert out["error"]["code"] == "not_found"


def test_human_output(capsys: pytest.CaptureFixture[str], tmp_path: Path) -> None:
    assert run(["list", "--data", str(tmp_path / "t.json")]) == 0
    assert "(no tasks)" in capsys.readouterr().out
~~~~

### `tests/test_main_window.py`
~~~~python
from pathlib import Path

import pytest
from PySide6.QtCore import QSettings, Qt
from pytestqt.qtbot import QtBot

from __PKG__.services.storage import JsonTaskStore
from __PKG__.ui.main_window import MainWindow
from __PKG__.ui.theme import build_stylesheet
from __PKG__.ui.tokens import DARK, LIGHT


@pytest.fixture
def window(qtbot: QtBot, tmp_path: Path) -> MainWindow:
    settings = QSettings(str(tmp_path / "settings.ini"), QSettings.Format.IniFormat)
    win = MainWindow(JsonTaskStore(tmp_path / "tasks.json"), settings)
    qtbot.addWidget(win)
    win.show()
    return win


def test_starts_with_empty_state(window: MainWindow) -> None:
    assert window.empty_state.isVisible()
    assert not window.list.isVisible()


def test_add_task_via_keyboard(window: MainWindow, qtbot: QtBot) -> None:
    qtbot.keyClicks(window.input, "Write tests")
    qtbot.keyClick(window.input, Qt.Key.Key_Return)
    assert window.list.count() == 1
    assert window.list.item(0).text() == "Write tests"
    assert window.remaining_label.text() == "1 of 1 remaining"
    assert window.input.text() == ""


def test_blank_title_shows_error(window: MainWindow, qtbot: QtBot) -> None:
    qtbot.mouseClick(window.add_button, Qt.MouseButton.LeftButton)
    assert window.error_label.text()
    assert window.list.count() == 0


def test_check_and_delete(window: MainWindow, qtbot: QtBot, tmp_path: Path) -> None:
    window.input.setText("Ship it")
    qtbot.mouseClick(window.add_button, Qt.MouseButton.LeftButton)
    window.list.item(0).setCheckState(Qt.CheckState.Checked)
    assert window.remaining_label.text() == "0 of 1 remaining"
    window.list.setCurrentRow(0)
    window.delete_action.trigger()
    assert window.list.count() == 0
    assert JsonTaskStore(tmp_path / "tasks.json").load().tasks == ()


def test_themes_define_same_tokens() -> None:
    assert LIGHT.keys() == DARK.keys()
    for tokens in (LIGHT, DARK):
        sheet = build_stylesheet(tokens)
        assert tokens["accent"] in sheet
        assert tokens["bg"] in sheet
~~~~

### `tests/test_storage.py`
~~~~python
from pathlib import Path

from __PKG__.core.tasks import TaskList
from __PKG__.services.storage import JsonTaskStore


def test_missing_file_loads_empty(tmp_path: Path) -> None:
    assert JsonTaskStore(tmp_path / "tasks.json").load().tasks == ()


def test_save_then_load(tmp_path: Path) -> None:
    store = JsonTaskStore(tmp_path / "nested" / "tasks.json")
    tasks = TaskList()
    tasks.add("persist me")
    store.save(tasks)
    assert [t.title for t in store.load().tasks] == ["persist me"]


def test_corrupt_file_is_backed_up(tmp_path: Path) -> None:
    path = tmp_path / "tasks.json"
    path.write_text("{not json", encoding="utf-8")
    assert JsonTaskStore(path).load().tasks == ()
    assert (tmp_path / "tasks.corrupt.json").exists()
~~~~

### `tests/test_tasks.py`
~~~~python
import pytest

from __PKG__.core.tasks import Task, TaskList, ValidationError


def test_add_normalises_whitespace() -> None:
    tasks = TaskList()
    task = tasks.add("  buy   milk ")
    assert task.title == "buy milk"
    assert tasks.remaining == 1


@pytest.mark.parametrize("title", ["", "   ", "\n\t"])
def test_add_rejects_blank_titles(title: str) -> None:
    with pytest.raises(ValidationError):
        TaskList().add(title)


def test_add_rejects_overlong_title() -> None:
    with pytest.raises(ValidationError):
        TaskList().add("x" * (TaskList.MAX_TITLE + 1))


def test_set_done_and_remaining_invariant() -> None:
    tasks = TaskList()
    first = tasks.add("one")
    tasks.add("two")
    tasks.set_done(first.id, True)
    assert tasks.remaining == 1
    assert tasks.remaining == sum(not t.done for t in tasks.tasks)


def test_remove_unknown_id_raises() -> None:
    with pytest.raises(KeyError):
        TaskList().remove("missing")


def test_round_trip_dict() -> None:
    task = Task("unicode ✓ مهمة", done=True)
    assert Task.from_dict(task.to_dict()) == task
~~~~

### `tests/test_workers.py`
~~~~python
from PySide6.QtCore import QThreadPool
from pytestqt.qtbot import QtBot

from __PKG__.ui.workers import Worker


def test_worker_returns_result(qtbot: QtBot) -> None:
    worker = Worker(sum, [1, 2, 3])
    with qtbot.waitSignal(worker.signals.finished, timeout=3000) as blocker:
        QThreadPool.globalInstance().start(worker)
    assert blocker.args == [6]


def test_worker_reports_failure(qtbot: QtBot) -> None:
    def boom() -> None:
        raise RuntimeError("disk on fire")

    worker = Worker(boom)
    with qtbot.waitSignal(worker.signals.failed, timeout=3000) as blocker:
        QThreadPool.globalInstance().start(worker)
    assert blocker.args == ["disk on fire"]
~~~~
