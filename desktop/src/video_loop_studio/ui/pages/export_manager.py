"""Export configuration + queue submission page."""
from __future__ import annotations

from pathlib import Path

from PyQt6.QtWidgets import (
    QComboBox,
    QFileDialog,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)

from ...core.config import AppConfig
from ...core.project import Project
from ...core.queue import QueueJob, QueueManager
from ...engine.export.encoder_detect import available_video_encoders, pick_encoder
from ...engine.export.ffmpeg_export import RenderSettings, render_loop
from ...engine.export.presets import EXPORT_PRESETS, preset_by_name
from ..widgets.card import Card


class ExportManagerPage(QWidget):
    def __init__(
        self,
        config: AppConfig,
        queue: QueueManager,
        video_editor,
        parent=None,
    ) -> None:
        super().__init__(parent)
        self.config = config
        self.queue = queue
        self.video_editor = video_editor  # to grab project + plan

        layout = QHBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(18)

        left = QVBoxLayout()
        left.setSpacing(14)
        left.addWidget(self._build_preset_card())
        left.addWidget(self._build_advanced_card())
        left.addStretch(1)

        right = QVBoxLayout()
        right.setSpacing(14)
        right.addWidget(self._build_output_card())
        right.addWidget(self._build_encoder_card())
        right.addStretch(1)

        layout.addLayout(left, 6)
        layout.addLayout(right, 4)

    # ----- preset ----------------------------------------------------------
    def _build_preset_card(self) -> Card:
        card = Card("Export preset")
        form = QFormLayout()

        self.preset_combo = QComboBox()
        for p in EXPORT_PRESETS:
            self.preset_combo.addItem(p.label, p.name)
        self.preset_combo.currentIndexChanged.connect(self._apply_preset)
        form.addRow("Preset", self.preset_combo)

        self.preset_desc = QLabel("")
        self.preset_desc.setObjectName("Muted")
        self.preset_desc.setWordWrap(True)
        form.addRow(self.preset_desc)

        card.add_layout(form)
        self._apply_preset()
        return card

    # ----- advanced --------------------------------------------------------
    def _build_advanced_card(self) -> Card:
        card = Card("Advanced settings")
        form = QFormLayout()

        self.width_spin = QSpinBox()
        self.width_spin.setRange(160, 7680)
        self.width_spin.setValue(1920)
        form.addRow("Width", self.width_spin)

        self.height_spin = QSpinBox()
        self.height_spin.setRange(160, 4320)
        self.height_spin.setValue(1080)
        form.addRow("Height", self.height_spin)

        self.fps_spin = QSpinBox()
        self.fps_spin.setRange(1, 240)
        self.fps_spin.setValue(30)
        form.addRow("FPS", self.fps_spin)

        self.bitrate_edit = QLineEdit("8M")
        form.addRow("Bitrate", self.bitrate_edit)

        self.container_combo = QComboBox()
        self.container_combo.addItems(["mp4", "mkv", "mov", "webm", "gif"])
        form.addRow("Container", self.container_combo)

        card.add_layout(form)
        return card

    def _apply_preset(self) -> None:
        name = self.preset_combo.currentData()
        if not name:
            return
        preset = preset_by_name(name)
        self.preset_desc.setText(preset.description)
        if hasattr(self, "width_spin"):
            self.width_spin.setValue(preset.width)
            self.height_spin.setValue(preset.height)
            self.fps_spin.setValue(preset.fps)
            self.bitrate_edit.setText(preset.bitrate or "0")
            idx = self.container_combo.findText(preset.container)
            if idx >= 0:
                self.container_combo.setCurrentIndex(idx)

    # ----- output ----------------------------------------------------------
    def _build_output_card(self) -> Card:
        card = Card("Output")
        form = QFormLayout()
        self.output_edit = QLineEdit()
        self.output_edit.setPlaceholderText("Choose output file…")
        form.addRow("File", self.output_edit)
        row = QHBoxLayout()
        browse = QPushButton("Browse…")
        browse.clicked.connect(self._browse_output)
        row.addWidget(browse)
        row.addStretch(1)
        form.addRow(row)
        card.add_layout(form)

        submit = QPushButton("Queue export job")
        submit.setObjectName("Primary")
        submit.clicked.connect(self._submit)
        card.add(submit)
        return card

    def _browse_output(self) -> None:
        suffix = self.container_combo.currentText()
        path, _ = QFileDialog.getSaveFileName(
            self,
            "Save export",
            f"loop-output.{suffix}",
            f"Video (*.{suffix})",
        )
        if path:
            self.output_edit.setText(path)

    # ----- encoder ---------------------------------------------------------
    def _build_encoder_card(self) -> Card:
        card = Card("Video encoder")
        self.encoder_combo = QComboBox()
        encs = available_video_encoders()
        for e in encs:
            self.encoder_combo.addItem(f"{e.label} ({e.name})", e.name)
        card.add(self.encoder_combo)

        info = QLabel(
            "Hardware encoders are dry-run-tested at startup so this list only shows what actually works."
        )
        info.setObjectName("Muted")
        info.setWordWrap(True)
        card.add(info)
        return card

    # ----- submit ----------------------------------------------------------
    def _submit(self) -> None:
        project: Project = self.video_editor.project
        plan = self.video_editor.plan
        if plan is None or not project.clips:
            QMessageBox.warning(
                self,
                "Not ready",
                "Generate a seamless plan on the Video Editor page first.",
            )
            return
        out_path = self.output_edit.text().strip()
        if not out_path:
            QMessageBox.warning(self, "Choose output", "Pick an output filename first.")
            return

        encoder_name = self.encoder_combo.currentData() or "auto"
        settings = RenderSettings(
            width=self.width_spin.value(),
            height=self.height_spin.value(),
            fps=self.fps_spin.value(),
            bitrate=self.bitrate_edit.text() or "8M",
            container=self.container_combo.currentText(),
            encoder=encoder_name,
        )
        src = project.clips[0].path
        encoder = pick_encoder(encoder_name)

        def runner(job: QueueJob, reporter) -> None:
            def progress(p: float, msg: str) -> None:
                reporter.update(p, msg)

            render_loop(
                source_video=src,
                plan=plan,
                output_path=out_path,
                settings=settings,
                audio_buffer=None,
                transition_style=project.clips[0].loop_mode if hasattr(project.clips[0], "loop_mode") else "crossfade",
                progress_cb=progress,
                cancel_check=lambda: reporter.cancelled,
            )

        job = QueueJob(
            name=Path(out_path).name,
            runner=runner,
            payload={
                "source": src,
                "output": out_path,
                "encoder": encoder.name,
            },
        )
        self.queue.enqueue(job)
        QMessageBox.information(
            self,
            "Queued",
            f"Export queued.\nEncoder: {encoder.label}\nOpen the Queue page to monitor progress.",
        )
