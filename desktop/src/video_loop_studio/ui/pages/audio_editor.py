"""Audio editor page: import, fade, crossfade, beat detection, waveform."""
from __future__ import annotations

import logging
from pathlib import Path

from PyQt6.QtCore import QThread, pyqtSignal
from PyQt6.QtWidgets import (
    QCheckBox,
    QDoubleSpinBox,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from ...core.config import AppConfig
from ...engine.audio import apply_fade, crossfade_loop, read_audio, waveform_peaks
from ...engine.audio.beat_detection import detect as detect_beats
from ...engine.audio.crossfade import normalize
from ...engine.audio.effects import limiter, reverb
from ..widgets.card import Card
from ..widgets.dropzone import DropZone
from ..widgets.waveform import WaveformWidget

LOG = logging.getLogger(__name__)


class BeatWorker(QThread):
    done = pyqtSignal(object)

    def __init__(self, buf, parent=None) -> None:
        super().__init__(parent)
        self.buf = buf

    def run(self) -> None:  # noqa: D401
        try:
            info = detect_beats(self.buf)
            self.done.emit(info)
        except Exception:  # noqa: BLE001
            LOG.exception("beat detection failed")
            self.done.emit(None)


class AudioEditorPage(QWidget):
    AUDIO_EXT = ("mp3", "wav", "flac", "ogg", "aac", "m4a")

    bufferChanged = pyqtSignal(object)  # AudioBuffer

    def __init__(self, config: AppConfig, parent=None) -> None:
        super().__init__(parent)
        self.config = config
        self.buffer = None
        self.path: Path | None = None
        self._worker: BeatWorker | None = None

        layout = QHBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(18)

        left = QVBoxLayout()
        left.setSpacing(14)
        self.dropzone = DropZone(
            title="Drop audio file",
            subtitle="MP3 · WAV · FLAC · OGG · AAC · M4A",
            accept_extensions=self.AUDIO_EXT,
        )
        self.dropzone.filesDropped.connect(self._on_files_dropped)
        left.addWidget(self.dropzone)

        self.info_card = Card("Audio info")
        self.info_label = QLabel("No audio loaded.")
        self.info_label.setObjectName("Muted")
        self.info_label.setWordWrap(True)
        self.info_card.add(self.info_label)
        left.addWidget(self.info_card)

        left.addWidget(self._build_controls())
        left.addStretch(1)

        right = QVBoxLayout()
        right.setSpacing(14)
        self.waveform = WaveformWidget()
        right.addWidget(self.waveform)

        self.beat_card = Card("Beat / BPM")
        self.beat_label = QLabel("Run “Detect beats” after loading audio.")
        self.beat_label.setObjectName("Muted")
        self.beat_card.add(self.beat_label)

        beat_row = QHBoxLayout()
        self.detect_btn = QPushButton("Detect beats / BPM")
        self.detect_btn.setObjectName("Primary")
        self.detect_btn.clicked.connect(self._detect)
        self.detect_btn.setEnabled(False)
        beat_row.addWidget(self.detect_btn)
        beat_row.addStretch(1)
        self.beat_card.add_layout(beat_row)
        right.addWidget(self.beat_card)
        right.addStretch(1)

        layout.addLayout(left, 5)
        layout.addLayout(right, 7)

    # ----- controls --------------------------------------------------------
    def _build_controls(self) -> Card:
        card = Card("Audio transforms")
        form = QFormLayout()

        self.fade_in_spin = QDoubleSpinBox()
        self.fade_in_spin.setRange(0.0, 60.0)
        self.fade_in_spin.setSingleStep(0.1)
        self.fade_in_spin.setSuffix(" s")
        form.addRow("Fade in", self.fade_in_spin)

        self.fade_out_spin = QDoubleSpinBox()
        self.fade_out_spin.setRange(0.0, 60.0)
        self.fade_out_spin.setSingleStep(0.1)
        self.fade_out_spin.setSuffix(" s")
        form.addRow("Fade out", self.fade_out_spin)

        self.crossfade_spin = QDoubleSpinBox()
        self.crossfade_spin.setRange(0.0, 10.0)
        self.crossfade_spin.setSingleStep(0.05)
        self.crossfade_spin.setValue(0.5)
        self.crossfade_spin.setSuffix(" s")
        form.addRow("Loop crossfade", self.crossfade_spin)

        self.normalize_check = QCheckBox("Normalize peak to 0 dBFS")
        self.normalize_check.setChecked(True)
        form.addRow(self.normalize_check)

        self.reverb_check = QCheckBox("Add subtle reverb")
        form.addRow(self.reverb_check)

        self.limiter_check = QCheckBox("Soft limiter")
        self.limiter_check.setChecked(True)
        form.addRow(self.limiter_check)

        card.add_layout(form)

        button_row = QHBoxLayout()
        apply_btn = QPushButton("Apply transforms")
        apply_btn.setObjectName("Primary")
        apply_btn.clicked.connect(self._apply_transforms)
        reset_btn = QPushButton("Reload original")
        reset_btn.clicked.connect(self._reload)
        button_row.addWidget(apply_btn)
        button_row.addWidget(reset_btn)
        button_row.addStretch(1)
        card.add_layout(button_row)
        return card

    # ----- IO --------------------------------------------------------------
    def _on_files_dropped(self, paths: list[str]) -> None:
        if not paths:
            return
        self.path = Path(paths[0])
        self._reload()

    def _reload(self) -> None:
        if self.path is None:
            return
        try:
            buf = read_audio(str(self.path))
        except Exception as exc:  # noqa: BLE001
            QMessageBox.warning(self, "Cannot load audio", str(exc))
            return
        self.buffer = buf
        self.bufferChanged.emit(buf)
        self.info_label.setText(
            f"<b>{self.path.name}</b><br>"
            f"{buf.duration:.2f}s · {buf.sample_rate} Hz · {buf.channels} ch"
        )
        self.waveform.set_peaks(waveform_peaks(buf, num_bins=900))
        self.detect_btn.setEnabled(True)
        self.beat_label.setText("Run “Detect beats” after loading audio.")

    def _apply_transforms(self) -> None:
        if self.buffer is None:
            return
        buf = self.buffer
        buf = apply_fade(buf, self.fade_in_spin.value(), self.fade_out_spin.value())
        if self.crossfade_spin.value() > 0:
            buf = crossfade_loop(buf, self.crossfade_spin.value())
        if self.normalize_check.isChecked():
            buf = normalize(buf)
        if self.reverb_check.isChecked():
            buf = reverb(buf)
        if self.limiter_check.isChecked():
            buf = limiter(buf)
        self.buffer = buf
        self.bufferChanged.emit(buf)
        self.waveform.set_peaks(waveform_peaks(buf, num_bins=900))

    # ----- beats -----------------------------------------------------------
    def _detect(self) -> None:
        if self.buffer is None:
            return
        self.beat_label.setText("Detecting beats…")
        self.detect_btn.setEnabled(False)
        self._worker = BeatWorker(self.buffer, self)
        self._worker.done.connect(self._on_beat_done)
        self._worker.finished.connect(lambda: self.detect_btn.setEnabled(True))
        self._worker.start()

    def _on_beat_done(self, info) -> None:
        if info is None:
            self.beat_label.setText("Beat detection unavailable (install librosa).")
            return
        self.beat_label.setText(
            f"BPM ≈ <b>{info.bpm:.1f}</b> · {len(info.beat_times)} beats detected."
        )
