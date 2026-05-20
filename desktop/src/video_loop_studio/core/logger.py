"""Structured logging."""
from __future__ import annotations

import logging
import logging.handlers
from datetime import datetime
from pathlib import Path

from ..utils.paths import logs_dir

_INITIALIZED = False


def setup_logging(level: int = logging.INFO) -> Path:
    """Initialise application-wide logging. Idempotent. Returns the log file path."""
    global _INITIALIZED

    log_file = logs_dir() / f"vls-{datetime.now():%Y%m%d}.log"

    if _INITIALIZED:
        return log_file

    fmt = logging.Formatter(
        "%(asctime)s [%(levelname)-7s] %(name)s: %(message)s",
        datefmt="%H:%M:%S",
    )

    root = logging.getLogger()
    root.setLevel(level)

    # Clear pre-existing handlers (e.g. when running under pytest).
    for h in list(root.handlers):
        root.removeHandler(h)

    sh = logging.StreamHandler()
    sh.setFormatter(fmt)
    root.addHandler(sh)

    fh = logging.handlers.RotatingFileHandler(
        log_file, maxBytes=2_000_000, backupCount=5, encoding="utf-8"
    )
    fh.setFormatter(fmt)
    root.addHandler(fh)

    _INITIALIZED = True
    return log_file


def get_logger(name: str) -> logging.Logger:
    return logging.getLogger(name)
