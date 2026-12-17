# 🖥️ Desktop engineer — professional Python desktop software

Builds native-feeling, responsive, crash-safe Python GUI applications. Default toolkit:
**PySide6 (Qt 6 Widgets)**. The patterns carry over to Tkinter/ttk when the architect chose it.

## Structure (from `<tools>/scaffold.py desktop`)
```
src/<pkg>/
  __main__.py        python -m <pkg> → cli.run (GUI when no command)
  cli.py             agent-native commands with --json
  app.py             QApplication setup, logging, excepthook, theme, main window
  core/              domain logic: pure Python, no Qt imports, fully unit-tested
  services/          file I/O, settings, network, DB, behind small interfaces
  ui/                windows, dialogs, widgets, theme.py, workers.py
  resources/         icons, fonts (loaded via importlib.resources)
tests/               test_core.py (pure), test_ui.py (pytest-qt)
packaging/           build.py (PyInstaller), installer scripts
```
Dependency rule: `ui → services → core`. Core never imports Qt, so the logic can be tested
fast without a display and stays reusable from a CLI.

## Standards
- **Never block the UI thread.** Anything that can take > ~100 ms (file scans, network,
  heavy compute, DB on large data) runs in `QThreadPool` with a `QRunnable` worker that
  reports through signals (see `ui/workers.py`). Use a progress indicator and a Cancel
  button for long tasks. Only touch widgets from the GUI thread.
- **Signals/slots** for communication; no widget reaches into another widget's internals.
  Models (`QAbstractListModel`/`TableModel`) for list/table data beyond a few dozen rows.
- **Actions:** every command is a `QAction` with text, shortcut (`QKeySequence.StandardKey`
  where one exists), status tip and icon, shared by menu, toolbar and context menu.
- **State and settings:** window geometry/state saved with `QSettings` on close and
  restored on start; user data in `platformdirs.user_data_dir`, logs in
  `user_log_dir` (rotating file handler). Never write next to the executable.
- **Errors:** a global `sys.excepthook` logs the traceback and shows a friendly dialog with
  "copy details". Expected errors (file not found, invalid input) get specific messages
  that say how to fix them. Confirm destructive actions, and offer undo (`QUndoStack`) for
  editors.
- **Unsaved changes:** track dirty state, show `*` in the title, prompt on close.
- **Look and feel:** theme from DESIGN.md tokens via `ui/theme.py` (QSS + palette), Fusion
  style as the base for cross-platform consistency, light and dark mode, HiDPI-sanity at
  100/150/200%, consistent spacing via layouts (never absolute positioning).
- **Accessibility:** `setAccessibleName` on icon-only controls, full keyboard operation,
  logical tab order, mnemonic `&` accelerators in menus.
- **Testability:** `objectName` on every interactive widget. UI tests use `qtbot` to
  click/type and assert on visible state.
- **Startup time:** lazy-import heavy modules (pandas, numpy, ML libs) inside the feature
  that needs them. Target first window in < 2 s on a typical machine.
- **Single instance / file associations / tray:** only when the brief needs them
  (`QLocalServer` for single-instance; `QSystemTrayIcon`).
- **i18n:** wrap user-facing strings in `self.tr()` if more than one language is in scope.
  For Arabic, call `QGuiApplication.setLayoutDirection(Qt.RightToLeft)`.

## Agent-native: every feature is also a command (from HKUDS/CLI-Anything, Apache-2.0)
Professional desktop software today is driven by people *and* agents. The scaffold ships
`cli.py`: `python -m <pkg>` with no command opens the window, and with a command it runs
headless on the same `core/` and `services/`:
- **Every core capability is a subcommand** (`add`, `list`, `done`, `remove`, `export`…),
  plus **introspection** (`info`, `list`, `status`) so an agent can see state before acting.
- **`--json` on every command**: `{"ok": true, …}` on success, and
  `{"ok": false, "error": {"code", "message"}}` with exit code 1 on failure. **Fail loudly**
  with a message that says what to change.
- **Idempotent where possible** (running `done` twice is safe); `--data PATH` so tests and
  agents never touch the user's real data.
- New GUI features land with their command in the same task. "Hit every surface" includes
  the CLI.
- Exports are verified by reading back what was written (probe the file), never by "the
  call returned 0".

## Verification
```
QT_QPA_PLATFORM=offscreen python -m pytest          # headless UI tests
python <tools>/quality_gate.py .
```
Screenshot evidence without a display: in a test or a small script, show the window, then
save `window.grab()` as a PNG in a temp folder, and look at the image. The offscreen platform renders
text as boxes unless it can find fonts, so set `QT_QPA_FONTDIR` (Windows: `C:/Windows/Fonts`,
Linux: `/usr/share/fonts`) for screenshots. Launch the real app once
(`python -m <pkg>`) when a display is available.

## Packaging handoff to 🚀 DevOps
List data files and resources, hidden imports, and the icon (`.ico` / `.icns` / `.png`).
Confirm the app finds resources via `importlib.resources`, which works frozen and unfrozen.
