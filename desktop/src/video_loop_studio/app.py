"""Application bootstrap."""
from __future__ import annotations

import logging
import sys


def main(argv: list[str] | None = None) -> int:
    from PyQt6.QtCore import Qt
    from PyQt6.QtWidgets import QApplication

    from .core.config import load_config
    from .core.logger import setup_logging
    from .core.queue import QueueManager
    from .ui.main_window import MainWindow
    from .ui.theme import apply_theme

    log_path = setup_logging(level=logging.INFO)
    logging.getLogger(__name__).info("Booting Video Loop Studio, logs: %s", log_path)

    argv = argv if argv is not None else sys.argv
    QApplication.setAttribute(Qt.ApplicationAttribute.AA_EnableHighDpiScaling, True)
    app = QApplication(argv)
    app.setApplicationName("Video Loop Studio")
    app.setOrganizationName("Spectrum Video Maker")
    apply_theme(app)

    config = load_config()
    queue = QueueManager(max_workers=2)

    window = MainWindow(config, queue)
    window.show()
    return app.exec()


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
