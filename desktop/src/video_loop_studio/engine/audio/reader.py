"""Audio file loading."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any


@dataclass
class AudioBuffer:
    samples: Any  # ndarray shape (n,) mono or (n, ch)
    sample_rate: int

    @property
    def duration(self) -> float:
        n = self.samples.shape[0]
        return n / self.sample_rate if self.sample_rate else 0.0

    @property
    def channels(self) -> int:
        return 1 if self.samples.ndim == 1 else self.samples.shape[1]


def read_audio(path: str | Path, target_sr: int | None = None) -> AudioBuffer:
    """Read an audio file into a numpy buffer.

    Uses :mod:`soundfile` first (covers WAV/FLAC/OGG) and falls back to
    :mod:`pydub` for compressed formats like MP3/M4A/AAC.
    """
    import numpy as np

    p = Path(path)
    if not p.exists():
        raise FileNotFoundError(p)

    try:
        import soundfile as sf  # type: ignore

        data, sr = sf.read(str(p), always_2d=False)
        buf = AudioBuffer(samples=np.asarray(data, dtype=np.float32), sample_rate=int(sr))
    except Exception:
        # Fall back to pydub for compressed formats.
        try:
            from pydub import AudioSegment  # type: ignore
        except ImportError as exc:  # pragma: no cover
            raise RuntimeError(
                "Cannot decode this audio. Install pydub (and FFmpeg) for compressed formats."
            ) from exc
        seg = AudioSegment.from_file(str(p))
        arr = np.array(seg.get_array_of_samples(), dtype=np.float32)
        if seg.channels > 1:
            arr = arr.reshape((-1, seg.channels))
        # Normalise based on the segment's sample width (bytes).
        max_int = float(2 ** (8 * seg.sample_width - 1))
        arr = arr / max_int
        buf = AudioBuffer(samples=arr, sample_rate=int(seg.frame_rate))

    if target_sr and buf.sample_rate != target_sr:
        try:
            import librosa  # type: ignore

            mono = buf.samples if buf.samples.ndim == 1 else buf.samples.mean(axis=1)
            resampled = librosa.resample(mono.astype(np.float32), orig_sr=buf.sample_rate, target_sr=target_sr)
            buf = AudioBuffer(samples=resampled, sample_rate=target_sr)
        except ImportError:
            # Best-effort if librosa is missing: leave native sample-rate.
            pass

    return buf


def to_mono(buf: AudioBuffer) -> AudioBuffer:
    import numpy as np

    if buf.samples.ndim == 1:
        return buf
    return AudioBuffer(samples=buf.samples.mean(axis=1).astype(np.float32), sample_rate=buf.sample_rate)
