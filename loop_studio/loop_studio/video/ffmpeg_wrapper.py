"""Thin, typed wrapper around FFmpeg with GPU encoder auto-detection.

The wrapper does not own any temp files -- callers pass absolute paths --
because the export queue, live streamer, and AI pipelines have very
different lifecycle needs.
"""

from __future__ import annotations

import shlex
import shutil
import subprocess
from collections.abc import Iterable, Iterator
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from ..core.dependency import detect_ffmpeg_encoders, ffmpeg_path
from ..core.errors import DependencyError, ExportError
from ..core.logger import get_logger

log = get_logger(__name__)


@dataclass
class EncoderCapabilities:
    has_nvenc_h264: bool = False
    has_nvenc_hevc: bool = False
    has_qsv_h264: bool = False
    has_qsv_hevc: bool = False
    has_amf_h264: bool = False
    has_amf_hevc: bool = False
    has_videotoolbox_h264: bool = False
    has_libx264: bool = False
    has_libx265: bool = False
    has_libvpx_vp9: bool = False

    def best_encoder(self, codec: str, prefer: str = "auto") -> str:
        """Pick the best encoder for ``codec`` in {"h264","h265","vp9"}."""

        codec = codec.lower()
        if prefer != "auto" and prefer:
            return prefer
        if codec in {"h264", "avc"}:
            for name, present in [
                ("h264_nvenc", self.has_nvenc_h264),
                ("h264_qsv", self.has_qsv_h264),
                ("h264_amf", self.has_amf_h264),
                ("h264_videotoolbox", self.has_videotoolbox_h264),
                ("libx264", self.has_libx264),
            ]:
                if present:
                    return name
            return "libx264"
        if codec in {"h265", "hevc"}:
            for name, present in [
                ("hevc_nvenc", self.has_nvenc_hevc),
                ("hevc_qsv", self.has_qsv_hevc),
                ("hevc_amf", self.has_amf_hevc),
                ("libx265", self.has_libx265),
            ]:
                if present:
                    return name
            return "libx265"
        if codec == "vp9":
            return "libvpx-vp9"
        if codec == "gif":
            return "gif"
        return "libx264"


@lru_cache(maxsize=1)
def encoders() -> EncoderCapabilities:
    available = set(detect_ffmpeg_encoders())
    cap = EncoderCapabilities(
        has_nvenc_h264="h264_nvenc" in available,
        has_nvenc_hevc="hevc_nvenc" in available,
        has_qsv_h264="h264_qsv" in available,
        has_qsv_hevc="hevc_qsv" in available,
        has_amf_h264="h264_amf" in available,
        has_amf_hevc="hevc_amf" in available,
        has_videotoolbox_h264="h264_videotoolbox" in available,
        has_libx264="libx264" in available,
        has_libx265="libx265" in available,
        has_libvpx_vp9="libvpx-vp9" in available,
    )
    log.info("FFmpeg encoders detected: %s", cap)
    return cap


def require_ffmpeg() -> str:
    path = ffmpeg_path()
    if not path:
        raise DependencyError(
            "FFmpeg is not installed. Install it from https://ffmpeg.org "
            "or run `pip install imageio-ffmpeg`."
        )
    return path


def ffprobe_path() -> str | None:
    cli = shutil.which("ffprobe")
    if cli:
        return cli
    # Some imageio-ffmpeg builds also bundle ffprobe next to ffmpeg.
    ff = ffmpeg_path()
    if ff:
        candidate = Path(ff).with_name("ffprobe")
        if candidate.exists():
            return str(candidate)
    return None


def run(args: Iterable[str], *, check: bool = True, timeout: int | None = None) -> subprocess.CompletedProcess:
    """Run an FFmpeg command and return the completed process.

    Raises :class:`ExportError` on non-zero exit so callers don't need to
    inspect return codes manually.
    """

    cmd = [require_ffmpeg(), *list(args)]
    log.debug("ffmpeg: %s", shlex.join(cmd))
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, check=False)
    except (OSError, subprocess.SubprocessError) as exc:
        raise ExportError(f"Failed to invoke FFmpeg: {exc}") from exc
    if check and proc.returncode != 0:
        raise ExportError(
            f"FFmpeg exited {proc.returncode}.\n"
            f"stderr (tail): {proc.stderr[-2000:]}"
        )
    return proc


def stream(args: Iterable[str]) -> subprocess.Popen[str]:
    """Spawn FFmpeg as a streaming subprocess.

    Used by the export queue (for live progress parsing from stderr) and by
    the RTMP live streamer (which keeps the process alive indefinitely).
    """

    cmd = [require_ffmpeg(), *list(args)]
    log.debug("ffmpeg(stream): %s", shlex.join(cmd))
    return subprocess.Popen(
        cmd,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        bufsize=1,
    )


def parse_progress(line: str) -> dict[str, str]:
    """Parse a single ``-progress pipe:1`` line into a dict.

    FFmpeg emits ``key=value`` pairs separated by newlines. Callers loop
    over stdout and forward the keys they care about (out_time_ms, speed,
    progress).
    """

    if "=" not in line:
        return {}
    key, _, value = line.partition("=")
    return {key.strip(): value.strip()}


def iter_progress(proc: subprocess.Popen[str]) -> Iterator[dict[str, str]]:
    """Yield grouped progress dicts from an FFmpeg subprocess started with ``-progress pipe:1``."""

    bucket: dict[str, str] = {}
    if not proc.stdout:
        return
    for raw in proc.stdout:
        line = raw.strip()
        if not line:
            continue
        bucket.update(parse_progress(line))
        if line.startswith("progress="):
            yield bucket.copy()
            bucket.clear()
