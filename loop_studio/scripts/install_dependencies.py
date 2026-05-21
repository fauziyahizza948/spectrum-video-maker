"""Convenience script: install runtime dependencies + optional FFmpeg fallback.

Run this once after cloning::

    python scripts/install_dependencies.py
"""

from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def run(cmd: list[str]) -> int:
    print("→", " ".join(cmd))
    return subprocess.call(cmd)


def main() -> int:
    if shutil.which(sys.executable) is None:  # pragma: no cover
        print("Could not locate Python interpreter")
        return 1
    pip = [sys.executable, "-m", "pip"]
    rc = run([*pip, "install", "-r", str(ROOT / "requirements.txt")])
    if rc != 0:
        return rc
    # imageio-ffmpeg always provides a usable fallback so the app boots even
    # without a system FFmpeg.
    print("Verifying imageio-ffmpeg binary…")
    try:
        from imageio_ffmpeg import get_ffmpeg_exe  # type: ignore
    except Exception as exc:
        print("imageio-ffmpeg unavailable:", exc)
        return 0
    print("FFmpeg fallback:", get_ffmpeg_exe())
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
