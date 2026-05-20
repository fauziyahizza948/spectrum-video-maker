"""ffprobe-based video metadata extraction."""
from __future__ import annotations

import json
import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path


@dataclass
class VideoMetadata:
    path: str
    duration: float
    width: int
    height: int
    fps: float
    codec: str
    bitrate: int
    has_audio: bool
    audio_codec: str | None
    audio_sample_rate: int | None
    audio_channels: int | None
    container: str

    @property
    def aspect(self) -> float:
        return self.width / self.height if self.height else 0.0


def _parse_fps(rate: str) -> float:
    """ffprobe returns '30000/1001' style fractions."""
    if not rate or rate == "0/0":
        return 0.0
    if "/" in rate:
        num, denom = rate.split("/", 1)
        try:
            n, d = float(num), float(denom)
            return n / d if d else 0.0
        except ValueError:
            return 0.0
    try:
        return float(rate)
    except ValueError:
        return 0.0


def probe(path: str | Path) -> VideoMetadata:
    """Return :class:`VideoMetadata` for ``path`` using ``ffprobe``."""
    ffprobe = shutil.which("ffprobe")
    if not ffprobe:
        raise RuntimeError("ffprobe not found on PATH. Install FFmpeg.")
    p = Path(path)
    if not p.exists():
        raise FileNotFoundError(p)

    cmd = [
        ffprobe,
        "-v",
        "error",
        "-print_format",
        "json",
        "-show_format",
        "-show_streams",
        str(p),
    ]
    out = subprocess.run(cmd, capture_output=True, text=True, check=False, timeout=30)
    if out.returncode != 0:
        raise RuntimeError(f"ffprobe failed: {out.stderr.strip()[:200]}")
    info = json.loads(out.stdout or "{}")

    fmt = info.get("format", {})
    streams = info.get("streams", [])
    video = next((s for s in streams if s.get("codec_type") == "video"), None)
    audio = next((s for s in streams if s.get("codec_type") == "audio"), None)

    if video is None:
        raise RuntimeError("No video stream found in file.")

    fps = _parse_fps(video.get("avg_frame_rate") or video.get("r_frame_rate") or "0/1")
    duration = float(fmt.get("duration") or video.get("duration") or 0.0)
    bitrate = int(fmt.get("bit_rate") or 0)

    return VideoMetadata(
        path=str(p),
        duration=duration,
        width=int(video.get("width") or 0),
        height=int(video.get("height") or 0),
        fps=fps,
        codec=str(video.get("codec_name") or ""),
        bitrate=bitrate,
        has_audio=audio is not None,
        audio_codec=str(audio.get("codec_name")) if audio else None,
        audio_sample_rate=int(audio.get("sample_rate")) if audio and audio.get("sample_rate") else None,
        audio_channels=int(audio.get("channels")) if audio and audio.get("channels") else None,
        container=str(fmt.get("format_name") or ""),
    )
