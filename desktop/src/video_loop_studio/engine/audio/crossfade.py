"""Equal-power crossfade, fade in/out, and seamless audio looping."""
from __future__ import annotations

from typing import Any

from .reader import AudioBuffer


def _np() -> Any:
    import numpy as np

    return np


def apply_fade(buf: AudioBuffer, fade_in: float = 0.0, fade_out: float = 0.0) -> AudioBuffer:
    np = _np()
    if buf.samples.size == 0:
        return buf
    samples = buf.samples.copy().astype("float32")
    sr = buf.sample_rate

    if fade_in > 0:
        n = min(samples.shape[0], int(fade_in * sr))
        if n > 0:
            env = np.linspace(0.0, 1.0, n, dtype="float32")
            if samples.ndim == 1:
                samples[:n] *= env
            else:
                samples[:n] *= env[:, None]

    if fade_out > 0:
        n = min(samples.shape[0], int(fade_out * sr))
        if n > 0:
            env = np.linspace(1.0, 0.0, n, dtype="float32")
            if samples.ndim == 1:
                samples[-n:] *= env
            else:
                samples[-n:] *= env[:, None]

    return AudioBuffer(samples=samples, sample_rate=sr)


def crossfade_loop(buf: AudioBuffer, crossfade_seconds: float = 0.5) -> AudioBuffer:
    """Make ``buf`` self-loop-friendly by crossfading its tail into its head.

    The result has the same length as the input but its first and last samples
    line up so that concatenating copies produces no click/pop.
    """
    np = _np()
    if buf.samples.size == 0 or crossfade_seconds <= 0:
        return buf

    sr = buf.sample_rate
    n = min(buf.samples.shape[0] // 2, int(crossfade_seconds * sr))
    if n <= 0:
        return buf

    samples = buf.samples.copy().astype("float32")

    # Equal-power crossfade curves.
    t = np.linspace(0.0, 1.0, n, dtype="float32")
    fade_out = np.cos(t * np.pi / 2)
    fade_in = np.sin(t * np.pi / 2)

    head = samples[:n]
    tail = samples[-n:]
    if samples.ndim == 1:
        mix = head * fade_in + tail * fade_out
        samples[:n] = mix
    else:
        mix = head * fade_in[:, None] + tail * fade_out[:, None]
        samples[:n] = mix

    # Trim the duplicated tail (we've folded it into the head).
    samples = samples[:-n]
    return AudioBuffer(samples=samples, sample_rate=sr)


def normalize(buf: AudioBuffer, target_peak: float = 0.97) -> AudioBuffer:
    np = _np()
    peak = float(np.max(np.abs(buf.samples))) if buf.samples.size else 0.0
    if peak <= 0:
        return buf
    gain = float(min(10.0, target_peak / peak))
    return AudioBuffer(samples=(buf.samples * gain).astype("float32"), sample_rate=buf.sample_rate)


def tile_to_duration(buf: AudioBuffer, duration_seconds: float) -> AudioBuffer:
    """Repeat ``buf`` until it reaches ``duration_seconds`` (truncated to fit)."""
    np = _np()
    if buf.samples.size == 0 or duration_seconds <= 0:
        return buf
    target = int(duration_seconds * buf.sample_rate)
    if buf.samples.shape[0] >= target:
        return AudioBuffer(samples=buf.samples[:target], sample_rate=buf.sample_rate)
    reps = int(np.ceil(target / buf.samples.shape[0]))
    tiled = np.tile(buf.samples, (reps,) if buf.samples.ndim == 1 else (reps, 1))
    tiled = tiled[:target] if tiled.ndim == 1 else tiled[:target, :]
    return AudioBuffer(samples=tiled.astype("float32"), sample_rate=buf.sample_rate)
