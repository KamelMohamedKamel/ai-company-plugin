from __future__ import annotations

import logging
import sys
from importlib.resources import files
from logging.handlers import RotatingFileHandler
from pathlib import Path
from types import TracebackType

from PySide6.QtCore import QSettings
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QApplication, QMessageBox

from __PKG__ import APP_ID, APP_NAME, __version__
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


def build_window(
    app: QApplication, data_path: Path, settings: QSettings | None = None
) -> MainWindow:
    app.setApplicationName(APP_NAME)
    app.setOrganizationName(APP_ID)
    app.setApplicationVersion(__version__)
    app.setWindowIcon(QIcon(str(files("__PKG__") / "resources" / "icon.svg")))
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
