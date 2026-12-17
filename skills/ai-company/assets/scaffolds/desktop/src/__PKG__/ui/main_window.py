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
