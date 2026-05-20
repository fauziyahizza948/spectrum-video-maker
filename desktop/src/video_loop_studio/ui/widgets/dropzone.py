"""Drag-and-drop file selector."""
from __future__ import annotations

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QDragEnterEvent, QDropEvent
from PyQt6.QtWidgets import QFileDialog, QLabel, QPushButton, QVBoxLayout, QWidget


class DropZone(QWidget):
    filesDropped = pyqtSignal(list)

    def __init__(
        self,
        title: str = "Drop files here",
        subtitle: str = "or click to browse",
        accept_extensions: tuple[str, ...] | None = None,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self.accept_extensions = accept_extensions
        self.setAcceptDrops(True)
        self.setObjectName("Card")
        self.setMinimumHeight(140)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 18, 24, 18)
        layout.setSpacing(6)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.title = QLabel(title)
        self.title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.title.setObjectName("H2")
        layout.addWidget(self.title)

        self.subtitle = QLabel(subtitle)
        self.subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.subtitle.setObjectName("Muted")
        layout.addWidget(self.subtitle)

        self.browse_btn = QPushButton("Browse files…")
        self.browse_btn.clicked.connect(self._browse)
        layout.addWidget(self.browse_btn, alignment=Qt.AlignmentFlag.AlignCenter)

    # ----- DnD -------------------------------------------------------------
    def dragEnterEvent(self, ev: QDragEnterEvent) -> None:  # noqa: N802
        if ev.mimeData().hasUrls():
            ev.acceptProposedAction()
        else:
            ev.ignore()

    def dropEvent(self, ev: QDropEvent) -> None:  # noqa: N802
        paths = [u.toLocalFile() for u in ev.mimeData().urls() if u.isLocalFile()]
        paths = self._filter(paths)
        if paths:
            self.filesDropped.emit(paths)

    def _filter(self, paths: list[str]) -> list[str]:
        if not self.accept_extensions:
            return paths
        ext = tuple(e.lower().lstrip(".") for e in self.accept_extensions)
        out: list[str] = []
        for p in paths:
            if p.lower().rsplit(".", 1)[-1] in ext:
                out.append(p)
        return out

    def _browse(self) -> None:
        if self.accept_extensions:
            filt = "Files (" + " ".join(f"*.{e.lstrip('.')}" for e in self.accept_extensions) + ")"
        else:
            filt = "All files (*)"
        files, _ = QFileDialog.getOpenFileNames(self, "Select files", "", filt)
        if files:
            self.filesDropped.emit(files)
