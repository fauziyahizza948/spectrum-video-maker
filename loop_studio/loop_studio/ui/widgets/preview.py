"""Realtime video preview widget with frame-accurate scrubbing.

Uses OpenCV under the hood (no QtMultimedia codec assumptions) and renders
into a ``QLabel`` so the widget works identically across platforms.
"""

from __future__ import annotations

import contextlib
from pathlib import Path

from PyQt6.QtCore import Qt, QTimer, pyqtSignal
from PyQt6.QtGui import QImage, QPixmap
from PyQt6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QSlider,
    QVBoxLayout,
)


class PreviewWidget(QFrame):
    position_changed = pyqtSignal(int)  # current frame index
    playback_toggled = pyqtSignal(bool)

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setObjectName("Card")
        self.setMinimumHeight(360)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(8)

        self.canvas = QLabel(self)
        self.canvas.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.canvas.setMinimumHeight(280)
        self.canvas.setStyleSheet("background-color: #06091A; border-radius: 12px;")
        layout.addWidget(self.canvas, stretch=1)

        controls = QHBoxLayout()
        self.play_button = QPushButton("▶ Play")
        self.play_button.setObjectName("PrimaryButton")
        self.play_button.clicked.connect(self._toggle)
        controls.addWidget(self.play_button)

        self.slider = QSlider(Qt.Orientation.Horizontal)
        self.slider.setRange(0, 0)
        self.slider.valueChanged.connect(self._on_slider)
        controls.addWidget(self.slider, stretch=1)

        self.time_label = QLabel("--:-- / --:--")
        self.time_label.setObjectName("SubtitleLabel")
        controls.addWidget(self.time_label)
        layout.addLayout(controls)

        self._cap = None
        self._fps = 30.0
        self._total = 0
        self._playing = False
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._advance)

    # ------------------------------------------------------------------ public
    def load(self, path: str | Path) -> bool:
        self._close()
        try:
            import cv2  # type: ignore
        except Exception:
            return False
        cap = cv2.VideoCapture(str(path))
        if not cap.isOpened():
            return False
        self._cap = cap
        self._fps = float(cap.get(cv2.CAP_PROP_FPS) or 30.0) or 30.0
        self._total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
        self.slider.setRange(0, max(0, self._total - 1))
        self.slider.setValue(0)
        self._show_frame(0)
        return True

    def play(self) -> None:
        if not self._cap:
            return
        self._playing = True
        self.play_button.setText("⏸ Pause")
        self.playback_toggled.emit(True)
        self._timer.start(max(10, int(1000.0 / self._fps)))

    def pause(self) -> None:
        self._playing = False
        self.play_button.setText("▶ Play")
        self.playback_toggled.emit(False)
        self._timer.stop()

    def seek(self, frame: int) -> None:
        if not self._cap:
            return
        self.slider.blockSignals(True)
        self.slider.setValue(max(0, min(self._total - 1, frame)))
        self.slider.blockSignals(False)
        self._show_frame(self.slider.value())

    # ----------------------------------------------------------------- private
    def _toggle(self) -> None:
        if self._playing:
            self.pause()
        else:
            self.play()

    def _on_slider(self, value: int) -> None:
        if not self._cap:
            return
        if not self._playing:
            self._show_frame(value)

    def _advance(self) -> None:
        if not self._cap:
            return
        nxt = self.slider.value() + 1
        if nxt >= self._total:
            nxt = 0
        self.slider.blockSignals(True)
        self.slider.setValue(nxt)
        self.slider.blockSignals(False)
        self._show_frame(nxt)

    def _show_frame(self, index: int) -> None:
        if not self._cap:
            return
        try:
            import cv2  # type: ignore
        except Exception:
            return
        self._cap.set(cv2.CAP_PROP_POS_FRAMES, index)
        ok, frame = self._cap.read()
        if not ok or frame is None:
            return
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        h, w, _ = rgb.shape
        img = QImage(rgb.data, w, h, w * 3, QImage.Format.Format_RGB888)
        pix = QPixmap.fromImage(img).scaled(
            self.canvas.width(),
            self.canvas.height(),
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation,
        )
        self.canvas.setPixmap(pix)
        cur = index / self._fps
        total = (self._total - 1) / self._fps if self._total else 0
        self.time_label.setText(f"{cur:0.2f}s / {total:0.2f}s")
        self.position_changed.emit(index)

    def _close(self) -> None:
        if self._cap:
            with contextlib.suppress(Exception):
                self._cap.release()
            self._cap = None
        self.pause()
