"""Waveform display widget."""
from __future__ import annotations

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor, QPainter, QPen
from PyQt6.QtWidgets import QWidget


class WaveformWidget(QWidget):
    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setObjectName("Card")
        self.setMinimumHeight(110)
        self._peaks = None  # ndarray shape (n, 2)
        self._color = QColor("#7c5cff")
        self._bg = QColor("#1d2140")

    def set_peaks(self, peaks) -> None:
        self._peaks = peaks
        self.update()

    def clear(self) -> None:
        self._peaks = None
        self.update()

    def paintEvent(self, event) -> None:  # noqa: N802
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.fillRect(self.rect(), self._bg)
        if self._peaks is None or self._peaks.shape[0] == 0:
            painter.setPen(QColor("#8b8fb7"))
            painter.drawText(
                self.rect(),
                Qt.AlignmentFlag.AlignCenter,
                "No audio loaded",
            )
            painter.end()
            return

        w = self.width()
        h = self.height()
        mid = h / 2
        pen = QPen(self._color, 1)
        painter.setPen(pen)
        n = self._peaks.shape[0]
        for i in range(min(n, w)):
            x = int(i / n * w)
            mn, mx = self._peaks[i, 0], self._peaks[i, 1]
            y0 = int(mid - mx * mid * 0.9)
            y1 = int(mid - mn * mid * 0.9)
            painter.drawLine(x, y0, x, y1)
        painter.end()
