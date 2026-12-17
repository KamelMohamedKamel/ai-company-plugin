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
