"""Probe media files for resolution, fps, codec, duration, bitrate.

Prefers ``ffprobe`` when available (more accurate); falls back to OpenCV.
"""

from __future__ import annotations

import json
import subprocess
from dataclasses import dataclass
from pathlib import Path

from ..core.errors import MediaError
from ..core.logger import get_logger
from .ffmpeg_wrapper import ffprobe_path

log = get_logger(__name__)


@dataclass
class VideoMetadata:
    path: str
    width: int
    height: int
    fps: float
    duration: float
    frame_count: int
    codec: str
    bitrate: int  # bits per second
    pixel_format: str
    has_audio: bool
    audio_codec: str | None
    audio_sample_rate: int | None
    audio_channels: int | None

    @property
    def aspect_ratio(self) -> float:
        return (self.width / self.height) if self.height else 0.0


def _ffprobe(path: str | Path) -> VideoMetadata | None:
    cli = ffprobe_path()
    if not cli:
        return None
    cmd = [
        cli,
        "-v",
        "error",
        "-print_format",
        "json",
        "-show_format",
        "-show_streams",
        str(path),
    ]
    try:
        out = subprocess.run(cmd, capture_output=True, text=True, timeout=15, check=False)
    except (OSError, subprocess.SubprocessError) as exc:
        log.debug("ffprobe failed: %s", exc)
        return None
    if out.returncode != 0:
        log.debug("ffprobe rc=%s stderr=%s", out.returncode, out.stderr[-400:])
        return None
    try:
        data = json.loads(out.stdout or "{}")
    except json.JSONDecodeError:
        return None

    fmt = data.get("format", {})
    streams = data.get("streams", []) or []
    video = next((s for s in streams if s.get("codec_type") == "video"), None)
    audio = next((s for s in streams if s.get("codec_type") == "audio"), None)
    if video is None:
        return None

    width = int(video.get("width", 0))
    height = int(video.get("height", 0))

    # Robust fps parsing -- "30000/1001" form.
    fps = 0.0
    rate = video.get("avg_frame_rate") or video.get("r_frame_rate") or "0/1"
    if "/" in rate:
        num, _, den = rate.partition("/")
        try:
            n = float(num)
            d = float(den) if den else 1.0
            fps = n / d if d else 0.0
        except ValueError:
            fps = 0.0

    duration = float(fmt.get("duration") or video.get("duration") or 0.0)
    frame_count = int(video.get("nb_frames") or (duration * fps if fps else 0))
    bitrate = int(fmt.get("bit_rate") or video.get("bit_rate") or 0)

    return VideoMetadata(
        path=str(path),
        width=width,
        height=height,
        fps=fps,
        duration=duration,
        frame_count=frame_count,
        codec=str(video.get("codec_name", "?")),
        bitrate=bitrate,
        pixel_format=str(video.get("pix_fmt", "?")),
        has_audio=audio is not None,
        audio_codec=str(audio.get("codec_name")) if audio else None,
        audio_sample_rate=int(audio.get("sample_rate")) if audio and audio.get("sample_rate") else None,
        audio_channels=int(audio.get("channels")) if audio and audio.get("channels") else None,
    )


def _opencv_fallback(path: str | Path) -> VideoMetadata:
    try:
        import cv2  # type: ignore
    except Exception as exc:  # pragma: no cover
        raise MediaError(f"OpenCV not available and ffprobe failed for {path}: {exc}") from exc

    cap = cv2.VideoCapture(str(path))
    if not cap.isOpened():
        raise MediaError(f"Could not open video: {path}")
    try:
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        fps = float(cap.get(cv2.CAP_PROP_FPS) or 0.0)
        frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
        duration = (frames / fps) if fps else 0.0
    finally:
        cap.release()

    return VideoMetadata(
        path=str(path),
        width=width,
        height=height,
        fps=fps,
        duration=duration,
        frame_count=frames,
        codec="?",
        bitrate=0,
        pixel_format="?",
        has_audio=False,
        audio_codec=None,
        audio_sample_rate=None,
        audio_channels=None,
    )


def probe(path: str | Path) -> VideoMetadata:
    """Return metadata for ``path`` (uses ffprobe first, OpenCV as fallback)."""

    p = Path(path)
    if not p.exists():
        raise MediaError(f"File does not exist: {p}")
    md = _ffprobe(p)
    if md is not None:
        return md
    return _opencv_fallback(p)
