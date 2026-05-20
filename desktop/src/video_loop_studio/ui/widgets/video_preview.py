"""Single-frame video preview widget."""
from __future__ import annotations

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QImage, QPainter, QPixmap
from PyQt6.QtWidgets import QLabel


class VideoPreview(QLabel):
    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setObjectName("Card")
        self.setMinimumSize(480, 270)
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setText("No preview")
        self._pixmap: QPixmap | None = None

    def show_frame_bgr(self, frame) -> None:
        """Display a BGR numpy array (cv2 frame)."""
        import numpy as np

        if frame is None:
            self.clear_preview()
            return
        # Convert BGR -> RGB
        rgb = frame[..., ::-1].copy()
        h, w = rgb.shape[:2]
        img = QImage(rgb.data, w, h, w * 3, QImage.Format.Format_RGB888)
        self._pixmap = QPixmap.fromImage(img)
        self.setPixmap(
            self._pixmap.scaled(
                self.size(),
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            )
        )
        _ = np  # silence unused warning when numpy missing

    def show_rgba(self, rgba) -> None:
        h, w = rgba.shape[:2]
        img = QImage(rgba.data, w, h, w * 4, QImage.Format.Format_RGBA8888)
        self._pixmap = QPixmap.fromImage(img)
        self.setPixmap(
            self._pixmap.scaled(
                self.size(),
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            )
        )

    def clear_preview(self) -> None:
        self._pixmap = None
        self.clear()
        self.setText("No preview")

    def resizeEvent(self, event) -> None:  # noqa: N802
        if self._pixmap is not None:
            self.setPixmap(
                self._pixmap.scaled(
                    self.size(),
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation,
                )
            )
        super().resizeEvent(event)

    def paintEvent(self, event) -> None:  # noqa: N802
        if self._pixmap is None:
            painter = QPainter(self)
            painter.fillRect(self.rect(), self.palette().window())
            painter.end()
        super().paintEvent(event)
