"""Beat / BPM detection (uses librosa when available, falls back to onset envelope)."""
from __future__ import annotations

from dataclasses import dataclass

from .reader import AudioBuffer, to_mono


@dataclass
class BeatInfo:
    bpm: float
    beat_times: list[float]


def detect(buf: AudioBuffer) -> BeatInfo:
    """Return :class:`BeatInfo` for the given audio buffer.

    If :mod:`librosa` is not installed we fall back to a very rough envelope
    peak picker which is fine for visualiser sync but not for high-precision
    musical alignment.
    """
    try:
        import librosa  # type: ignore
    except ImportError:
        return _fallback_detect(buf)

    mono = to_mono(buf)
    tempo, beats = librosa.beat.beat_track(y=mono.samples, sr=mono.sample_rate)
    beat_times = librosa.frames_to_time(beats, sr=mono.sample_rate).tolist()

    if hasattr(tempo, "__len__"):
        tempo_val = float(tempo[0]) if len(tempo) > 0 else 0.0
    else:
        tempo_val = float(tempo)

    return BeatInfo(bpm=tempo_val, beat_times=beat_times)


def _fallback_detect(buf: AudioBuffer) -> BeatInfo:
    import numpy as np

    mono = to_mono(buf)
    sr = mono.sample_rate
    if mono.samples.size == 0:
        return BeatInfo(bpm=0.0, beat_times=[])

    window = max(1, int(sr * 0.02))  # 20ms windows
    n_windows = mono.samples.shape[0] // window
    if n_windows < 2:
        return BeatInfo(bpm=0.0, beat_times=[])
    env = np.abs(mono.samples[: window * n_windows].reshape(n_windows, window)).mean(axis=1)
    diff = np.diff(env, prepend=env[0])
    threshold = float(diff.mean() + 1.5 * diff.std())
    peaks: list[int] = []
    last = -10
    for i, v in enumerate(diff):
        if v > threshold and i - last > 10:  # >100ms between peaks
            peaks.append(i)
            last = i
    beat_times = [p * window / sr for p in peaks]
    if len(beat_times) < 2:
        return BeatInfo(bpm=0.0, beat_times=beat_times)
    interval = float(np.median(np.diff(beat_times)))
    bpm = 60.0 / interval if interval > 0 else 0.0
    return BeatInfo(bpm=bpm, beat_times=beat_times)
