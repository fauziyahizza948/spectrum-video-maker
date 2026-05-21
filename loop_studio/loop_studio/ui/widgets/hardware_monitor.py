"""Dashboard widget showing CPU/RAM/GPU usage updated at 1 Hz."""

from __future__ import annotations

from PyQt6.QtCore import QTimer
from PyQt6.QtWidgets import QFrame, QGridLayout, QLabel, QProgressBar, QVBoxLayout

from ...core import hardware


class HardwareMonitor(QFrame):
    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setObjectName("Card")
        layout = QVBoxLayout(self)
        title = QLabel("System Monitor")
        title.setObjectName("TitleLabel")
        layout.addWidget(title)
        grid = QGridLayout()
        layout.addLayout(grid)

        self.cpu_bar = QProgressBar()
        self.cpu_bar.setRange(0, 100)
        self.ram_bar = QProgressBar()
        self.ram_bar.setRange(0, 100)
        self.gpu_bar = QProgressBar()
        self.gpu_bar.setRange(0, 100)
        self.gpu_bar.setFormat("GPU: N/A")
        self.vram_bar = QProgressBar()
        self.vram_bar.setRange(0, 100)
        self.vram_bar.setFormat("VRAM: N/A")

        grid.addWidget(QLabel("CPU"), 0, 0)
        grid.addWidget(self.cpu_bar, 0, 1)
        grid.addWidget(QLabel("RAM"), 1, 0)
        grid.addWidget(self.ram_bar, 1, 1)
        grid.addWidget(QLabel("GPU"), 2, 0)
        grid.addWidget(self.gpu_bar, 2, 1)
        grid.addWidget(QLabel("VRAM"), 3, 0)
        grid.addWidget(self.vram_bar, 3, 1)

        self.status_label = QLabel("Status: OK")
        layout.addWidget(self.status_label)

        self._timer = QTimer(self)
        self._timer.timeout.connect(self._refresh)
        self._timer.start(1000)
        self._refresh()

    def _refresh(self) -> None:
        snap = hardware.snapshot()
        self.cpu_bar.setValue(int(snap.cpu_percent))
        self.cpu_bar.setFormat(f"CPU: {snap.cpu_percent:.0f}%")
        self.ram_bar.setValue(int(snap.ram_percent))
        self.ram_bar.setFormat(
            f"RAM: {snap.ram_percent:.0f}% ({snap.ram_used_gb:.1f}/{snap.ram_total_gb:.1f} GB)"
        )
        if snap.gpu_percent is not None:
            self.gpu_bar.setValue(int(snap.gpu_percent))
            self.gpu_bar.setFormat(f"GPU: {snap.gpu_percent:.0f}% ({snap.gpu_name})")
        if snap.vram_total_mb:
            used = snap.vram_used_mb or 0
            pct = (used / snap.vram_total_mb) * 100
            self.vram_bar.setValue(int(pct))
            self.vram_bar.setFormat(f"VRAM: {used:.0f}/{snap.vram_total_mb:.0f} MB")
        warn = snap.warning_level()
        text = {"ok": "System OK", "warn": "Heavy load", "danger": "Critical -- reduce settings"}[warn]
        self.status_label.setText(f"Status: {text}")
