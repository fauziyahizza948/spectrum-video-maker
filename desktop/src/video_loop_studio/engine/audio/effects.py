"""Light-weight audio effects used as a fallback for the FFmpeg pipeline."""
from __future__ import annotations

from typing import Any

from .reader import AudioBuffer


def _np() -> Any:
    import numpy as np

    return np


def gain(buf: AudioBuffer, db: float) -> AudioBuffer:
    _np()  # ensure numpy is importable.
    factor = 10.0 ** (db / 20.0)
    return AudioBuffer(samples=(buf.samples * factor).astype("float32"), sample_rate=buf.sample_rate)


def low_pass(buf: AudioBuffer, cutoff_hz: float) -> AudioBuffer:
    np = _np()
    sr = buf.sample_rate
    rc = 1.0 / (2 * np.pi * cutoff_hz)
    dt = 1.0 / sr
    alpha = dt / (rc + dt)
    samples = buf.samples.astype("float32")
    out = np.empty_like(samples)
    if samples.ndim == 1:
        prev = samples[0]
        for i, s in enumerate(samples):
            prev = prev + alpha * (s - prev)
            out[i] = prev
    else:
        prev = samples[0].copy()
        for i in range(samples.shape[0]):
            prev = prev + alpha * (samples[i] - prev)
            out[i] = prev
    return AudioBuffer(samples=out, sample_rate=sr)


def reverb(buf: AudioBuffer, decay: float = 0.4, delay_ms: int = 60) -> AudioBuffer:
    """Crude single-tap reverb. Good enough for preview, not mastering."""
    np = _np()
    sr = buf.sample_rate
    delay = max(1, int(delay_ms * sr / 1000))
    samples = buf.samples.astype("float32")
    if samples.shape[0] <= delay:
        return buf
    if samples.ndim == 1:
        out = samples.copy()
        out[delay:] += decay * samples[:-delay]
    else:
        out = samples.copy()
        out[delay:, :] += decay * samples[:-delay, :]
    peak = float(np.max(np.abs(out)))
    if peak > 1.0:
        out = out / peak
    return AudioBuffer(samples=out, sample_rate=sr)


def limiter(buf: AudioBuffer, ceiling: float = 0.97) -> AudioBuffer:
    np = _np()
    out = np.clip(buf.samples, -ceiling, ceiling).astype("float32")
    return AudioBuffer(samples=out, sample_rate=buf.sample_rate)
