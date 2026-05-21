"""Main application window with side navigation + stacked pages."""

from __future__ import annotations

from pathlib import Path

from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QAction, QKeySequence
from PyQt6.QtWidgets import (
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QMainWindow,
    QMessageBox,
    QStackedWidget,
    QStatusBar,
    QToolBar,
    QVBoxLayout,
    QWidget,
)

from ..core.logger import get_logger
from ..core.project import Project, ProjectManager
from ..core.settings import Settings
from ..core.settings import load as load_settings
from ..core.settings import save as save_settings
from ..export.encoder import ExportJob
from ..export.queue import ExportQueue, QueuedJob
from .pages.ai_tools_page import AIToolsPage
from .pages.audio_page import AudioPage
from .pages.dashboard import DashboardPage
from .pages.editor import EditorPage
from .pages.export_page import ExportPage
from .pages.queue_page import QueuePage
from .pages.settings_page import SettingsPage
from .pages.stream_page import StreamPage
from .pages.visualizer_page import VisualizerPage
from .theme import stylesheet

log = get_logger(__name__)


NAV_ITEMS = [
    ("Dashboard", "dashboard"),
    ("Editor", "editor"),
    ("Audio", "audio"),
    ("Visualizer", "visualizer"),
    ("AI tools", "ai"),
    ("Export", "export"),
    ("Queue", "queue"),
    ("Live stream", "stream"),
    ("Settings", "settings"),
]


class MainWindow(QMainWindow):
    def __init__(self, settings: Settings | None = None) -> None:
        super().__init__()
        self.setWindowTitle("AI Loop Studio")
        self.resize(1480, 920)
        self.settings = settings or load_settings()
        self.project = Project()
        self.project_manager = ProjectManager()
        self.queue = ExportQueue(on_update=self._on_queue_update)

        self._build_central()
        self._build_toolbar()
        self._build_status_bar()
        self.apply_theme()

    # ------------------------------------------------------------------ layout
    def _build_central(self) -> None:
        central = QWidget(self)
        h = QHBoxLayout(central)
        h.setContentsMargins(0, 0, 0, 0)
        h.setSpacing(0)

        nav_panel = QWidget()
        nav_panel.setFixedWidth(200)
        nv = QVBoxLayout(nav_panel)
        nv.setContentsMargins(12, 16, 12, 16)
        brand = QLabel("Loop Studio")
        brand.setObjectName("TitleLabel")
        nv.addWidget(brand)
        sub = QLabel("Seamless AI Looping")
        sub.setObjectName("SubtitleLabel")
        nv.addWidget(sub)
        nv.addSpacing(12)

        self.nav = QListWidget()
        for name, key in NAV_ITEMS:
            it = QListWidgetItem(name)
            it.setData(Qt.ItemDataRole.UserRole, key)
            self.nav.addItem(it)
        self.nav.currentRowChanged.connect(self._switch_page)
        nv.addWidget(self.nav, stretch=1)
        h.addWidget(nav_panel)

        self.stack = QStackedWidget()
        h.addWidget(self.stack, stretch=1)
        self.setCentralWidget(central)

        # Pages
        self.dashboard = DashboardPage(self.settings)
        self.dashboard.open_video.connect(self._open_video)
        self.dashboard.open_project.connect(self._open_project_file)
        self.stack.addWidget(self.dashboard)

        self.editor = EditorPage()
        self.editor.project_updated.connect(self._set_project)
        self.editor.request_export.connect(self._queue_export)
        self.stack.addWidget(self.editor)

        self.audio = AudioPage(self.project)
        self.stack.addWidget(self.audio)

        self.visualizer = VisualizerPage(self.project)
        self.stack.addWidget(self.visualizer)

        self.ai = AIToolsPage()
        self.stack.addWidget(self.ai)

        self.export_page = ExportPage(self.project)
        self.export_page.export_clicked.connect(lambda: self._queue_export(self.project))
        self.stack.addWidget(self.export_page)

        self.queue_page = QueuePage(self.queue)
        self.stack.addWidget(self.queue_page)

        self.stream_page = StreamPage()
        self.stack.addWidget(self.stream_page)

        self.settings_page = SettingsPage(self.settings)
        self.settings_page.settings_changed.connect(self._on_settings_changed)
        self.stack.addWidget(self.settings_page)

        self.nav.setCurrentRow(0)

    def _build_toolbar(self) -> None:
        tb = QToolBar("Main", self)
        tb.setMovable(False)
        self.addToolBar(tb)

        open_act = QAction("Open video", self)
        open_act.setShortcut(QKeySequence.StandardKey.Open)
        open_act.triggered.connect(self._action_open_video)
        tb.addAction(open_act)

        save_act = QAction("Save project", self)
        save_act.setShortcut(QKeySequence.StandardKey.Save)
        save_act.triggered.connect(self._save_project)
        tb.addAction(save_act)

        load_act = QAction("Load project", self)
        load_act.triggered.connect(self._load_project_dialog)
        tb.addAction(load_act)

        tb.addSeparator()
        export_act = QAction("Export", self)
        export_act.triggered.connect(lambda: self._queue_export(self.project))
        tb.addAction(export_act)

    def _build_status_bar(self) -> None:
        bar = QStatusBar(self)
        self.setStatusBar(bar)
        self.status_label = QLabel("Ready")
        bar.addWidget(self.status_label, stretch=1)

    # ---------------------------------------------------------------- handlers
    def _switch_page(self, row: int) -> None:
        self.stack.setCurrentIndex(row)

    def apply_theme(self) -> None:
        self.setStyleSheet(stylesheet(self.settings.accent_color))

    def _on_settings_changed(self, settings: Settings) -> None:
        self.settings = settings
        self.apply_theme()

    def _set_project(self, project: Project) -> None:
        self.project = project
        self.audio.set_project(project)
        self.visualizer.set_project(project)
        self.export_page.set_project(project)

    def _open_video(self, path: str) -> None:
        self.editor.load_source(path)
        self.nav.setCurrentRow(1)

    def _open_project_file(self, path: str) -> None:
        try:
            project = self.project_manager.load(Path(path))
            self.project = project
            self._set_project(project)
            if project.source_path:
                self.editor.load_source(project.source_path)
            self.nav.setCurrentRow(1)
        except Exception as exc:
            QMessageBox.warning(self, "Loop Studio", f"Failed to open project: {exc}")

    def _action_open_video(self) -> None:
        path, _ = QFileDialog.getOpenFileName(
            self, "Open video", "",
            "Video (*.mp4 *.mkv *.avi *.mov *.webm *.flv *.gif);;All (*)"
        )
        if path:
            self._open_video(path)

    def _save_project(self) -> None:
        path, _ = QFileDialog.getSaveFileName(
            self, "Save project", str(self.project_manager.directory / f"{self.project.name}.loopproj"),
            "Loop project (*.loopproj)"
        )
        if not path:
            return
        try:
            self.project_manager.save(self.project, Path(path))
            self.status_label.setText(f"Saved: {path}")
        except Exception as exc:
            QMessageBox.warning(self, "Loop Studio", f"Failed to save: {exc}")

    def _load_project_dialog(self) -> None:
        path, _ = QFileDialog.getOpenFileName(
            self, "Open project", str(self.project_manager.directory),
            "Loop project (*.loopproj);;All (*)"
        )
        if path:
            self._open_project_file(path)

    def _queue_export(self, project: Project) -> None:
        if not project.source_path:
            QMessageBox.information(self, "Loop Studio", "Open a video first.")
            return
        out, _ = QFileDialog.getSaveFileName(
            self, "Export output", f"{project.name}.mp4", "Video (*.mp4 *.mov *.webm *.gif);;All (*)"
        )
        if not out:
            return
        job = ExportJob(project=project, output=Path(out))
        self.queue.submit(job)
        self.nav.setCurrentRow(6)
        self.status_label.setText(f"Queued: {Path(out).name}")

    def _on_queue_update(self, q: QueuedJob) -> None:
        QTimer.singleShot(0, lambda: self.status_label.setText(
            f"{q.job.project.name}: {q.state.value} ({q.progress * 100:.0f}%) — {q.status or q.error or ''}"
        ))

    def closeEvent(self, event) -> None:  # type: ignore[override]
        save_settings(self.settings)
        self.queue.stop()
        super().closeEvent(event)
