"""Detect which FFmpeg video encoders are usable on this machine.

We never trust the FFmpeg ``-encoders`` listing alone because NVENC/QSV/AMF can
be *listed* yet still fail to initialise (no driver, no GPU, container licence
issues). The detect routine runs a tiny dry-run encode for each hardware option
so the result reflects what will actually work.
"""
from __future__ import annotations

import shutil
import subprocess
from dataclasses import dataclass


@dataclass
class EncoderInfo:
    name: str
    family: str  # software | nvenc | qsv | amf | videotoolbox | vaapi
    container_hint: str = "mp4"
    label: str = ""


SOFTWARE_ENCODERS = [
    EncoderInfo("libx264", "software", "mp4", "x264 (CPU, broad compatibility)"),
    EncoderInfo("libx265", "software", "mp4", "x265/HEVC (CPU, smaller files)"),
    EncoderInfo("libvpx-vp9", "software", "webm", "VP9 (CPU, WebM)"),
]

HARDWARE_ENCODERS = [
    EncoderInfo("h264_nvenc", "nvenc", "mp4", "NVIDIA NVENC H.264"),
    EncoderInfo("hevc_nvenc", "nvenc", "mp4", "NVIDIA NVENC HEVC"),
    EncoderInfo("h264_qsv", "qsv", "mp4", "Intel Quick Sync H.264"),
    EncoderInfo("hevc_qsv", "qsv", "mp4", "Intel Quick Sync HEVC"),
    EncoderInfo("h264_amf", "amf", "mp4", "AMD AMF H.264"),
    EncoderInfo("h264_videotoolbox", "videotoolbox", "mp4", "Apple VideoToolbox H.264"),
    EncoderInfo("h264_vaapi", "vaapi", "mp4", "VA-API H.264 (Linux)"),
]


def _ffmpeg() -> str | None:
    return shutil.which("ffmpeg")


def _list_encoders() -> set[str]:
    ffmpeg = _ffmpeg()
    if not ffmpeg:
        return set()
    try:
        out = subprocess.run(
            [ffmpeg, "-hide_banner", "-encoders"],
            capture_output=True,
            text=True,
            timeout=8,
            check=False,
        )
    except (subprocess.SubprocessError, OSError):
        return set()
    names: set[str] = set()
    for line in (out.stdout or "").splitlines():
        line = line.strip()
        if not line or line.startswith("-") or line.startswith("V"):
            parts = line.split()
            if len(parts) >= 2 and len(parts[0]) <= 6:
                names.add(parts[1])
    return names


def _dry_run_encoder(name: str) -> bool:
    """Verify the encoder can actually start by piping a single frame to /dev/null."""
    ffmpeg = _ffmpeg()
    if not ffmpeg:
        return False
    cmd = [
        ffmpeg,
        "-hide_banner",
        "-loglevel",
        "error",
        "-f",
        "lavfi",
        "-i",
        "color=size=320x180:duration=0.1:rate=1:color=black",
        "-c:v",
        name,
        "-frames:v",
        "1",
        "-f",
        "null",
        "-",
    ]
    try:
        out = subprocess.run(cmd, capture_output=True, timeout=20, check=False)
    except (subprocess.SubprocessError, OSError):
        return False
    return out.returncode == 0


def available_video_encoders(probe_hardware: bool = True) -> list[EncoderInfo]:
    """Return the encoders that work on this machine, software first then hardware."""
    listed = _list_encoders()
    available: list[EncoderInfo] = []

    for enc in SOFTWARE_ENCODERS:
        if not listed or enc.name in listed:
            available.append(enc)

    if probe_hardware:
        for enc in HARDWARE_ENCODERS:
            if listed and enc.name not in listed:
                continue
            if _dry_run_encoder(enc.name):
                available.append(enc)

    # Always guarantee at least libx264 if ffmpeg is present (it's compiled in for nearly all builds).
    if not any(a.name == "libx264" for a in available) and _ffmpeg():
        available.insert(0, SOFTWARE_ENCODERS[0])
    return available


def pick_encoder(preference: str = "auto", available: list[EncoderInfo] | None = None) -> EncoderInfo:
    """Return the best matching :class:`EncoderInfo` for ``preference``."""
    available = available or available_video_encoders()
    if not available:
        # Fallback so callers don't have to guard for empty.
        return SOFTWARE_ENCODERS[0]

    if preference == "auto":
        # Hardware first if any.
        for enc in available:
            if enc.family != "software":
                return enc
        return available[0]

    for enc in available:
        if enc.name == preference:
            return enc
    return available[0]
