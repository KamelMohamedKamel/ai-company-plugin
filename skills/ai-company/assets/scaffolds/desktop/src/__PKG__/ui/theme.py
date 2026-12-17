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
