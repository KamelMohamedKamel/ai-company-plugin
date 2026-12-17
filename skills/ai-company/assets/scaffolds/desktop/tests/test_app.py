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
