"""Top-level main window: side navigation + stacked pages."""
from __future__ import annotations

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QAction
from PyQt6.QtWidgets import (
    QButtonGroup,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QPushButton,
    QStackedWidget,
    QStatusBar,
    QVBoxLayout,
    QWidget,
)

from .. import __app_name__, __version__
from ..core.config import AppConfig
from ..core.queue import QueueManager
from .pages.audio_editor import AudioEditorPage
from .pages.dashboard import DashboardPage
from .pages.export_manager import ExportManagerPage
from .pages.queue_manager import QueueManagerPage
from .pages.settings_page import SettingsPage
from .pages.video_editor import VideoEditorPage
from .pages.visualizer_editor import VisualizerEditorPage

NAV_ITEMS = [
    ("Dashboard", "dashboard"),
    ("Video Editor", "video"),
    ("Audio Editor", "audio"),
    ("Visualizer", "visualizer"),
    ("Export", "export"),
    ("Queue", "queue"),
    ("Settings", "settings"),
]


class MainWindow(QMainWindow):
    def __init__(self, config: AppConfig, queue: QueueManager) -> None:
        super().__init__()
        self.config = config
        self.queue = queue
        self.setWindowTitle(f"{__app_name__} {__version__}")
        self.resize(1500, 900)
        self.setMinimumSize(1100, 700)

        # Central widget: side nav + stack.
        central = QWidget()
        root = QHBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        self._build_side_nav(root)
        self.stack = QStackedWidget()
        root.addWidget(self.stack, 1)

        self.setCentralWidget(central)
        self._build_pages()
        self._build_status_bar()
        self._build_menus()

    # ----- side nav --------------------------------------------------------
    def _build_side_nav(self, root_layout: QHBoxLayout) -> None:
        nav = QWidget()
        nav.setObjectName("SideNav")
        nav.setFixedWidth(220)
        layout = QVBoxLayout(nav)
        layout.setContentsMargins(16, 20, 16, 16)
        layout.setSpacing(6)

        brand = QLabel("◆  Video Loop Studio")
        brand.setObjectName("H2")
        brand.setStyleSheet("color: #ffffff; margin-bottom: 16px;")
        layout.addWidget(brand)

        self._nav_group = QButtonGroup(self)
        self._nav_group.setExclusive(True)
        for i, (label, _key) in enumerate(NAV_ITEMS):
            btn = QPushButton(label)
            btn.setCheckable(True)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.clicked.connect(lambda _checked=False, idx=i: self.stack.setCurrentIndex(idx))
            self._nav_group.addButton(btn, i)
            layout.addWidget(btn)
        layout.addStretch(1)

        version = QLabel(f"v{__version__}")
        version.setObjectName("Muted")
        layout.addWidget(version)

        root_layout.addWidget(nav)

    # ----- pages -----------------------------------------------------------
    def _build_pages(self) -> None:
        self.page_dashboard = DashboardPage(self.config)
        self.page_video = VideoEditorPage(self.config)
        self.page_audio = AudioEditorPage(self.config)
        self.page_visualizer = VisualizerEditorPage(self.config)
        self.page_export = ExportManagerPage(self.config, self.queue, self.page_video)
        self.page_queue = QueueManagerPage(self.queue)
        self.page_settings = SettingsPage(self.config)

        # Cross-page navigation: open exporter from dashboard.
        self.page_dashboard.openExport.connect(lambda: self._activate(4))
        self.page_dashboard.openVideo.connect(lambda: self._activate(1))

        for w in (
            self.page_dashboard,
            self.page_video,
            self.page_audio,
            self.page_visualizer,
            self.page_export,
            self.page_queue,
            self.page_settings,
        ):
            self.stack.addWidget(w)

        # Activate first nav button.
        first = self._nav_group.button(0)
        if first is not None:
            first.setChecked(True)

    def _activate(self, idx: int) -> None:
        btn = self._nav_group.button(idx)
        if btn is not None:
            btn.setChecked(True)
        self.stack.setCurrentIndex(idx)

    # ----- status bar ------------------------------------------------------
    def _build_status_bar(self) -> None:
        bar = QStatusBar()
        bar.setObjectName("StatusBar")
        self.setStatusBar(bar)
        bar.showMessage("Ready")

    # ----- menus -----------------------------------------------------------
    def _build_menus(self) -> None:
        menubar = self.menuBar()

        file_menu = menubar.addMenu("&File")
        new_act = QAction("New Project", self)
        new_act.setShortcut("Ctrl+N")
        new_act.triggered.connect(self.page_video.action_new_project)
        file_menu.addAction(new_act)

        open_act = QAction("Open Project…", self)
        open_act.setShortcut("Ctrl+O")
        open_act.triggered.connect(self.page_video.action_open_project)
        file_menu.addAction(open_act)

        save_act = QAction("Save Project", self)
        save_act.setShortcut("Ctrl+S")
        save_act.triggered.connect(self.page_video.action_save_project)
        file_menu.addAction(save_act)

        file_menu.addSeparator()
        quit_act = QAction("Quit", self)
        quit_act.setShortcut("Ctrl+Q")
        quit_act.triggered.connect(self.close)
        file_menu.addAction(quit_act)

        help_menu = menubar.addMenu("&Help")
        about_act = QAction("About Video Loop Studio", self)
        about_act.triggered.connect(self._show_about)
        help_menu.addAction(about_act)

    def _show_about(self) -> None:
        from PyQt6.QtWidgets import QMessageBox

        QMessageBox.about(
            self,
            "About Video Loop Studio",
            f"""<h3>{__app_name__}</h3>
            <p>Version {__version__}</p>
            <p>Professional seamless video looping studio with GPU acceleration,
            seamless loop engine, audio crossfade, music visualizer and batch export.</p>""",
        )

    # ----- shutdown --------------------------------------------------------
    def closeEvent(self, event) -> None:  # noqa: N802 - Qt API
        try:
            self.queue.shutdown(wait=False)
        except Exception:
            pass
        super().closeEvent(event)
