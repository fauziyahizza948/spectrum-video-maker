"""Drag-and-drop file zone widget."""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QDragEnterEvent, QDropEvent
from PyQt6.QtWidgets import QFrame, QLabel, QVBoxLayout


class DropZone(QFrame):
    """A styled frame that emits :py:attr:`files_dropped` for accepted files."""

    files_dropped = pyqtSignal(list)

    SUPPORTED = {".mp4", ".mkv", ".avi", ".mov", ".webm", ".flv", ".gif",
                 ".mp3", ".wav", ".flac", ".ogg", ".aac", ".m4a"}

    def __init__(self, label: str = "Drag & drop video / audio here", parent=None) -> None:
        super().__init__(parent)
        self.setAcceptDrops(True)
        self.setObjectName("Card")
        self.setMinimumHeight(180)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        title = QLabel(label, self)
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setObjectName("TitleLabel")
        layout.addWidget(title)
        hint = QLabel("or click to browse", self)
        hint.setAlignment(Qt.AlignmentFlag.AlignCenter)
        hint.setObjectName("SubtitleLabel")
        layout.addWidget(hint)
        self._on_click: Callable[[], None] | None = None

    def set_click_handler(self, handler: Callable[[], None]) -> None:
        self._on_click = handler

    def mouseReleaseEvent(self, event):  # type: ignore[override]
        if self._on_click and event.button() == Qt.MouseButton.LeftButton:
            self._on_click()
        super().mouseReleaseEvent(event)

    def dragEnterEvent(self, event: QDragEnterEvent) -> None:  # type: ignore[override]
        if event.mimeData().hasUrls():
            event.acceptProposedAction()

    def dropEvent(self, event: QDropEvent) -> None:  # type: ignore[override]
        paths: list[str] = []
        for url in event.mimeData().urls():
            local = url.toLocalFile()
            if not local:
                continue
            if Path(local).suffix.lower() in self.SUPPORTED:
                paths.append(local)
        if paths:
            self.files_dropped.emit(paths)
