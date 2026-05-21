"""Centralised structured logging for the application.

All modules should call :func:`get_logger` instead of constructing their own
``logging.getLogger`` so we get consistent formatting, rotating file output,
and crash recovery diagnostics.
"""

from __future__ import annotations

import logging
import logging.handlers
import sys
from pathlib import Path

from .paths import logs_dir

_FMT = "%(asctime)s | %(levelname)-7s | %(name)-30s | %(message)s"
_INSTALLED = False


def _install() -> None:
    global _INSTALLED
    if _INSTALLED:
        return

    log_path: Path = logs_dir() / "loop_studio.log"
    log_path.parent.mkdir(parents=True, exist_ok=True)

    root = logging.getLogger()
    root.setLevel(logging.INFO)

    formatter = logging.Formatter(_FMT)

    stream = logging.StreamHandler(sys.stdout)
    stream.setFormatter(formatter)
    root.addHandler(stream)

    rot = logging.handlers.RotatingFileHandler(
        log_path, maxBytes=5 * 1024 * 1024, backupCount=3, encoding="utf-8"
    )
    rot.setFormatter(formatter)
    root.addHandler(rot)

    _INSTALLED = True


def get_logger(name: str) -> logging.Logger:
    """Return a logger pre-configured with the application handlers."""

    _install()
    return logging.getLogger(name)


def set_level(level: int | str) -> None:
    """Change global log level at runtime (used by the Settings page)."""

    _install()
    logging.getLogger().setLevel(level)
