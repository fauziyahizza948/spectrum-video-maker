"""Audio page: add multiple audio tracks, set per-track gain / fade."""

from __future__ import annotations

from pathlib import Path

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QDoubleSpinBox,
    QFileDialog,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from ...audio.io import load
from ...core.project import AudioTrack, Project
from ..widgets.waveform import WaveformWidget


class AudioPage(QWidget):
    SUPPORTED = "Audio (*.mp3 *.wav *.flac *.ogg *.aac *.m4a)"

    def __init__(self, project: Project, parent=None) -> None:
        super().__init__(parent)
        self.project = project
        root = QHBoxLayout(self)
        root.setContentsMargins(16, 16, 16, 16)
        root.setSpacing(14)

        # List of tracks
        left = QVBoxLayout()
        title = QLabel("Audio tracks")
        title.setObjectName("TitleLabel")
        left.addWidget(title)
        self.list = QListWidget()
        self.list.itemSelectionChanged.connect(self._on_select)
        left.addWidget(self.list, stretch=1)

        row = QHBoxLayout()
        add = QPushButton("Add track…")
        add.setObjectName("PrimaryButton")
        add.clicked.connect(self._add_track)
        remove = QPushButton("Remove")
        remove.clicked.connect(self._remove_track)
        row.addWidget(add)
        row.addWidget(remove)
        left.addLayout(row)
        root.addLayout(left, stretch=1)

        # Edit panel
        right = QVBoxLayout()
        edit = QGroupBox("Track settings")
        form = QFormLayout(edit)
        self.volume = QDoubleSpinBox()
        self.volume.setRange(0.0, 4.0)
        self.volume.setSingleStep(0.05)
        self.volume.setValue(1.0)
        self.volume.valueChanged.connect(self._save_track)
        form.addRow("Volume", self.volume)
        self.fade_in = QDoubleSpinBox()
        self.fade_in.setRange(0.0, 60.0)
        self.fade_in.setSingleStep(0.1)
        self.fade_in.setSuffix(" s")
        self.fade_in.valueChanged.connect(self._save_track)
        form.addRow("Fade in", self.fade_in)
        self.fade_out = QDoubleSpinBox()
        self.fade_out.setRange(0.0, 60.0)
        self.fade_out.setSingleStep(0.1)
        self.fade_out.setSuffix(" s")
        self.fade_out.valueChanged.connect(self._save_track)
        form.addRow("Fade out", self.fade_out)
        self.offset = QDoubleSpinBox()
        self.offset.setRange(-3600.0, 3600.0)
        self.offset.setSingleStep(0.1)
        self.offset.setSuffix(" s")
        self.offset.valueChanged.connect(self._save_track)
        form.addRow("Offset", self.offset)
        right.addWidget(edit)

        self.waveform = WaveformWidget()
        right.addWidget(QLabel("Waveform preview"))
        right.addWidget(self.waveform)
        right.addStretch(1)
        root.addLayout(right, stretch=2)
        self._sync()

    def set_project(self, project: Project) -> None:
        self.project = project
        self._sync()

    def _sync(self) -> None:
        self.list.clear()
        for t in self.project.audio_tracks:
            item = QListWidgetItem(Path(t.path).name)
            item.setData(Qt.ItemDataRole.UserRole, t)
            self.list.addItem(item)

    def _add_track(self) -> None:
        paths, _ = QFileDialog.getOpenFileNames(self, "Add audio", "", self.SUPPORTED)
        for p in paths:
            self.project.audio_tracks.append(AudioTrack(path=p))
        self._sync()

    def _remove_track(self) -> None:
        row = self.list.currentRow()
        if 0 <= row < len(self.project.audio_tracks):
            del self.project.audio_tracks[row]
        self._sync()

    def _selected_track(self) -> AudioTrack | None:
        row = self.list.currentRow()
        if 0 <= row < len(self.project.audio_tracks):
            return self.project.audio_tracks[row]
        return None

    def _on_select(self) -> None:
        t = self._selected_track()
        if not t:
            return
        self.volume.blockSignals(True)
        self.fade_in.blockSignals(True)
        self.fade_out.blockSignals(True)
        self.offset.blockSignals(True)
        self.volume.setValue(t.volume)
        self.fade_in.setValue(t.fade_in)
        self.fade_out.setValue(t.fade_out)
        self.offset.setValue(t.offset)
        self.volume.blockSignals(False)
        self.fade_in.blockSignals(False)
        self.fade_out.blockSignals(False)
        self.offset.blockSignals(False)
        # Lazy waveform render
        try:
            clip = load(t.path, target_sr=22050)
            samples = clip.samples.mean(axis=1) if clip.samples.ndim == 2 else clip.samples
            self.waveform.set_samples(samples)
        except Exception:
            pass

    def _save_track(self) -> None:
        t = self._selected_track()
        if not t:
            return
        t.volume = float(self.volume.value())
        t.fade_in = float(self.fade_in.value())
        t.fade_out = float(self.fade_out.value())
        t.offset = float(self.offset.value())
