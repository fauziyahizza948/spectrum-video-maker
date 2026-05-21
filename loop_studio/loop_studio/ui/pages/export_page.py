"""Export configuration + preset selection."""

from __future__ import annotations

from PyQt6.QtCore import pyqtSignal
from PyQt6.QtWidgets import (
    QComboBox,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)

from ...core.project import Project
from ...export.presets import EXPORT_PRESETS, get_preset


class ExportPage(QWidget):
    export_clicked = pyqtSignal()

    def __init__(self, project: Project, parent=None) -> None:
        super().__init__(parent)
        self.project = project
        root = QVBoxLayout(self)
        root.setContentsMargins(16, 16, 16, 16)
        title = QLabel("Export")
        title.setObjectName("TitleLabel")
        root.addWidget(title)

        # Preset chooser
        preset_box = QGroupBox("Presets")
        ph = QHBoxLayout(preset_box)
        self.preset_combo = QComboBox()
        for key, p in EXPORT_PRESETS.items():
            self.preset_combo.addItem(f"{p.name} ({p.width}x{p.height} @ {p.fps}fps)", key)
        ph.addWidget(self.preset_combo)
        apply_btn = QPushButton("Apply preset")
        apply_btn.clicked.connect(self._apply_preset)
        ph.addWidget(apply_btn)
        root.addWidget(preset_box)

        # Manual settings
        manual = QGroupBox("Manual settings")
        form = QFormLayout(manual)
        self.codec = QComboBox()
        self.codec.addItems(["h264", "h265", "vp9", "gif"])
        self.codec.currentTextChanged.connect(self._sync)
        form.addRow("Codec", self.codec)

        self.encoder = QComboBox()
        self.encoder.addItems(["auto", "h264_nvenc", "h264_qsv", "h264_amf", "libx264", "libx265"])
        self.encoder.currentTextChanged.connect(self._sync)
        form.addRow("Encoder", self.encoder)

        self.fps = QSpinBox()
        self.fps.setRange(15, 240)
        self.fps.setValue(60)
        self.fps.valueChanged.connect(self._sync)
        form.addRow("FPS", self.fps)

        self.width = QSpinBox()
        self.width.setRange(360, 7680)
        self.width.setValue(1920)
        self.height = QSpinBox()
        self.height.setRange(360, 4320)
        self.height.setValue(1080)
        size = QHBoxLayout()
        size.addWidget(self.width)
        size.addWidget(QLabel("x"))
        size.addWidget(self.height)
        form.addRow("Resolution", size)
        self.width.valueChanged.connect(self._sync)
        self.height.valueChanged.connect(self._sync)

        self.bitrate = QSpinBox()
        self.bitrate.setRange(500, 200000)
        self.bitrate.setSingleStep(500)
        self.bitrate.setValue(12000)
        self.bitrate.setSuffix(" kbps")
        self.bitrate.valueChanged.connect(self._sync)
        form.addRow("Bitrate", self.bitrate)

        self.crf = QSpinBox()
        self.crf.setRange(0, 51)
        self.crf.setValue(18)
        self.crf.valueChanged.connect(self._sync)
        form.addRow("CRF / CQ", self.crf)
        root.addWidget(manual)

        actions = QHBoxLayout()
        self.export_button = QPushButton("Start export →")
        self.export_button.setObjectName("PrimaryButton")
        self.export_button.clicked.connect(self.export_clicked.emit)
        actions.addStretch(1)
        actions.addWidget(self.export_button)
        root.addLayout(actions)
        root.addStretch(1)
        self.set_project(project)

    def set_project(self, project: Project) -> None:
        self.project = project
        self.codec.setCurrentText(project.export.codec)
        idx = self.encoder.findText(project.export.encoder)
        self.encoder.setCurrentIndex(idx if idx >= 0 else 0)
        self.fps.setValue(project.export.fps)
        self.width.setValue(project.export.width)
        self.height.setValue(project.export.height)
        self.bitrate.setValue(project.export.bitrate_kbps)
        self.crf.setValue(project.export.crf)

    def _sync(self) -> None:
        self.project.export.codec = self.codec.currentText()
        self.project.export.encoder = self.encoder.currentText()
        self.project.export.fps = int(self.fps.value())
        self.project.export.width = int(self.width.value())
        self.project.export.height = int(self.height.value())
        self.project.export.bitrate_kbps = int(self.bitrate.value())
        self.project.export.crf = int(self.crf.value())

    def _apply_preset(self) -> None:
        key = self.preset_combo.currentData()
        p = get_preset(key)
        self.project.export.width = p.width
        self.project.export.height = p.height
        self.project.export.fps = p.fps
        self.project.export.codec = p.codec
        self.project.export.container = p.container
        self.project.export.bitrate_kbps = p.bitrate_kbps
        self.project.export.crf = p.crf
        self.set_project(self.project)
