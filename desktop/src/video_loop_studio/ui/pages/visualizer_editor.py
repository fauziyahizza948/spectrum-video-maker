"""Music visualizer designer page."""
from __future__ import annotations

from PyQt6.QtCore import QTimer
from PyQt6.QtGui import QColor
from PyQt6.QtWidgets import (
    QColorDialog,
    QComboBox,
    QDoubleSpinBox,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)

from ...core.config import AppConfig
from ...engine.visualizer.spectrum import (
    VisualizerOptions,
    render_bar,
    render_circle,
    render_spectrum,
    render_wave,
)
from ..widgets.card import Card
from ..widgets.video_preview import VideoPreview

STYLES = ("spectrum", "bar", "circle", "wave")


class VisualizerEditorPage(QWidget):
    def __init__(self, config: AppConfig, parent=None) -> None:
        super().__init__(parent)
        self.config = config

        layout = QHBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(18)

        # Controls
        left = QVBoxLayout()
        left.setSpacing(14)
        left.addWidget(self._build_controls())
        left.addStretch(1)

        # Preview
        right = QVBoxLayout()
        right.setSpacing(14)
        self.preview = VideoPreview()
        right.addWidget(self.preview, 1)
        info = QLabel(
            "Live preview is driven by a synthesised waveform. Hook this page to the audio editor "
            "to render with the loaded track's real FFT magnitudes."
        )
        info.setObjectName("Muted")
        info.setWordWrap(True)
        right.addWidget(info)

        layout.addLayout(left, 4)
        layout.addLayout(right, 6)

        # Animate the preview to demonstrate the visualizer.
        self._phase = 0.0
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._tick)
        self._timer.start(40)

    # ----- controls --------------------------------------------------------
    def _build_controls(self) -> Card:
        card = Card("Visualizer designer")
        form = QFormLayout()

        self.style_combo = QComboBox()
        self.style_combo.addItems(STYLES)
        form.addRow("Style", self.style_combo)

        self.bars_spin = QSpinBox()
        self.bars_spin.setRange(8, 256)
        self.bars_spin.setValue(64)
        form.addRow("Bars / segments", self.bars_spin)

        self.sensitivity_spin = QDoubleSpinBox()
        self.sensitivity_spin.setRange(0.1, 5.0)
        self.sensitivity_spin.setSingleStep(0.1)
        self.sensitivity_spin.setValue(1.5)
        form.addRow("Sensitivity", self.sensitivity_spin)

        accent_row = QHBoxLayout()
        self.accent_label = QLabel()
        self.accent_label.setFixedSize(28, 18)
        self.accent_label.setStyleSheet("background: #7c5cff; border-radius: 4px;")
        accent_btn = QPushButton("Pick accent…")
        accent_btn.clicked.connect(self._pick_color)
        accent_row.addWidget(self.accent_label)
        accent_row.addWidget(accent_btn)
        accent_row.addStretch(1)
        form.addRow("Accent", accent_row)

        card.add_layout(form)
        return card

    def _pick_color(self) -> None:
        color = QColorDialog.getColor(QColor("#7c5cff"), self, "Pick accent color")
        if color.isValid():
            self.accent_label.setStyleSheet(
                f"background: {color.name()}; border-radius: 4px;"
            )

    # ----- preview ---------------------------------------------------------
    def _tick(self) -> None:
        import numpy as np

        n = int(self.bars_spin.value())
        self._phase += 0.07
        # Synthesise a smooth-but-lively magnitude vector.
        base = (np.sin(np.linspace(0, 4 * np.pi, n) + self._phase) + 1.0) / 2.0
        jitter = (np.random.RandomState(int(self._phase * 100) & 0xFFFF).rand(n) - 0.5) * 0.2
        magnitudes = np.clip(base + jitter, 0.0, 1.0).astype("float32")

        style = self.style_combo.currentText()
        # Parse accent color from the swatch's stylesheet.
        raw = self.accent_label.styleSheet()
        accent = (124, 92, 255)
        if "background:" in raw:
            after = raw.split("background:", 1)[1].lstrip().split(";", 1)[0].strip()
            color = QColor(after)
            if color.isValid():
                accent = (color.red(), color.green(), color.blue())

        opts = VisualizerOptions(
            width=960,
            height=320,
            bar_count=n,
            accent_rgb=accent,
            sensitivity=float(self.sensitivity_spin.value()),
        )
        renderer = {
            "spectrum": render_spectrum,
            "bar": render_bar,
            "circle": render_circle,
            "wave": render_wave,
        }.get(style, render_spectrum)
        canvas = renderer(magnitudes, opts)
        self.preview.show_rgba(canvas)
