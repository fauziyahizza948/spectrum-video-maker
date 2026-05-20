"""Dashboard / home page."""
from __future__ import annotations

from PyQt6.QtCore import Qt, QTimer, pyqtSignal
from PyQt6.QtWidgets import (
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QProgressBar,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from ...core.config import AppConfig
from ...core.dependencies import check_all
from ...core.hardware import snapshot
from ..widgets.card import Card

FEATURE_HIGHLIGHTS = [
    ("Seamless Loop Engine", "AI frame matching + crossfade · zero visible jumps"),
    ("Audio Crossfade", "Equal-power loop · BPM detection · no clicks"),
    ("Music Visualizer", "GPU spectrum / bar / circle / wave · beat reactive"),
    ("GPU Export", "NVENC · QuickSync · AMF · auto-detected"),
    ("Batch Queue", "Multi-thread rendering · resume on crash"),
    ("Live Wallpaper", "MP4 / GIF · transparent · Wallpaper Engine ready"),
]


class DashboardPage(QWidget):
    openVideo = pyqtSignal()
    openExport = pyqtSignal()

    def __init__(self, config: AppConfig, parent=None) -> None:
        super().__init__(parent)
        self.config = config

        scroll = QScrollArea(self)
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QScrollArea.Shape.NoFrame)

        inner = QWidget()
        layout = QVBoxLayout(inner)
        layout.setContentsMargins(28, 24, 28, 24)
        layout.setSpacing(18)

        # Hero
        layout.addWidget(self._build_hero())

        # Hardware + dependency cards.
        row = QHBoxLayout()
        row.setSpacing(18)
        self._hw_card, self._hw_widgets = self._build_hardware_card()
        row.addWidget(self._hw_card, 1)
        row.addWidget(self._build_dependencies_card(), 1)
        layout.addLayout(row)

        # Feature highlights grid.
        layout.addWidget(self._build_features_card())
        layout.addStretch(1)

        scroll.setWidget(inner)
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.addWidget(scroll)

        # Live hardware refresh every 2s.
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._refresh_hardware)
        self._timer.start(2000)
        self._refresh_hardware()

    # ----- hero ------------------------------------------------------------
    def _build_hero(self) -> Card:
        card = Card()
        title = QLabel("Studio video looping seamless berbasis AI")
        title.setObjectName("H1")
        subtitle = QLabel(
            "Frame matching otomatis, crossfade audio anti-click, music visualizer "
            "GPU accelerated, dan export multi-preset siap untuk TikTok / YouTube / "
            "Shorts / Reels / OBS / wallpaper."
        )
        subtitle.setObjectName("Muted")
        subtitle.setWordWrap(True)

        button_row = QHBoxLayout()
        start = QPushButton("Start new loop project")
        start.setObjectName("Primary")
        start.setCursor(Qt.CursorShape.PointingHandCursor)
        start.clicked.connect(self.openVideo.emit)

        export = QPushButton("Open export manager")
        export.setCursor(Qt.CursorShape.PointingHandCursor)
        export.clicked.connect(self.openExport.emit)

        button_row.addWidget(start)
        button_row.addWidget(export)
        button_row.addStretch(1)

        card.add(title)
        card.add(subtitle)
        card.add_layout(button_row)
        return card

    # ----- hardware --------------------------------------------------------
    def _build_hardware_card(self) -> tuple[Card, dict[str, QProgressBar]]:
        card = Card("Hardware monitor")
        bars: dict[str, QProgressBar] = {}
        grid = QGridLayout()
        grid.setHorizontalSpacing(14)
        grid.setVerticalSpacing(8)

        rows = [("CPU", "cpu"), ("RAM", "ram"), ("GPU", "gpu"), ("VRAM", "vram")]
        for i, (label, key) in enumerate(rows):
            grid.addWidget(QLabel(label), i, 0)
            bar = QProgressBar()
            bar.setRange(0, 100)
            bar.setValue(0)
            bars[key] = bar
            grid.addWidget(bar, i, 1)
        card.add_layout(grid)

        self._hw_caption = QLabel("Detecting hardware…")
        self._hw_caption.setObjectName("Muted")
        card.add(self._hw_caption)
        return card, bars

    def _refresh_hardware(self) -> None:
        snap = snapshot()
        bars = self._hw_widgets
        bars["cpu"].setValue(int(snap.cpu_percent))
        bars["ram"].setValue(int(snap.ram_percent))
        if snap.gpu_percent is not None:
            bars["gpu"].setValue(int(snap.gpu_percent))
        else:
            bars["gpu"].setValue(0)
            bars["gpu"].setFormat("n/a")
        if snap.vram_used_mb is not None and snap.vram_total_mb:
            pct = int(100 * snap.vram_used_mb / max(1, snap.vram_total_mb))
            bars["vram"].setValue(pct)
            bars["vram"].setFormat(f"{snap.vram_used_mb} / {snap.vram_total_mb} MB")
        else:
            bars["vram"].setValue(0)
            bars["vram"].setFormat("n/a")
        caption = f"RAM {snap.ram_used_mb}/{snap.ram_total_mb} MB"
        if snap.gpu_name:
            caption += f"  ·  {snap.gpu_name}"
        if snap.gpu_temp_c is not None:
            caption += f"  ·  {snap.gpu_temp_c:.0f}°C"
        self._hw_caption.setText(caption)

    # ----- dependencies ----------------------------------------------------
    def _build_dependencies_card(self) -> Card:
        card = Card("Dependency status")
        report = check_all()
        grid = QGridLayout()
        grid.setColumnStretch(1, 1)
        for i, dep in enumerate(report):
            name = QLabel(dep.name)
            status = QLabel("OK" if dep.available else "missing")
            status.setObjectName("Accent" if dep.available else "Muted")
            version = QLabel(dep.version or "")
            version.setObjectName("Muted")
            grid.addWidget(name, i, 0)
            grid.addWidget(version, i, 1)
            grid.addWidget(status, i, 2)
        card.add_layout(grid)
        return card

    # ----- features --------------------------------------------------------
    def _build_features_card(self) -> Card:
        card = Card("What you can do")
        grid = QGridLayout()
        grid.setHorizontalSpacing(14)
        grid.setVerticalSpacing(10)
        for i, (head, body) in enumerate(FEATURE_HIGHLIGHTS):
            tile = Card()
            tile.add(QLabel(f"<b>{head}</b>"))
            desc = QLabel(body)
            desc.setObjectName("Muted")
            desc.setWordWrap(True)
            tile.add(desc)
            grid.addWidget(tile, i // 3, i % 3)
        card.add_layout(grid)
        return card
