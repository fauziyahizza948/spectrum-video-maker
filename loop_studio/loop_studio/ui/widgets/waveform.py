"""Static waveform thumbnail widget."""

from __future__ import annotations

import numpy as np
from PyQt6.QtGui import QColor, QPainter, QPen
from PyQt6.QtWidgets import QFrame


class WaveformWidget(QFrame):
    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setMinimumHeight(80)
        self.setObjectName("Card")
        self._samples: np.ndarray | None = None
        self._color = QColor("#00E5FF")

    def set_samples(self, samples: np.ndarray) -> None:
        if samples.ndim == 2:
            samples = samples.mean(axis=1)
        self._samples = samples.astype(np.float32, copy=False)
        self.update()

    def set_color(self, hexstr: str) -> None:
        self._color = QColor(hexstr)
        self.update()

    def paintEvent(self, event) -> None:  # type: ignore[override]
        super().paintEvent(event)
        if self._samples is None or self._samples.size == 0:
            return
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        pen = QPen(self._color)
        pen.setWidth(1)
        painter.setPen(pen)

        w = self.width()
        h = self.height()
        if w <= 0 or h <= 0:
            return
        step = max(1, len(self._samples) // w)
        center = h // 2
        for x in range(w):
            chunk = self._samples[x * step : (x + 1) * step]
            if chunk.size == 0:
                continue
            mx = float(np.max(np.abs(chunk)))
            bar = int(mx * (h * 0.45))
            painter.drawLine(x, center - bar, x, center + bar)
        painter.end()
