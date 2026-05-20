#!/usr/bin/env python3
"""Entry point for running Video Loop Studio without installing the package.

Usage:
    python run.py
"""
from __future__ import annotations

import sys
from pathlib import Path

SRC = Path(__file__).resolve().parent / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from video_loop_studio.app import main  # noqa: E402

if __name__ == "__main__":
    raise SystemExit(main())
