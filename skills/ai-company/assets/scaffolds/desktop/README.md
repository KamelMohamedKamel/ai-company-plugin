# __TITLE__

<one-line description> · Python __PYVER__+ · PySide6 (Qt 6)

## Run from source
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate    macOS/Linux: source .venv/bin/activate
pip install -e ".[dev]"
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
  resources/  icons and other bundled files
tests/        unit tests (core, services) and pytest-qt UI tests
packaging/    PyInstaller build script
```
Dependency rule: `ui → services → core`.

## Where data and logs live
User data and logs live in the per-user OS folders from `platformdirs` (see `services/paths.py`).
