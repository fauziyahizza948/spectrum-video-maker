"""User settings page."""

from __future__ import annotations

from PyQt6.QtCore import pyqtSignal
from PyQt6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDoubleSpinBox,
    QFormLayout,
    QGroupBox,
    QLabel,
    QPushButton,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)

from ...core import cache
from ...core import settings as user_settings
from ...core.settings import Settings


class SettingsPage(QWidget):
    settings_changed = pyqtSignal(object)  # Settings

    def __init__(self, settings: Settings, parent=None) -> None:
        super().__init__(parent)
        self.settings = settings

        root = QVBoxLayout(self)
        root.setContentsMargins(16, 16, 16, 16)
        title = QLabel("Settings")
        title.setObjectName("TitleLabel")
        root.addWidget(title)

        appearance = QGroupBox("Appearance")
        af = QFormLayout(appearance)
        self.theme_combo = QComboBox()
        self.theme_combo.addItems(["dark", "darker"])
        self.theme_combo.setCurrentText(settings.theme)
        self.theme_combo.currentTextChanged.connect(self._save)
        af.addRow("Theme", self.theme_combo)
        self.accent = QComboBox()
        self.accent.addItems(["#00E5FF", "#FF4D8D", "#9D7BFF", "#22D88F", "#FFC857"])
        if settings.accent_color not in [self.accent.itemText(i) for i in range(self.accent.count())]:
            self.accent.addItem(settings.accent_color)
        self.accent.setCurrentText(settings.accent_color)
        self.accent.currentTextChanged.connect(self._save)
        af.addRow("Accent color", self.accent)
        root.addWidget(appearance)

        perf = QGroupBox("Performance")
        pf = QFormLayout(perf)
        self.gpu = QCheckBox("Enable GPU acceleration")
        self.gpu.setChecked(settings.gpu_acceleration)
        self.gpu.toggled.connect(self._save)
        pf.addRow(self.gpu)
        self.encoder = QComboBox()
        self.encoder.addItems(["auto", "h264_nvenc", "h264_qsv", "h264_amf", "libx264", "libx265"])
        idx = self.encoder.findText(settings.preferred_encoder)
        self.encoder.setCurrentIndex(idx if idx >= 0 else 0)
        self.encoder.currentTextChanged.connect(self._save)
        pf.addRow("Preferred encoder", self.encoder)
        self.threads = QSpinBox()
        self.threads.setRange(0, 64)
        self.threads.setValue(settings.threads)
        self.threads.valueChanged.connect(self._save)
        pf.addRow("Threads (0=auto)", self.threads)
        self.low_ram = QCheckBox("Low-RAM mode (smaller buffers)")
        self.low_ram.setChecked(settings.low_ram_mode)
        self.low_ram.toggled.connect(self._save)
        pf.addRow(self.low_ram)
        root.addWidget(perf)

        cache_box = QGroupBox("Cache")
        cf = QFormLayout(cache_box)
        self.cache_quota = QDoubleSpinBox()
        self.cache_quota.setRange(0.5, 200.0)
        self.cache_quota.setValue(settings.cache_max_gb)
        self.cache_quota.setSuffix(" GB")
        self.cache_quota.valueChanged.connect(self._save)
        cf.addRow("Max cache size", self.cache_quota)
        self.cache_label = QLabel()
        cf.addRow("Current usage", self.cache_label)
        clear_btn = QPushButton("Clear cache now")
        clear_btn.clicked.connect(self._clear_cache)
        cf.addRow(clear_btn)
        root.addWidget(cache_box)

        root.addStretch(1)
        self._refresh_cache_stats()

    def _save(self) -> None:
        self.settings.theme = self.theme_combo.currentText()
        self.settings.accent_color = self.accent.currentText()
        self.settings.gpu_acceleration = self.gpu.isChecked()
        self.settings.preferred_encoder = self.encoder.currentText()
        self.settings.threads = int(self.threads.value())
        self.settings.low_ram_mode = self.low_ram.isChecked()
        self.settings.cache_max_gb = float(self.cache_quota.value())
        user_settings.save(self.settings)
        self.settings_changed.emit(self.settings)

    def _refresh_cache_stats(self) -> None:
        s = cache.stats()
        self.cache_label.setText(f"{s.total_gb:.2f} GB across {s.entries} files")

    def _clear_cache(self) -> None:
        cache.clear()
        self._refresh_cache_stats()
