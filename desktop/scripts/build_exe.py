"""Build a standalone executable with PyInstaller.

Run from the ``desktop/`` directory:

    pip install pyinstaller
    python scripts/build_exe.py
"""
from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ENTRY = ROOT / "run.py"


def main() -> int:
    if shutil.which("pyinstaller") is None:
        print("PyInstaller is not installed. Run: pip install pyinstaller", file=sys.stderr)
        return 1
    if not ENTRY.exists():
        print(f"Entry script missing: {ENTRY}", file=sys.stderr)
        return 1

    cmd = [
        "pyinstaller",
        "--noconfirm",
        "--name",
        "VideoLoopStudio",
        "--windowed",
        "--onefile",
        "--paths",
        str(ROOT / "src"),
        "--collect-all",
        "video_loop_studio",
        str(ENTRY),
    ]
    print(">>", " ".join(cmd))
    return subprocess.call(cmd, cwd=str(ROOT))


if __name__ == "__main__":
    raise SystemExit(main())
