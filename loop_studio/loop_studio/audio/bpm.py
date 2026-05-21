"""BPM / beat detection (librosa with autocorrelation fallback)."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .io import AudioClip


@dataclass
class BeatInfo:
    bpm: float
    beats_seconds: list[float]
    confidence: float


def detect(clip: AudioClip) -> BeatInfo:
    """Return tempo + per-beat timestamps."""

    try:
        import librosa  # type: ignore
    except Exception:
        return _autocorr_bpm(clip)

    mono = clip.samples.mean(axis=1) if clip.samples.ndim == 2 else clip.samples
    tempo, beats = librosa.beat.beat_track(y=mono.astype(np.float32), sr=clip.sample_rate)
    times = librosa.frames_to_time(beats, sr=clip.sample_rate)
    bpm = float(np.atleast_1d(tempo)[0]) if tempo is not None else 0.0
    confidence = float(min(1.0, max(0.0, len(beats) / max(1.0, clip.duration))))
    return BeatInfo(bpm=bpm, beats_seconds=list(map(float, times)), confidence=confidence)


def _autocorr_bpm(clip: AudioClip) -> BeatInfo:
    """Very simple BPM estimate via energy envelope autocorrelation."""

    sr = clip.sample_rate
    if clip.samples.size == 0 or sr <= 0:
        return BeatInfo(bpm=0.0, beats_seconds=[], confidence=0.0)
    mono = clip.samples.mean(axis=1) if clip.samples.ndim == 2 else clip.samples
    window = max(1, sr // 100)  # ~10 ms
    env = np.convolve(np.abs(mono), np.ones(window) / window, mode="same")
    env -= env.mean()
    n = min(len(env), sr * 8)
    env = env[:n]
    ac = np.correlate(env, env, mode="full")[len(env) - 1 :]
    # Search BPM range 60..200 -> lag range
    lag_min = int(sr * 60 / 200)
    lag_max = int(sr * 60 / 60)
    if lag_max >= len(ac):
        return BeatInfo(bpm=0.0, beats_seconds=[], confidence=0.0)
    peak = lag_min + int(np.argmax(ac[lag_min:lag_max]))
    bpm = 60.0 * sr / max(peak, 1)
    interval = 60.0 / max(bpm, 1.0)
    beats = list(np.arange(0.0, clip.duration, interval).astype(float))
    return BeatInfo(bpm=bpm, beats_seconds=beats, confidence=0.3)
