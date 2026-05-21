"""Dashboard: drop zone + recent projects + dependency / hardware status."""

from __future__ import annotations

from pathlib import Path

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import (
    QFileDialog,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from ...core import dependency
from ...core.project import ProjectManager
from ...core.settings import Settings
from ..widgets.drag_drop import DropZone
from ..widgets.hardware_monitor import HardwareMonitor


class DashboardPage(QWidget):
    open_video = pyqtSignal(str)
    open_project = pyqtSignal(str)

    def __init__(self, settings: Settings, parent=None) -> None:
        super().__init__(parent)
        self.settings = settings
        self.manager = ProjectManager()

        root = QVBoxLayout(self)
        root.setContentsMargins(20, 16, 20, 16)
        root.setSpacing(16)

        title = QLabel("AI Loop Studio")
        title.setObjectName("TitleLabel")
        subtitle = QLabel("Seamless looping, GPU rendering, AI enhancement & live streaming")
        subtitle.setObjectName("SubtitleLabel")
        root.addWidget(title)
        root.addWidget(subtitle)

        # Drop zone
        self.dropzone = DropZone()
        self.dropzone.set_click_handler(self._browse)
        self.dropzone.files_dropped.connect(self._on_files)
        root.addWidget(self.dropzone)

        # Three-column section: recent / dependencies / hardware
        cols = QHBoxLayout()
        cols.setSpacing(16)
        root.addLayout(cols, stretch=1)

        # Recent projects
        recent_card = QFrame()
        recent_card.setObjectName("Card")
        rc_layout = QVBoxLayout(recent_card)
        rc_layout.addWidget(self._heading("Recent projects"))
        self.recent_list = QListWidget()
        self.recent_list.itemDoubleClicked.connect(self._open_recent)
        rc_layout.addWidget(self.recent_list)
        cols.addWidget(recent_card, stretch=1)
        self._reload_recent()

        # Dependencies
        dep_card = QFrame()
        dep_card.setObjectName("Card")
        dl = QVBoxLayout(dep_card)
        dl.addWidget(self._heading("Runtime check"))
        self.dep_scroll = QScrollArea()
        self.dep_scroll.setWidgetResizable(True)
        self.dep_inner = QWidget()
        self.dep_inner_layout = QVBoxLayout(self.dep_inner)
        self.dep_inner_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        self.dep_scroll.setWidget(self.dep_inner)
        dl.addWidget(self.dep_scroll)
        cols.addWidget(dep_card, stretch=1)
        self._populate_deps()

        # Hardware monitor
        self.monitor = HardwareMonitor()
        cols.addWidget(self.monitor, stretch=1)

    def _heading(self, text: str) -> QLabel:
        lbl = QLabel(text)
        lbl.setObjectName("TitleLabel")
        return lbl

    def _populate_deps(self) -> None:
        for status in dependency.check_all():
            row = QFrame()
            grid = QGridLayout(row)
            grid.setContentsMargins(0, 0, 0, 0)
            badge = "✓" if status.available else "✗"
            color = "#22D88F" if status.available else ("#9BB0DD" if status.detail == "Optional" else "#FF6E6E")
            lbl = QLabel(f"<span style='color:{color}; font-weight:700;'>{badge}</span>  <b>{status.name}</b>")
            lbl.setTextFormat(Qt.TextFormat.RichText)
            grid.addWidget(lbl, 0, 0)
            detail = QLabel(status.detail or status.install_hint)
            detail.setObjectName("SubtitleLabel")
            detail.setWordWrap(True)
            grid.addWidget(detail, 1, 0)
            self.dep_inner_layout.addWidget(row)

    def _reload_recent(self) -> None:
        self.recent_list.clear()
        for p in self.manager.list_recent():
            item = QListWidgetItem(f"{p.stem}\n{p}")
            item.setData(Qt.ItemDataRole.UserRole, str(p))
            self.recent_list.addItem(item)
        if self.recent_list.count() == 0:
            self.recent_list.addItem("No projects yet — drop a video above to get started.")

    def _open_recent(self, item: QListWidgetItem) -> None:
        path = item.data(Qt.ItemDataRole.UserRole)
        if path:
            self.open_project.emit(path)

    def _on_files(self, files: list[str]) -> None:
        for path in files:
            if Path(path).suffix.lower() in {".mp4", ".mkv", ".avi", ".mov", ".webm", ".flv", ".gif"}:
                self.open_video.emit(path)
                return

    def _browse(self) -> None:
        path, _ = QFileDialog.getOpenFileName(
            self,
            "Open video",
            "",
            "Video files (*.mp4 *.mkv *.avi *.mov *.webm *.flv *.gif);;All files (*)",
        )
        if path:
            self.open_video.emit(path)
