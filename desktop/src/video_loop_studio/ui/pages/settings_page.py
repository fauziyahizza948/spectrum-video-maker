"""Settings page: theme, encoder preference, cache, dependency status."""
from __future__ import annotations

from PyQt6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPushButton,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)

from ...core.config import AppConfig, save_config
from ...core.dependencies import check_all
from ...engine.export.encoder_detect import available_video_encoders
from ...utils.cache import clean_old, purge_all
from ...utils.paths import app_data_dir, cache_dir, logs_dir
from ..widgets.card import Card


class SettingsPage(QWidget):
    def __init__(self, config: AppConfig, parent=None) -> None:
        super().__init__(parent)
        self.config = config

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(14)

        # Encoder + GPU
        encoder_card = Card("Encoder & GPU")
        form = QFormLayout()

        self.encoder_combo = QComboBox()
        self.encoder_combo.addItem("auto", "auto")
        for enc in available_video_encoders():
            self.encoder_combo.addItem(f"{enc.label} ({enc.name})", enc.name)
        idx = self.encoder_combo.findData(config.preferred_encoder)
        if idx >= 0:
            self.encoder_combo.setCurrentIndex(idx)
        form.addRow("Preferred video encoder", self.encoder_combo)

        self.gpu_check = QCheckBox("Use GPU acceleration when available")
        self.gpu_check.setChecked(config.gpu_acceleration)
        form.addRow(self.gpu_check)

        encoder_card.add_layout(form)
        layout.addWidget(encoder_card)

        # Cache
        cache_card = Card("Cache")
        cform = QFormLayout()
        self.cache_size_spin = QSpinBox()
        self.cache_size_spin.setRange(128, 65536)
        self.cache_size_spin.setSingleStep(128)
        self.cache_size_spin.setSuffix(" MB")
        self.cache_size_spin.setValue(config.cache_size_mb)
        cform.addRow("Soft cache budget", self.cache_size_spin)

        self.autobackup_check = QCheckBox("Auto-backup projects on save")
        self.autobackup_check.setChecked(config.enable_auto_backup)
        cform.addRow(self.autobackup_check)

        cache_card.add_layout(cform)

        cache_row = QHBoxLayout()
        clean_btn = QPushButton("Clean cache > 7 days")
        clean_btn.clicked.connect(self._clean_cache)
        purge_btn = QPushButton("Purge all cache")
        purge_btn.setObjectName("Danger")
        purge_btn.clicked.connect(self._purge_cache)
        cache_row.addWidget(clean_btn)
        cache_row.addWidget(purge_btn)
        cache_row.addStretch(1)
        cache_card.add_layout(cache_row)
        layout.addWidget(cache_card)

        # Paths
        paths_card = Card("Application paths")
        paths_form = QFormLayout()
        paths_form.addRow("Data", QLabel(str(app_data_dir())))
        paths_form.addRow("Cache", QLabel(str(cache_dir())))
        paths_form.addRow("Logs", QLabel(str(logs_dir())))
        paths_card.add_layout(paths_form)
        layout.addWidget(paths_card)

        # Dependencies
        layout.addWidget(self._build_dependencies_card())
        layout.addStretch(1)

        # Save
        save_row = QHBoxLayout()
        save_btn = QPushButton("Save settings")
        save_btn.setObjectName("Primary")
        save_btn.clicked.connect(self._save)
        save_row.addStretch(1)
        save_row.addWidget(save_btn)
        layout.addLayout(save_row)

    # ----- dependencies ----------------------------------------------------
    def _build_dependencies_card(self) -> Card:
        card = Card("Detected dependencies")
        for dep in check_all():
            row = QHBoxLayout()
            row.addWidget(QLabel(dep.name))
            status = QLabel("OK" if dep.available else "missing")
            status.setObjectName("Accent" if dep.available else "Muted")
            row.addStretch(1)
            row.addWidget(QLabel(dep.version or ""))
            row.addWidget(status)
            card.add_layout(row)
        return card

    # ----- actions ---------------------------------------------------------
    def _clean_cache(self) -> None:
        bytes_ = clean_old(days=7)
        QMessageBox.information(self, "Cache cleaned", f"Freed {bytes_ / 1024 / 1024:.1f} MB.")

    def _purge_cache(self) -> None:
        purge_all()
        QMessageBox.information(self, "Cache purged", "All cached frames and thumbnails removed.")

    def _save(self) -> None:
        self.config.preferred_encoder = self.encoder_combo.currentData() or "auto"
        self.config.gpu_acceleration = self.gpu_check.isChecked()
        self.config.cache_size_mb = self.cache_size_spin.value()
        self.config.enable_auto_backup = self.autobackup_check.isChecked()
        save_config(self.config)
        QMessageBox.information(self, "Saved", "Settings saved.")
