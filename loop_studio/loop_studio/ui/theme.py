"""Dark "glass + neon" theme for the application.

The stylesheet is plain Qt CSS so it lives well inside ``QSS``. The accent
colour is parameterised so the Settings page can re-apply at runtime.
"""

from __future__ import annotations

TEMPLATE = """
* {{
    font-family: "Inter", "Segoe UI", "Roboto", sans-serif;
    color: #E8ECF6;
    selection-background-color: {accent};
    selection-color: #0A0E1A;
}}

QMainWindow, QWidget {{
    background-color: #0B1020;
}}

QFrame#Card, QGroupBox {{
    background-color: rgba(20, 27, 49, 220);
    border: 1px solid rgba(98, 122, 184, 60);
    border-radius: 12px;
}}

QGroupBox {{
    margin-top: 14px;
    padding: 14px;
    font-weight: 600;
}}
QGroupBox::title {{
    subcontrol-origin: margin;
    subcontrol-position: top left;
    padding: 0 6px;
    color: {accent};
}}

QToolBar {{
    background: rgba(16, 22, 42, 250);
    border: 0;
    spacing: 6px;
    padding: 6px;
}}

QStatusBar {{
    background: rgba(11, 16, 32, 240);
    color: #C4CCE3;
}}

QPushButton {{
    background-color: rgba(30, 40, 70, 240);
    border: 1px solid rgba(120, 140, 200, 80);
    border-radius: 10px;
    padding: 8px 18px;
    font-weight: 600;
}}
QPushButton:hover {{
    background-color: rgba(40, 56, 100, 240);
    border-color: {accent};
}}
QPushButton:pressed {{
    background-color: rgba(20, 30, 60, 240);
}}
QPushButton#PrimaryButton {{
    background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
        stop:0 {accent}, stop:1 #6E66FF);
    color: #06091A;
    border: 0;
}}
QPushButton#PrimaryButton:hover {{
    background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
        stop:0 #6BF4FF, stop:1 #9489FF);
}}
QPushButton:disabled {{
    color: #5A6580;
    border-color: rgba(120, 140, 200, 30);
}}

QLineEdit, QPlainTextEdit, QTextEdit, QSpinBox, QDoubleSpinBox, QComboBox {{
    background-color: rgba(14, 19, 36, 240);
    border: 1px solid rgba(120, 140, 200, 70);
    border-radius: 8px;
    padding: 6px 8px;
}}
QComboBox::drop-down {{ border: 0; width: 22px; }}
QComboBox QAbstractItemView {{
    background-color: rgba(14, 19, 36, 240);
    border: 1px solid {accent};
    selection-background-color: {accent};
    selection-color: #06091A;
}}

QSlider::groove:horizontal {{
    height: 6px;
    border-radius: 3px;
    background: rgba(40, 50, 80, 220);
}}
QSlider::handle:horizontal {{
    background: {accent};
    width: 16px;
    margin: -6px 0;
    border-radius: 8px;
}}

QProgressBar {{
    background-color: rgba(20, 27, 49, 220);
    border: 1px solid rgba(120, 140, 200, 60);
    border-radius: 6px;
    text-align: center;
    color: #E8ECF6;
}}
QProgressBar::chunk {{
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 {accent}, stop:1 #6E66FF);
    border-radius: 6px;
}}

QListWidget, QTableView, QTreeView {{
    background-color: rgba(14, 19, 36, 220);
    border: 1px solid rgba(120, 140, 200, 50);
    border-radius: 8px;
}}
QListWidget::item:selected, QTableView::item:selected {{
    background-color: {accent};
    color: #06091A;
}}

QTabWidget::pane {{
    border: 1px solid rgba(120, 140, 200, 50);
    border-radius: 8px;
    background: rgba(14, 19, 36, 200);
}}
QTabBar::tab {{
    background: rgba(20, 27, 49, 220);
    color: #BFC8E3;
    padding: 8px 14px;
    border-top-left-radius: 8px;
    border-top-right-radius: 8px;
    margin-right: 2px;
}}
QTabBar::tab:selected {{
    background: {accent};
    color: #06091A;
}}

QDockWidget {{
    titlebar-close-icon: none;
    titlebar-normal-icon: none;
}}
QDockWidget::title {{
    background: rgba(16, 22, 42, 240);
    padding: 6px;
    border-bottom: 1px solid {accent};
}}

QScrollBar:vertical {{
    background: rgba(11, 16, 32, 250);
    width: 10px;
    margin: 0;
}}
QScrollBar::handle:vertical {{
    background: rgba(120, 140, 200, 120);
    border-radius: 5px;
}}
QScrollBar::add-line, QScrollBar::sub-line {{
    background: none;
    height: 0;
}}

QLabel#TitleLabel {{
    font-size: 22px;
    font-weight: 700;
    color: {accent};
}}
QLabel#SubtitleLabel {{
    color: #B7C0DC;
}}
"""


def stylesheet(accent: str = "#00E5FF") -> str:
    return TEMPLATE.format(accent=accent)
