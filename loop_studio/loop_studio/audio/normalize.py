"""Loudness / peak normalisation."""

from __future__ import annotations

import math

import numpy as np

from .io import AudioClip


def peak_normalize(clip: AudioClip, target_db: float = -1.0) -> AudioClip:
    """Bring the peak amplitude up (or down) to ``target_db`` dBFS."""

    if clip.samples.size == 0:
        return clip
    peak = float(np.max(np.abs(clip.samples)))
    if peak <= 1e-9:
        return clip
    target_linear = 10.0 ** (target_db / 20.0)
    gain = target_linear / peak
    out = np.clip(clip.samples * gain, -1.0, 1.0).astype(np.float32, copy=False)
    return AudioClip(samples=out, sample_rate=clip.sample_rate)


def rms_normalize(clip: AudioClip, target_db: float = -20.0) -> AudioClip:
    """RMS-based normalisation (better for music than peak)."""

    if clip.samples.size == 0:
        return clip
    rms = float(np.sqrt(np.mean(clip.samples ** 2)))
    if rms <= 1e-9:
        return clip
    target_linear = 10.0 ** (target_db / 20.0)
    gain = target_linear / rms
    out = np.clip(clip.samples * gain, -1.0, 1.0).astype(np.float32, copy=False)
    return AudioClip(samples=out, sample_rate=clip.sample_rate)


def estimate_lufs(clip: AudioClip) -> float:
    """Rough integrated-loudness estimate (simplified ITU-R BS.1770).

    Not a certified meter -- intended for the UI's relative loudness display.
    """

    if clip.samples.size == 0:
        return -float("inf")
    rms = float(np.sqrt(np.mean(clip.samples ** 2) + 1e-12))
    return 20.0 * math.log10(rms) - 0.691  # K-weighting constant approximation
