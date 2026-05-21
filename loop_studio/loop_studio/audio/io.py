"""Audio I/O -- decode/encode via soundfile (with FFmpeg fallback)."""

from __future__ import annotations

import subprocess
import tempfile
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from ..core.errors import MediaError
from ..core.logger import get_logger
from ..video.ffmpeg_wrapper import require_ffmpeg

log = get_logger(__name__)


@dataclass
class AudioClip:
    samples: np.ndarray  # shape (frames, channels), float32 in [-1, 1]
    sample_rate: int

    @property
    def channels(self) -> int:
        return int(self.samples.shape[1]) if self.samples.ndim == 2 else 1

    @property
    def duration(self) -> float:
        return self.samples.shape[0] / float(self.sample_rate) if self.sample_rate else 0.0


def _decode_via_ffmpeg(path: str | Path, target_sr: int | None = None) -> AudioClip:
    """Fallback decoder for compressed formats (m4a/aac/etc) using FFmpeg pipe."""

    ff = require_ffmpeg()
    sr = target_sr or 48000
    cmd = [
        ff,
        "-v",
        "error",
        "-i",
        str(path),
        "-f",
        "f32le",
        "-acodec",
        "pcm_f32le",
        "-ac",
        "2",
        "-ar",
        str(sr),
        "-",
    ]
    proc = subprocess.run(cmd, capture_output=True, check=False)
    if proc.returncode != 0 or not proc.stdout:
        raise MediaError(f"FFmpeg failed to decode audio {path}: {proc.stderr[-400:]!r}")
    data = np.frombuffer(proc.stdout, dtype=np.float32)
    if data.size % 2:
        data = data[:-1]
    data = data.reshape(-1, 2)
    return AudioClip(samples=data.copy(), sample_rate=sr)


def load(path: str | Path, target_sr: int | None = None) -> AudioClip:
    """Load an audio file. Returns float32 PCM in shape (frames, channels)."""

    p = Path(path)
    if not p.exists():
        raise MediaError(f"Audio file not found: {p}")
    try:
        import soundfile as sf  # type: ignore

        data, sr = sf.read(str(p), dtype="float32", always_2d=True)
    except Exception as exc:
        log.debug("soundfile read failed, falling back to ffmpeg: %s", exc)
        return _decode_via_ffmpeg(p, target_sr=target_sr)

    if target_sr and sr != target_sr:
        try:
            import librosa  # type: ignore

            resampled = librosa.resample(data.T, orig_sr=sr, target_sr=target_sr).T
            return AudioClip(samples=resampled.astype(np.float32, copy=False), sample_rate=target_sr)
        except Exception as exc:
            log.debug("librosa resample failed: %s -- falling back to ffmpeg pipe", exc)
            return _decode_via_ffmpeg(p, target_sr=target_sr)
    return AudioClip(samples=data.astype(np.float32, copy=False), sample_rate=int(sr))


def save_wav(clip: AudioClip, path: str | Path) -> Path:
    import soundfile as sf  # type: ignore

    sf.write(str(path), clip.samples, clip.sample_rate, subtype="PCM_16")
    return Path(path)


def extract_audio(video_path: str | Path, target_sr: int | None = None) -> AudioClip | None:
    """Demux the audio track of a video into an :class:`AudioClip`.

    Returns ``None`` if the video has no audio stream.
    """

    ff = require_ffmpeg()
    sr = target_sr or 48000
    tmp = Path(tempfile.gettempdir()) / f"loopstudio_audio_{Path(video_path).stem}.wav"
    cmd = [
        ff,
        "-v",
        "error",
        "-y",
        "-i",
        str(video_path),
        "-vn",
        "-acodec",
        "pcm_s16le",
        "-ac",
        "2",
        "-ar",
        str(sr),
        str(tmp),
    ]
    proc = subprocess.run(cmd, capture_output=True, check=False)
    if proc.returncode != 0:
        log.info("No usable audio track in %s", video_path)
        return None
    return load(tmp, target_sr=sr)
