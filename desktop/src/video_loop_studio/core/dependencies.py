"""Runtime dependency / tool detection.

We never auto-install system binaries silently; instead we *detect* what is
available and produce a structured report that the UI can show to the user
with one-click "Open download page" actions.
"""
from __future__ import annotations

import importlib
import shutil
import subprocess
from dataclasses import dataclass


@dataclass
class DependencyStatus:
    name: str
    available: bool
    version: str | None = None
    details: str | None = None


def _python_module(name: str, attr: str = "__version__") -> DependencyStatus:
    try:
        mod = importlib.import_module(name)
        ver = str(getattr(mod, attr, "")) or None
        return DependencyStatus(name, True, ver)
    except Exception as exc:  # pragma: no cover - defensive
        return DependencyStatus(name, False, details=str(exc))


def _binary(name: str, version_arg: str = "-version") -> DependencyStatus:
    path = shutil.which(name)
    if not path:
        return DependencyStatus(name, False, details="not on PATH")
    try:
        out = subprocess.run(
            [name, version_arg],
            capture_output=True,
            text=True,
            timeout=4,
            check=False,
        )
        first = (out.stdout or out.stderr).splitlines()[0].strip() if (out.stdout or out.stderr) else ""
        return DependencyStatus(name, True, first, path)
    except (subprocess.SubprocessError, OSError) as exc:
        return DependencyStatus(name, True, None, f"{path} ({exc})")


def check_all() -> list[DependencyStatus]:
    return [
        _binary("ffmpeg"),
        _binary("ffprobe"),
        _python_module("PyQt6.QtCore"),
        _python_module("numpy"),
        _python_module("cv2"),
        _python_module("soundfile"),
        _python_module("psutil"),
        _python_module("PIL", attr="__version__"),
        _python_module("librosa"),
        _python_module("pydub"),
        _python_module("onnxruntime"),
    ]


def missing_required(report: list[DependencyStatus] | None = None) -> list[str]:
    """Return names of required deps that are missing."""
    required = {"ffmpeg", "ffprobe", "numpy", "cv2", "soundfile", "psutil", "PyQt6.QtCore"}
    report = report or check_all()
    return [r.name for r in report if r.name in required and not r.available]
