"""Application entry point.

Run via ``python -m loop_studio`` or the ``ai-loop-studio`` console script.
This module also exposes :func:`main` for ``main.py`` and PyInstaller.
"""

from __future__ import annotations

import os
import signal
import sys

from .core.logger import get_logger
from .core.settings import load as load_settings

log = get_logger(__name__)


def main(argv: list[str] | None = None) -> int:
    argv = list(argv) if argv is not None else list(sys.argv)

    # PyQt6 -- imported lazily so non-GUI tests don't need Qt.
    from PyQt6.QtCore import QCoreApplication
    from PyQt6.QtGui import QGuiApplication
    from PyQt6.QtWidgets import QApplication

    QCoreApplication.setApplicationName("AI Loop Studio")
    QCoreApplication.setOrganizationName("AILoopStudio")
    QGuiApplication.setHighDpiScaleFactorRoundingPolicy(
        QGuiApplication.highDpiScaleFactorRoundingPolicy()
    )

    app = QApplication(argv)
    app.setApplicationDisplayName("AI Loop Studio")

    # Make Ctrl+C in a terminal kill the GUI cleanly.
    signal.signal(signal.SIGINT, signal.SIG_DFL)

    settings = load_settings()
    log.info("Booting AI Loop Studio v%s (CWD=%s)", __import__("loop_studio").__version__, os.getcwd())

    from .ui.main_window import MainWindow

    window = MainWindow(settings)
    window.show()
    return app.exec()


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
