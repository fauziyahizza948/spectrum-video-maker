"""PyInstaller helper -- bundle the desktop app into a single executable.

Usage::

    python scripts/build_exe.py

Produces ``dist/AILoopStudio[.exe]``. Add ``--onedir`` to the command line
when distributing on Windows so the AV scan time is reasonable.
"""

from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main(argv: list[str] | None = None) -> int:
    argv = list(argv) if argv is not None else sys.argv[1:]
    if shutil.which("pyinstaller") is None:
        print("PyInstaller is not installed. Run `pip install pyinstaller`.")
        return 1

    dist = ROOT / "dist"
    work = ROOT / "build"
    ROOT / "AILoopStudio.spec"

    onefile = "--onedir" not in argv
    common = [
        "pyinstaller",
        "--name",
        "AILoopStudio",
        "--noconfirm",
        "--clean",
        f"--workpath={work}",
        f"--distpath={dist}",
        f"--specpath={ROOT}",
        "--windowed" if sys.platform != "linux" else "--noconsole",
        "--hidden-import",
        "PyQt6.sip",
        "--collect-submodules",
        "loop_studio",
        "--paths",
        str(ROOT),
        str(ROOT / "main.py"),
    ]
    if onefile:
        common.insert(2, "--onefile")
    icon = ROOT / "assets" / "icons" / "app.ico"
    if icon.exists():
        common[2:2] = ["--icon", str(icon)]

    cmd = common + [a for a in argv if a != "--onedir"]
    print("Running:", " ".join(cmd))
    return subprocess.call(cmd, cwd=str(ROOT))


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
