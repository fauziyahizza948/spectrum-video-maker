"""Live RTMP streaming page (YouTube/Twitch/TikTok/Facebook)."""

from __future__ import annotations

from pathlib import Path

from PyQt6.QtCore import pyqtSignal
from PyQt6.QtWidgets import (
    QComboBox,
    QFileDialog,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QMessageBox,
    QPushButton,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)

from ...stream.rtmp import RTMPDestination, RTMPStreamer, StreamState


class StreamPage(QWidget):
    state_changed = pyqtSignal(str)

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        root = QVBoxLayout(self)
        root.setContentsMargins(16, 16, 16, 16)
        title = QLabel("Live Stream (24/7)")
        title.setObjectName("TitleLabel")
        root.addWidget(title)

        dst_box = QGroupBox("Destination")
        form = QFormLayout(dst_box)
        self.platform = QComboBox()
        self.platform.addItems(["youtube", "twitch", "facebook", "tiktok", "custom"])
        form.addRow("Platform", self.platform)
        self.key = QLineEdit()
        self.key.setEchoMode(QLineEdit.EchoMode.Password)
        self.key.setPlaceholderText("Stream key")
        form.addRow("Stream key", self.key)
        self.custom_url = QLineEdit()
        self.custom_url.setPlaceholderText("rtmp://… (only used when platform = custom)")
        form.addRow("Custom URL", self.custom_url)
        self.bitrate = QSpinBox()
        self.bitrate.setRange(500, 80000)
        self.bitrate.setValue(4500)
        self.bitrate.setSuffix(" kbps")
        form.addRow("Bitrate", self.bitrate)
        self.fps = QSpinBox()
        self.fps.setRange(15, 60)
        self.fps.setValue(30)
        form.addRow("FPS", self.fps)
        root.addWidget(dst_box)

        pl_box = QGroupBox("Playlist (MP4 files)")
        pl_layout = QVBoxLayout(pl_box)
        self.playlist = QListWidget()
        pl_layout.addWidget(self.playlist)
        btn_row = QHBoxLayout()
        add = QPushButton("Add files…")
        add.clicked.connect(self._add_files)
        clear = QPushButton("Clear")
        clear.clicked.connect(self.playlist.clear)
        btn_row.addWidget(add)
        btn_row.addWidget(clear)
        pl_layout.addLayout(btn_row)
        root.addWidget(pl_box)

        ctrl = QHBoxLayout()
        self.start_btn = QPushButton("Start stream")
        self.start_btn.setObjectName("PrimaryButton")
        self.start_btn.clicked.connect(self._start)
        self.stop_btn = QPushButton("Stop")
        self.stop_btn.clicked.connect(self._stop)
        self.stop_btn.setEnabled(False)
        self.status = QLabel("Idle")
        ctrl.addWidget(self.start_btn)
        ctrl.addWidget(self.stop_btn)
        ctrl.addWidget(self.status, stretch=1)
        root.addLayout(ctrl)

        self._streamer: RTMPStreamer | None = None

    def _add_files(self) -> None:
        paths, _ = QFileDialog.getOpenFileNames(self, "Add to playlist", "", "Video (*.mp4 *.mkv *.mov *.webm)")
        for p in paths:
            self.playlist.addItem(p)

    def _start(self) -> None:
        if not self.key.text().strip() and self.platform.currentText() != "custom":
            QMessageBox.information(self, "Loop Studio", "Stream key is required.")
            return
        files = [Path(self.playlist.item(i).text()) for i in range(self.playlist.count())]
        if not files:
            QMessageBox.information(self, "Loop Studio", "Add at least one MP4 to the playlist.")
            return
        destination = RTMPDestination(
            platform=self.platform.currentText(),
            stream_key=self.key.text().strip(),
            custom_url=self.custom_url.text().strip() or None,
            bitrate_kbps=int(self.bitrate.value()),
            fps=int(self.fps.value()),
        )
        self._streamer = RTMPStreamer(inputs=files, destination=destination, on_state=self._on_state)
        try:
            self._streamer.start()
        except Exception as exc:
            QMessageBox.warning(self, "Loop Studio", str(exc))
            return
        self.start_btn.setEnabled(False)
        self.stop_btn.setEnabled(True)

    def _stop(self) -> None:
        if self._streamer:
            self._streamer.stop()
        self.start_btn.setEnabled(True)
        self.stop_btn.setEnabled(False)

    def _on_state(self, state: StreamState, message: str) -> None:
        self.status.setText(f"{state.value}: {message}")
        self.state_changed.emit(state.value)
