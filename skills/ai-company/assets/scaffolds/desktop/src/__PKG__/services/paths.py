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
