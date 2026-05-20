"""Application-wide Qt theming.

We ship a single dark "glassmorphism" theme inspired by modern editor apps
(Premiere, DaVinci, Figma). The stylesheet is generated from a token-based
palette so accent colour can be swapped at runtime from the Settings page.
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass
class Palette:
    bg_0: str = "#0b0d18"
    bg_1: str = "#11142a"
    bg_2: str = "#181c36"
    bg_panel: str = "#1d2140"
    border: str = "#2a2f55"
    text: str = "#e7e9ff"
    muted: str = "#8b8fb7"
    accent: str = "#7c5cff"
    accent_alt: str = "#22d3ee"
    success: str = "#10b981"
    warning: str = "#f59e0b"
    danger: str = "#ef4444"


DEFAULT_PALETTE = Palette()


def build_stylesheet(palette: Palette = DEFAULT_PALETTE) -> str:
    p = palette
    return f"""
    QWidget {{
        background: {p.bg_0};
        color: {p.text};
        font-family: "Inter", "Segoe UI", "Helvetica Neue", sans-serif;
        font-size: 13px;
    }}
    QMainWindow {{
        background: {p.bg_0};
    }}
    #SideNav {{
        background: {p.bg_1};
        border-right: 1px solid {p.border};
    }}
    #SideNav QPushButton {{
        background: transparent;
        color: {p.muted};
        border: none;
        border-radius: 10px;
        padding: 12px 14px;
        text-align: left;
    }}
    #SideNav QPushButton:hover {{
        background: {p.bg_2};
        color: {p.text};
    }}
    #SideNav QPushButton:checked {{
        background: {p.bg_2};
        color: {p.text};
        border-left: 3px solid {p.accent};
    }}
    #StatusBar {{
        background: {p.bg_1};
        border-top: 1px solid {p.border};
        color: {p.muted};
    }}
    #Card, .Card {{
        background: {p.bg_panel};
        border: 1px solid {p.border};
        border-radius: 14px;
    }}
    QPushButton {{
        background: {p.bg_2};
        color: {p.text};
        border: 1px solid {p.border};
        border-radius: 8px;
        padding: 8px 14px;
    }}
    QPushButton:hover {{
        background: {p.bg_panel};
    }}
    QPushButton:disabled {{
        color: {p.muted};
    }}
    QPushButton#Primary {{
        background: {p.accent};
        color: white;
        border: none;
    }}
    QPushButton#Primary:hover {{
        background: #6b48ff;
    }}
    QPushButton#Danger {{
        background: {p.danger};
        color: white;
        border: none;
    }}
    QLineEdit, QSpinBox, QDoubleSpinBox, QComboBox, QPlainTextEdit, QTextEdit {{
        background: {p.bg_2};
        color: {p.text};
        border: 1px solid {p.border};
        border-radius: 8px;
        padding: 6px 8px;
        selection-background-color: {p.accent};
    }}
    QSlider::groove:horizontal {{
        background: {p.bg_2};
        height: 6px;
        border-radius: 3px;
    }}
    QSlider::handle:horizontal {{
        background: {p.accent};
        width: 16px;
        margin: -6px 0;
        border-radius: 8px;
    }}
    QProgressBar {{
        background: {p.bg_2};
        border: 1px solid {p.border};
        border-radius: 8px;
        height: 18px;
        text-align: center;
        color: {p.text};
    }}
    QProgressBar::chunk {{
        background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
            stop:0 {p.accent}, stop:1 {p.accent_alt});
        border-radius: 8px;
    }}
    QListWidget, QTreeWidget, QTableWidget {{
        background: {p.bg_panel};
        border: 1px solid {p.border};
        border-radius: 10px;
    }}
    QHeaderView::section {{
        background: {p.bg_2};
        color: {p.muted};
        border: none;
        border-bottom: 1px solid {p.border};
        padding: 6px;
    }}
    QScrollBar:vertical {{
        background: transparent;
        width: 10px;
    }}
    QScrollBar::handle:vertical {{
        background: {p.bg_2};
        min-height: 24px;
        border-radius: 5px;
    }}
    QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
        height: 0;
    }}
    QToolTip {{
        background: {p.bg_panel};
        color: {p.text};
        border: 1px solid {p.border};
        padding: 6px 8px;
    }}
    QLabel#H1 {{ font-size: 22px; font-weight: 700; }}
    QLabel#H2 {{ font-size: 16px; font-weight: 600; }}
    QLabel#Muted {{ color: {p.muted}; }}
    QLabel#Accent {{ color: {p.accent}; }}
    """


def apply_theme(app, palette: Palette | None = None) -> None:
    app.setStyleSheet(build_stylesheet(palette or DEFAULT_PALETTE))
