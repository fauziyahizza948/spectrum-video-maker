"""AI tools page (upscale / denoise / interpolate quick actions)."""

from __future__ import annotations

from PyQt6.QtCore import pyqtSignal
from PyQt6.QtWidgets import (
    QDoubleSpinBox,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)


class AIToolsPage(QWidget):
    apply_upscale = pyqtSignal(float)
    apply_denoise = pyqtSignal(int)
    apply_interpolate = pyqtSignal(int)

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        root = QVBoxLayout(self)
        root.setContentsMargins(16, 16, 16, 16)
        title = QLabel("AI Enhancement Tools")
        title.setObjectName("TitleLabel")
        root.addWidget(title)
        sub = QLabel(
            "These actions are applied during export. Real-ESRGAN / RIFE / GFPGAN "
            "models must be installed separately (see the Settings → AI page)."
        )
        sub.setObjectName("SubtitleLabel")
        sub.setWordWrap(True)
        root.addWidget(sub)

        # Upscale
        up = QGroupBox("Upscale")
        ul = QHBoxLayout(up)
        self.up_scale = QDoubleSpinBox()
        self.up_scale.setRange(1.0, 4.0)
        self.up_scale.setSingleStep(0.5)
        self.up_scale.setValue(2.0)
        btn = QPushButton("Apply upscale")
        btn.clicked.connect(lambda: self.apply_upscale.emit(float(self.up_scale.value())))
        ul.addWidget(QLabel("Scale factor"))
        ul.addWidget(self.up_scale)
        ul.addStretch(1)
        ul.addWidget(btn)
        root.addWidget(up)

        # Denoise
        dn = QGroupBox("Denoise / Sharpen")
        dl = QHBoxLayout(dn)
        self.dn_strength = QSpinBox()
        self.dn_strength.setRange(1, 20)
        self.dn_strength.setValue(7)
        dn_btn = QPushButton("Apply denoise")
        dn_btn.clicked.connect(lambda: self.apply_denoise.emit(int(self.dn_strength.value())))
        dl.addWidget(QLabel("Strength"))
        dl.addWidget(self.dn_strength)
        dl.addStretch(1)
        dl.addWidget(dn_btn)
        root.addWidget(dn)

        # Interpolation
        it = QGroupBox("Frame Interpolation (RIFE / Optical Flow)")
        il = QHBoxLayout(it)
        self.factor = QSpinBox()
        self.factor.setRange(2, 8)
        self.factor.setValue(2)
        it_btn = QPushButton("Apply interpolation")
        it_btn.clicked.connect(lambda: self.apply_interpolate.emit(int(self.factor.value())))
        il.addWidget(QLabel("Factor"))
        il.addWidget(self.factor)
        il.addStretch(1)
        il.addWidget(it_btn)
        root.addWidget(it)
        root.addStretch(1)
