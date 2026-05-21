"""Seamless audio looping with equal-power crossfade and click suppression."""

from __future__ import annotations

import numpy as np

from .io import AudioClip


def _equal_power_curves(length: int) -> tuple[np.ndarray, np.ndarray]:
    """Return (fade_out, fade_in) curves of length ``length`` using sin/cos."""

    if length <= 0:
        return np.zeros(0, dtype=np.float32), np.zeros(0, dtype=np.float32)
    t = np.linspace(0.0, 1.0, length, dtype=np.float32)
    fade_out = np.cos(t * 0.5 * np.pi)
    fade_in = np.sin(t * 0.5 * np.pi)
    return fade_out, fade_in


def crossfade_loop(
    clip: AudioClip,
    *,
    target_duration: float,
    crossfade_ms: int = 250,
) -> AudioClip:
    """Repeat ``clip`` for ``target_duration`` seconds with crossfaded joins.

    The crossfade uses equal-power curves (sin/cos) which preserves perceived
    loudness across the join much better than a linear blend.
    """

    if clip.duration <= 0 or clip.samples.size == 0:
        return clip

    sr = clip.sample_rate
    samples = clip.samples.astype(np.float32, copy=False)
    if samples.ndim == 1:
        samples = samples[:, None]
    frames, _channels = samples.shape

    xfade_n = round(crossfade_ms / 1000.0 * sr)
    xfade_n = max(0, min(xfade_n, frames // 3))
    if xfade_n == 0:
        # Cheap path: integer repetition.
        repeats = max(1, int(np.ceil(target_duration * sr / max(frames, 1))))
        out = np.tile(samples, (repeats, 1))[: int(target_duration * sr)]
        return AudioClip(samples=out.astype(np.float32, copy=False), sample_rate=sr)

    fade_out, fade_in = _equal_power_curves(xfade_n)
    body = samples[:-xfade_n]
    tail = samples[-xfade_n:]
    head = samples[:xfade_n]
    join = (tail * fade_out[:, None]) + (head * fade_in[:, None])

    iter_len = body.shape[0] + join.shape[0]
    total_target = round(target_duration * sr)
    repeats = max(1, int(np.ceil(total_target / iter_len)))

    chunks = []
    for _ in range(repeats):
        chunks.append(body)
        chunks.append(join)
    out = np.concatenate(chunks, axis=0).astype(np.float32)[:total_target]
    return AudioClip(samples=out, sample_rate=sr)


def fade_in(clip: AudioClip, ms: int) -> AudioClip:
    sr = clip.sample_rate
    n = max(0, round(ms / 1000.0 * sr))
    if n == 0:
        return clip
    samples = clip.samples.astype(np.float32, copy=True)
    fade = np.linspace(0.0, 1.0, min(n, samples.shape[0]), dtype=np.float32)
    samples[: fade.shape[0]] *= fade[:, None]
    return AudioClip(samples=samples, sample_rate=sr)


def fade_out(clip: AudioClip, ms: int) -> AudioClip:
    sr = clip.sample_rate
    n = max(0, round(ms / 1000.0 * sr))
    if n == 0:
        return clip
    samples = clip.samples.astype(np.float32, copy=True)
    fade = np.linspace(1.0, 0.0, min(n, samples.shape[0]), dtype=np.float32)
    samples[-fade.shape[0] :] *= fade[:, None]
    return AudioClip(samples=samples, sample_rate=sr)
