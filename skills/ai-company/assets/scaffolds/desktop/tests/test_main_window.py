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
