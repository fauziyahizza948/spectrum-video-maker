"""Runtime dependency probing + auto-install hints.

We deliberately do NOT auto-execute installers in production -- we surface
missing components to the user via the dashboard. The functions here return
structured info so the UI can guide the user through resolution.

For FFmpeg we transparently fall back to the binary shipped by
``imageio-ffmpeg`` so the app works out-of-the-box even when no system
FFmpeg is installed.
"""

from __future__ import annotations

import importlib
import shutil
import subprocess
from dataclasses import dataclass
from functools import lru_cache

from .logger import get_logger

log = get_logger(__name__)


@dataclass
class DependencyStatus:
    name: str
    available: bool
    detail: str = ""
    install_hint: str = ""


@lru_cache(maxsize=1)
def ffmpeg_path() -> str | None:
    """Return the absolute path to a usable ffmpeg binary, or ``None``."""

    cli = shutil.which("ffmpeg")
    if cli:
        return cli
    try:
        from imageio_ffmpeg import get_ffmpeg_exe

        path = get_ffmpeg_exe()
        if path:
            return path
    except Exception as exc:  # pragma: no cover
        log.debug("imageio_ffmpeg unavailable: %s", exc)
    return None


def ffmpeg_version() -> str:
    path = ffmpeg_path()
    if not path:
        return ""
    try:
        out = subprocess.run(
            [path, "-version"], capture_output=True, text=True, timeout=5
        )
        first = out.stdout.splitlines()[0] if out.stdout else ""
        return first.strip()
    except (OSError, subprocess.SubprocessError):
        return ""


def detect_ffmpeg_encoders() -> list[str]:
    """Return the list of available encoders (h264, hevc, nvenc, qsv, ...)."""

    path = ffmpeg_path()
    if not path:
        return []
    try:
        out = subprocess.run(
            [path, "-hide_banner", "-encoders"], capture_output=True, text=True, timeout=8
        )
    except (OSError, subprocess.SubprocessError):
        return []
    encoders: list[str] = []
    for line in out.stdout.splitlines():
        line = line.strip()
        if not line or line.startswith("---") or line.startswith("Encoders:"):
            continue
        parts = line.split()
        if len(parts) >= 2 and parts[0].startswith("V"):
            encoders.append(parts[1])
    return encoders


def _module_status(import_name: str, install_pkg: str | None = None) -> DependencyStatus:
    try:
        mod = importlib.import_module(import_name)
        ver = getattr(mod, "__version__", "?")
        return DependencyStatus(import_name, True, f"version {ver}")
    except Exception as exc:
        return DependencyStatus(
            import_name,
            False,
            str(exc),
            install_hint=f"pip install {install_pkg or import_name}",
        )


def check_all() -> list[DependencyStatus]:
    """Aggregate dependency status (UI calls this to populate the dashboard)."""

    statuses: list[DependencyStatus] = []
    ff = ffmpeg_path()
    statuses.append(
        DependencyStatus(
            "ffmpeg",
            ff is not None,
            ffmpeg_version() if ff else "Not detected",
            install_hint="See https://ffmpeg.org/download.html (or pip install imageio-ffmpeg)",
        )
    )
    for module, pkg in [
        ("cv2", "opencv-python"),
        ("numpy", "numpy"),
        ("PIL", "Pillow"),
        ("soundfile", "soundfile"),
        ("librosa", "librosa"),
        ("scipy", "scipy"),
        ("psutil", "psutil"),
    ]:
        statuses.append(_module_status(module, pkg))

    # Optional AI stack -- absence is not an error.
    for module, pkg in [("torch", "torch"), ("onnxruntime", "onnxruntime")]:
        st = _module_status(module, pkg)
        if not st.available:
            st.detail = "Optional"
        statuses.append(st)

    return statuses
