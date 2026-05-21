"""Music visualizer configuration page (no live audio preview yet)."""

from __future__ import annotations

from PyQt6.QtGui import QColor
from PyQt6.QtWidgets import (
    QColorDialog,
    QComboBox,
    QDoubleSpinBox,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from ...core.project import Project

KINDS = [
    ("spectrum", "Spectrum"),
    ("bar", "Bar"),
    ("wave", "Wave"),
    ("circle", "Circle"),
    ("particle", "Particle (beta)"),
]

POSITIONS = [
    ("bottom", "Bottom"),
    ("top", "Top"),
    ("center", "Center"),
    ("fullscreen", "Fullscreen"),
]


class VisualizerPage(QWidget):
    def __init__(self, project: Project, parent=None) -> None:
        super().__init__(parent)
        self.project = project
        root = QVBoxLayout(self)
        root.setContentsMargins(16, 16, 16, 16)
        title = QLabel("Music Visualizer")
        title.setObjectName("TitleLabel")
        root.addWidget(title)

        box = QGroupBox("Settings")
        form = QFormLayout(box)
        self.enabled = QComboBox()
        self.enabled.addItems(["Disabled", "Enabled"])
        self.enabled.currentIndexChanged.connect(self._save)
        form.addRow("Status", self.enabled)

        self.kind = QComboBox()
        for k, label in KINDS:
            self.kind.addItem(label, k)
        self.kind.currentIndexChanged.connect(self._save)
        form.addRow("Type", self.kind)

        self.position = QComboBox()
        for k, label in POSITIONS:
            self.position.addItem(label, k)
        self.position.currentIndexChanged.connect(self._save)
        form.addRow("Position", self.position)

        color_row = QHBoxLayout()
        self.color_label = QLabel()
        self.color_label.setFixedSize(80, 26)
        self.color_label.setStyleSheet("border-radius:6px; background:#00E5FF;")
        self.color_button = QPushButton("Pick color…")
        self.color_button.clicked.connect(self._pick_color)
        color_row.addWidget(self.color_label)
        color_row.addWidget(self.color_button)
        color_row.addStretch(1)
        form.addRow("Color", color_row)

        self.intensity = QDoubleSpinBox()
        self.intensity.setRange(0.1, 4.0)
        self.intensity.setSingleStep(0.1)
        self.intensity.setValue(1.0)
        self.intensity.valueChanged.connect(self._save)
        form.addRow("Intensity", self.intensity)

        root.addWidget(box)
        root.addStretch(1)
        self._sync()

    def set_project(self, project: Project) -> None:
        self.project = project
        self._sync()

    def _sync(self) -> None:
        v = self.project.visualizer
        self.enabled.setCurrentIndex(1 if v.enabled else 0)
        idx = next((i for i, (k, _) in enumerate(KINDS) if k == v.kind), 0)
        self.kind.setCurrentIndex(idx)
        idx = next((i for i, (k, _) in enumerate(POSITIONS) if k == v.position), 0)
        self.position.setCurrentIndex(idx)
        self.color_label.setStyleSheet(f"border-radius:6px; background:{v.color};")
        self.intensity.setValue(v.intensity)

    def _save(self) -> None:
        v = self.project.visualizer
        v.enabled = self.enabled.currentIndex() == 1
        v.kind = self.kind.currentData() or "spectrum"
        v.position = self.position.currentData() or "bottom"
        v.intensity = float(self.intensity.value())

    def _pick_color(self) -> None:
        col = QColorDialog.getColor(QColor(self.project.visualizer.color), self, "Pick visualizer color")
        if col.isValid():
            hexstr = col.name()
            self.project.visualizer.color = hexstr
            self.color_label.setStyleSheet(f"border-radius:6px; background:{hexstr};")
