"""Video editor page: import clip → choose loop mode → preview seamless plan."""
from __future__ import annotations

import logging
from pathlib import Path

from PyQt6.QtCore import QThread, pyqtSignal
from PyQt6.QtWidgets import (
    QComboBox,
    QDoubleSpinBox,
    QFileDialog,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPushButton,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)

from ...core.config import AppConfig, add_recent_project
from ...core.project import (
    ExportConfig,
    Project,
    VideoClip,
    load_project,
    new_project,
    save_project,
)
from ...engine.loop import LoopMode
from ...engine.loop.loop_modes import TransitionStyle
from ...engine.loop.seamless_loop import LoopOptions, LoopPlan, SeamlessLoopEngine
from ...engine.video import probe
from ...engine.video.reader import open_reader
from ..widgets.card import Card
from ..widgets.dropzone import DropZone
from ..widgets.video_preview import VideoPreview

LOG = logging.getLogger(__name__)


class LoopPlanWorker(QThread):
    """Compute a :class:`LoopPlan` in the background (sampling thumbnails)."""

    planReady = pyqtSignal(object, object)  # LoopPlan, list[frame]
    failed = pyqtSignal(str)

    def __init__(
        self,
        source: str,
        options: LoopOptions,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self.source = source
        self.options = options

    def run(self) -> None:  # noqa: D401 - Qt slot
        try:
            with open_reader(self.source) as reader:
                fps = reader.fps or 30.0
                frame_count = reader.frame_count
                samples = reader.sample_frames(self.options.sample_count)
            engine = SeamlessLoopEngine()
            plan = engine.plan(fps, frame_count, samples, self.options)
            self.planReady.emit(plan, samples)
        except Exception as exc:  # noqa: BLE001
            LOG.exception("loop planning failed")
            self.failed.emit(str(exc))


class VideoEditorPage(QWidget):
    VIDEO_EXT = ("mp4", "mkv", "avi", "mov", "webm", "flv", "gif")

    def __init__(self, config: AppConfig, parent=None) -> None:
        super().__init__(parent)
        self.config = config
        self.project: Project = new_project()
        self.project_path: Path | None = None
        self.plan: LoopPlan | None = None
        self.metadata = None
        self._worker: LoopPlanWorker | None = None

        layout = QHBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(18)

        # Left: dropzone + metadata + loop controls
        left = QVBoxLayout()
        left.setSpacing(14)
        self.dropzone = DropZone(
            title="Drop video clip",
            subtitle="MP4 · MKV · MOV · WEBM · AVI · GIF",
            accept_extensions=self.VIDEO_EXT,
        )
        self.dropzone.filesDropped.connect(self._on_files_dropped)
        left.addWidget(self.dropzone)

        self.metadata_card = Card("Metadata")
        self.metadata_label = QLabel("No clip loaded.")
        self.metadata_label.setObjectName("Muted")
        self.metadata_label.setWordWrap(True)
        self.metadata_card.add(self.metadata_label)
        left.addWidget(self.metadata_card)

        left.addWidget(self._build_loop_controls())
        left.addStretch(1)

        # Right: preview + plan summary
        right = QVBoxLayout()
        right.setSpacing(14)

        self.preview = VideoPreview()
        right.addWidget(self.preview, 1)

        self.plan_card = Card("Loop plan")
        self.plan_label = QLabel("Plan will appear after generation.")
        self.plan_label.setObjectName("Muted")
        self.plan_label.setWordWrap(True)
        self.plan_card.add(self.plan_label)

        plan_buttons = QHBoxLayout()
        self.generate_btn = QPushButton("Generate seamless plan")
        self.generate_btn.setObjectName("Primary")
        self.generate_btn.clicked.connect(self._generate_plan)
        self.generate_btn.setEnabled(False)
        plan_buttons.addWidget(self.generate_btn)
        plan_buttons.addStretch(1)
        self.plan_card.add_layout(plan_buttons)
        right.addWidget(self.plan_card)

        layout.addLayout(left, 5)
        layout.addLayout(right, 7)

    # ----- loop controls ---------------------------------------------------
    def _build_loop_controls(self) -> Card:
        card = Card("Loop settings")
        form = QFormLayout()
        form.setHorizontalSpacing(14)
        form.setVerticalSpacing(8)

        self.mode_combo = QComboBox()
        for m in LoopMode:
            self.mode_combo.addItem(m.value, m)
        self.mode_combo.setCurrentText(LoopMode.SEAMLESS.value)
        form.addRow("Loop mode", self.mode_combo)

        self.transition_combo = QComboBox()
        for t in TransitionStyle:
            self.transition_combo.addItem(t.value, t)
        form.addRow("Transition", self.transition_combo)

        self.duration_spin = QDoubleSpinBox()
        self.duration_spin.setRange(1.0, 24 * 3600)
        self.duration_spin.setValue(60.0)
        self.duration_spin.setSuffix(" s")
        form.addRow("Target duration", self.duration_spin)

        self.crossfade_spin = QDoubleSpinBox()
        self.crossfade_spin.setRange(0.0, 5.0)
        self.crossfade_spin.setSingleStep(0.05)
        self.crossfade_spin.setValue(0.5)
        self.crossfade_spin.setSuffix(" s")
        form.addRow("Crossfade", self.crossfade_spin)

        self.fps_spin = QSpinBox()
        self.fps_spin.setRange(0, 240)
        self.fps_spin.setValue(0)
        self.fps_spin.setSpecialValueText("source")
        form.addRow("Output FPS", self.fps_spin)

        self.sample_spin = QSpinBox()
        self.sample_spin.setRange(4, 256)
        self.sample_spin.setValue(24)
        form.addRow("Loop search samples", self.sample_spin)

        card.add_layout(form)

        preset_row = QHBoxLayout()
        for label, seconds in (
            ("5s", 5.0),
            ("10s", 10.0),
            ("30s", 30.0),
            ("1m", 60.0),
            ("5m", 300.0),
            ("10m", 600.0),
            ("1h", 3600.0),
            ("24h", 86400.0),
        ):
            btn = QPushButton(label)
            btn.clicked.connect(lambda _checked=False, s=seconds: self.duration_spin.setValue(s))
            preset_row.addWidget(btn)
        preset_row.addStretch(1)
        card.add_layout(preset_row)
        return card

    # ----- actions ---------------------------------------------------------
    def _on_files_dropped(self, paths: list[str]) -> None:
        if not paths:
            return
        first = paths[0]
        try:
            meta = probe(first)
        except Exception as exc:  # noqa: BLE001
            QMessageBox.warning(self, "Cannot read video", str(exc))
            return
        self.metadata = meta
        self.project.clips = [VideoClip(path=meta.path, target_duration=self.duration_spin.value())]
        self.metadata_label.setText(
            f"<b>{Path(meta.path).name}</b><br>"
            f"{meta.width}×{meta.height} · {meta.fps:.2f} FPS · {meta.duration:.2f}s<br>"
            f"codec: {meta.codec} · {meta.bitrate // 1000} kbps<br>"
            f"audio: {'yes' if meta.has_audio else 'no'}"
        )
        # Show a thumbnail preview.
        try:
            with open_reader(meta.path) as r:
                idx = min(max(0, r.frame_count // 2), max(0, r.frame_count - 1))
                r.seek(idx)
                frame = r.read()
            if frame is not None:
                self.preview.show_frame_bgr(frame)
        except Exception:
            pass
        self.generate_btn.setEnabled(True)

    def _build_options(self) -> LoopOptions:
        mode = self.mode_combo.currentData() or LoopMode.SEAMLESS
        transition = self.transition_combo.currentData() or TransitionStyle.CROSSFADE
        fps_val = self.fps_spin.value()
        return LoopOptions(
            target_duration=float(self.duration_spin.value()),
            crossfade_seconds=float(self.crossfade_spin.value()),
            output_fps=float(fps_val) if fps_val else None,
            mode=mode if isinstance(mode, LoopMode) else LoopMode(mode),
            transition_style=transition.value if hasattr(transition, "value") else str(transition),
            sample_count=int(self.sample_spin.value()),
        )

    def _generate_plan(self) -> None:
        if not self.project.clips:
            return
        src = self.project.clips[0].path
        opts = self._build_options()
        self.generate_btn.setEnabled(False)
        self.plan_label.setText("Sampling thumbnails and computing best loop boundaries…")
        self._worker = LoopPlanWorker(src, opts, self)
        self._worker.planReady.connect(self._on_plan_ready)
        self._worker.failed.connect(self._on_plan_failed)
        self._worker.finished.connect(lambda: self.generate_btn.setEnabled(True))
        self._worker.start()

    def _on_plan_ready(self, plan: LoopPlan, _samples) -> None:
        self.plan = plan
        # Persist to project for export step.
        clip = self.project.clips[0]
        clip.target_duration = plan.duration_seconds
        clip.loop_mode = plan.mode.value
        clip.crossfade_seconds = self.crossfade_spin.value()
        self.project.export = ExportConfig(
            width=self.metadata.width if self.metadata else 1920,
            height=self.metadata.height if self.metadata else 1080,
            fps=int(plan.output_fps),
        )
        self.plan_label.setText(
            f"<b>Plan ready</b><br>"
            f"Output: {plan.output_frames} frames @ {plan.output_fps:.2f} FPS "
            f"({plan.duration_seconds:.2f}s)<br>"
            f"Loop region: frames {plan.loop_in} – {plan.loop_out} "
            f"({(plan.loop_out - plan.loop_in + 1)} frames)<br>"
            f"Transition window: {plan.transition_frames} frames<br>"
            f"Mode: {plan.mode.value}"
        )

    def _on_plan_failed(self, msg: str) -> None:
        QMessageBox.warning(self, "Plan failed", msg)
        self.plan_label.setText(f"Failed: {msg}")

    # ----- project IO ------------------------------------------------------
    def action_new_project(self) -> None:
        self.project = new_project()
        self.project_path = None
        self.metadata = None
        self.plan = None
        self.metadata_label.setText("No clip loaded.")
        self.plan_label.setText("Plan will appear after generation.")
        self.preview.clear_preview()
        self.generate_btn.setEnabled(False)

    def action_save_project(self) -> None:
        if self.project_path is None:
            path, _ = QFileDialog.getSaveFileName(
                self,
                "Save project",
                self.project.name + ".vlsproj",
                "Video Loop Studio project (*.vlsproj)",
            )
            if not path:
                return
            self.project_path = Path(path)
        save_project(self.project, self.project_path)
        add_recent_project(self.config, str(self.project_path))

    def action_open_project(self) -> None:
        path, _ = QFileDialog.getOpenFileName(
            self,
            "Open project",
            "",
            "Video Loop Studio project (*.vlsproj)",
        )
        if not path:
            return
        try:
            self.project = load_project(path)
            self.project_path = Path(path)
            add_recent_project(self.config, path)
            if self.project.clips:
                self._on_files_dropped([self.project.clips[0].path])
        except Exception as exc:  # noqa: BLE001
            QMessageBox.warning(self, "Open failed", str(exc))
