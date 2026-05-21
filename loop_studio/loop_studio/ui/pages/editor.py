"""Loop editor page -- the main working surface."""

from __future__ import annotations

from pathlib import Path

from PyQt6.QtCore import QThread, pyqtSignal
from PyQt6.QtWidgets import (
    QComboBox,
    QDoubleSpinBox,
    QFileDialog,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QProgressBar,
    QPushButton,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)

from ...core.project import Project
from ...utils.async_run import Worker
from ...video.loop_engine import LoopEngineConfig, analyse
from ...video.metadata import probe
from ..widgets.preview import PreviewWidget

LOOP_MODES = [
    ("smart", "Smart (AI-assisted)"),
    ("normal", "Normal"),
    ("reverse", "Reverse"),
    ("pingpong", "Ping-Pong"),
    ("infinite", "Infinite (live)"),
    ("cinematic", "Cinematic"),
    ("slow", "Slow motion"),
    ("wallpaper", "Wallpaper"),
    ("music", "Music"),
    ("ambient", "Ambient"),
]

TRANSITIONS = [
    ("crossfade", "Crossfade"),
    ("motion_blend", "Motion Blend (Optical Flow)"),
    ("dissolve", "Dissolve"),
    ("cinematic", "Cinematic"),
    ("morph", "Morph"),
]


class EditorPage(QWidget):
    project_updated = pyqtSignal(object)  # Project
    request_export = pyqtSignal(object)  # Project

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.project = Project()
        root = QHBoxLayout(self)
        root.setContentsMargins(16, 16, 16, 16)
        root.setSpacing(14)

        # Left: preview
        left = QVBoxLayout()
        self.preview = PreviewWidget()
        left.addWidget(self.preview, stretch=1)
        self.analysis_progress = QProgressBar()
        self.analysis_progress.setValue(0)
        self.analysis_status = QLabel("Ready")
        self.analysis_status.setObjectName("SubtitleLabel")
        left.addWidget(self.analysis_progress)
        left.addWidget(self.analysis_status)
        root.addLayout(left, stretch=2)

        # Right: settings panel
        right = QVBoxLayout()
        right.setSpacing(12)
        root.addLayout(right, stretch=1)

        self.source_label = QLabel("No video loaded")
        self.source_label.setObjectName("SubtitleLabel")
        self.source_label.setWordWrap(True)
        right.addWidget(self.source_label)

        self.open_button = QPushButton("Open video…")
        self.open_button.clicked.connect(self._browse)
        right.addWidget(self.open_button)

        loop_box = QGroupBox("Loop")
        loop_form = QFormLayout(loop_box)
        self.mode_combo = QComboBox()
        for key, label in LOOP_MODES:
            self.mode_combo.addItem(label, key)
        self.mode_combo.currentIndexChanged.connect(self._sync_from_ui)
        loop_form.addRow("Mode", self.mode_combo)

        self.transition_combo = QComboBox()
        for key, label in TRANSITIONS:
            self.transition_combo.addItem(label, key)
        self.transition_combo.currentIndexChanged.connect(self._sync_from_ui)
        loop_form.addRow("Transition", self.transition_combo)

        self.duration_spin = QDoubleSpinBox()
        self.duration_spin.setRange(1.0, 24 * 3600)
        self.duration_spin.setSuffix(" s")
        self.duration_spin.setValue(30.0)
        self.duration_spin.valueChanged.connect(self._sync_from_ui)
        loop_form.addRow("Duration", self.duration_spin)

        self.transition_frames_spin = QSpinBox()
        self.transition_frames_spin.setRange(0, 240)
        self.transition_frames_spin.setValue(30)
        self.transition_frames_spin.valueChanged.connect(self._sync_from_ui)
        loop_form.addRow("Transition frames", self.transition_frames_spin)
        right.addWidget(loop_box)

        # Export quick-access
        export_box = QGroupBox("Export")
        ex_form = QFormLayout(export_box)
        self.codec_combo = QComboBox()
        self.codec_combo.addItems(["h264", "h265", "vp9", "gif"])
        self.codec_combo.currentTextChanged.connect(self._sync_from_ui)
        ex_form.addRow("Codec", self.codec_combo)

        self.fps_spin = QSpinBox()
        self.fps_spin.setRange(15, 240)
        self.fps_spin.setValue(60)
        self.fps_spin.valueChanged.connect(self._sync_from_ui)
        ex_form.addRow("FPS", self.fps_spin)

        self.width_spin = QSpinBox()
        self.width_spin.setRange(360, 7680)
        self.width_spin.setValue(1920)
        self.height_spin = QSpinBox()
        self.height_spin.setRange(360, 4320)
        self.height_spin.setValue(1080)
        self.width_spin.valueChanged.connect(self._sync_from_ui)
        self.height_spin.valueChanged.connect(self._sync_from_ui)
        size_row = QHBoxLayout()
        size_row.addWidget(self.width_spin)
        size_row.addWidget(QLabel("x"))
        size_row.addWidget(self.height_spin)
        ex_form.addRow("Resolution", size_row)
        right.addWidget(export_box)

        actions = QHBoxLayout()
        self.analyse_button = QPushButton("Analyse loop")
        self.analyse_button.clicked.connect(self.analyse_source)
        actions.addWidget(self.analyse_button)
        self.export_button = QPushButton("Export →")
        self.export_button.setObjectName("PrimaryButton")
        self.export_button.clicked.connect(self._export)
        actions.addWidget(self.export_button)
        right.addLayout(actions)
        right.addStretch(1)

        self._thread: QThread | None = None
        self._worker: Worker | None = None

    # --------------------------------------------------------------- public API
    def load_source(self, path: str) -> None:
        self.project.source_path = path
        try:
            md = probe(path)
            self.source_label.setText(
                f"<b>{Path(path).name}</b><br>{md.width}x{md.height} @ {md.fps:.2f} fps "
                f"• {md.duration:.1f}s • {md.codec}"
            )
            self.width_spin.setValue(md.width or self.width_spin.value())
            self.height_spin.setValue(md.height or self.height_spin.value())
            if md.fps:
                self.fps_spin.setValue(round(md.fps))
        except Exception as exc:
            self.source_label.setText(f"Could not probe: {exc}")
        self.preview.load(path)
        self._sync_from_ui()

    def analyse_source(self) -> None:
        if not self.project.source_path:
            QMessageBox.information(self, "Loop Studio", "Open a video first.")
            return
        self._sync_from_ui()
        cfg = LoopEngineConfig(
            transition_frames=self.project.loop.transition_frames,
            transition_kind=self.project.loop.transition_kind,
            target_duration=self.project.loop.target_duration,
            loop_mode=self.project.loop.mode,
        )
        self.analyse_button.setEnabled(False)
        self.analysis_progress.setValue(0)
        self.analysis_status.setText("Analysing…")

        thread = QThread(self)
        worker = Worker(analyse, self.project.source_path, cfg, progress=self._on_progress)
        worker.moveToThread(thread)
        worker.finished.connect(self._on_analysed)
        worker.failed.connect(self._on_failed)
        thread.started.connect(worker.run)
        worker.finished.connect(thread.quit)
        worker.failed.connect(thread.quit)
        thread.finished.connect(lambda: self.analyse_button.setEnabled(True))
        thread.start()
        self._thread, self._worker = thread, worker

    # ----------------------------------------------------------------- helpers
    def _browse(self) -> None:
        path, _ = QFileDialog.getOpenFileName(
            self, "Open video", "",
            "Video (*.mp4 *.mkv *.avi *.mov *.webm *.flv *.gif);;All (*)"
        )
        if path:
            self.load_source(path)

    def _sync_from_ui(self) -> None:
        self.project.loop.mode = self.mode_combo.currentData() or "smart"
        self.project.loop.transition_kind = self.transition_combo.currentData() or "crossfade"
        self.project.loop.target_duration = float(self.duration_spin.value())
        self.project.loop.transition_frames = int(self.transition_frames_spin.value())
        self.project.export.codec = self.codec_combo.currentText()
        self.project.export.fps = int(self.fps_spin.value())
        self.project.export.width = int(self.width_spin.value())
        self.project.export.height = int(self.height_spin.value())
        self.project_updated.emit(self.project)

    def _on_progress(self, fraction: float, message: str) -> None:
        self.analysis_progress.setValue(int(fraction * 100))
        self.analysis_status.setText(message)

    def _on_analysed(self, plan) -> None:
        self.analysis_progress.setValue(100)
        msg = (
            f"Best loop: frames {plan.match.start_index}…{plan.match.end_index} "
            f"(score {plan.match.score:.3f})"
        )
        self.analysis_status.setText(msg)

    def _on_failed(self, message: str) -> None:
        self.analysis_status.setText(f"Failed: {message}")
        QMessageBox.warning(self, "Loop Studio", message)

    def _export(self) -> None:
        self._sync_from_ui()
        if not self.project.source_path:
            QMessageBox.information(self, "Loop Studio", "Open a video first.")
            return
        self.request_export.emit(self.project)
