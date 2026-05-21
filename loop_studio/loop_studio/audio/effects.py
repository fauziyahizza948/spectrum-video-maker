"""Audio effects (reverb, echo, EQ, compressor, limiter, bass boost, stereo widen).

These are intentionally light DSP -- they sound musical and run in
real-time on CPU without a third-party DAW.
"""

from __future__ import annotations

import numpy as np

from .io import AudioClip


def echo(clip: AudioClip, delay_ms: int = 350, decay: float = 0.45) -> AudioClip:
    sr = clip.sample_rate
    delay = max(1, int(delay_ms / 1000.0 * sr))
    samples = clip.samples.astype(np.float32, copy=True)
    out = np.copy(samples)
    out[delay:] += samples[:-delay] * decay
    np.clip(out, -1.0, 1.0, out=out)
    return AudioClip(samples=out, sample_rate=sr)


def reverb(clip: AudioClip, room_size: float = 0.55, wet: float = 0.35) -> AudioClip:
    """A simple multi-tap delay reverb (Schroeder-style)."""

    sr = clip.sample_rate
    samples = clip.samples.astype(np.float32, copy=True)
    delays = [int(d * sr / 1000.0) for d in (29, 37, 41, 53)]
    feedbacks = [room_size * f for f in (0.7, 0.65, 0.55, 0.5)]
    accumulator = np.zeros_like(samples)
    for d, fb in zip(delays, feedbacks, strict=True):
        if d <= 0 or d >= samples.shape[0]:
            continue
        tap = np.zeros_like(samples)
        tap[d:] = samples[:-d] * fb
        accumulator += tap
    out = (1.0 - wet) * samples + wet * accumulator
    np.clip(out, -1.0, 1.0, out=out)
    return AudioClip(samples=out, sample_rate=sr)


def bass_boost(clip: AudioClip, gain_db: float = 6.0) -> AudioClip:
    """Single biquad low-shelf around 120Hz."""

    return _biquad_shelf(clip, freq=120.0, gain_db=gain_db, kind="low")


def treble_boost(clip: AudioClip, gain_db: float = 3.0) -> AudioClip:
    return _biquad_shelf(clip, freq=8000.0, gain_db=gain_db, kind="high")


def _biquad_shelf(clip: AudioClip, *, freq: float, gain_db: float, kind: str) -> AudioClip:
    sr = clip.sample_rate
    A = 10.0 ** (gain_db / 40.0)
    w0 = 2.0 * np.pi * freq / sr
    alpha = np.sin(w0) / np.sqrt(2.0)
    cos_w0 = np.cos(w0)
    if kind == "low":
        b0 = A * ((A + 1) - (A - 1) * cos_w0 + 2 * np.sqrt(A) * alpha)
        b1 = 2 * A * ((A - 1) - (A + 1) * cos_w0)
        b2 = A * ((A + 1) - (A - 1) * cos_w0 - 2 * np.sqrt(A) * alpha)
        a0 = (A + 1) + (A - 1) * cos_w0 + 2 * np.sqrt(A) * alpha
        a1 = -2 * ((A - 1) + (A + 1) * cos_w0)
        a2 = (A + 1) + (A - 1) * cos_w0 - 2 * np.sqrt(A) * alpha
    else:
        b0 = A * ((A + 1) + (A - 1) * cos_w0 + 2 * np.sqrt(A) * alpha)
        b1 = -2 * A * ((A - 1) + (A + 1) * cos_w0)
        b2 = A * ((A + 1) + (A - 1) * cos_w0 - 2 * np.sqrt(A) * alpha)
        a0 = (A + 1) - (A - 1) * cos_w0 + 2 * np.sqrt(A) * alpha
        a1 = 2 * ((A - 1) - (A + 1) * cos_w0)
        a2 = (A + 1) - (A - 1) * cos_w0 - 2 * np.sqrt(A) * alpha

    b = np.array([b0, b1, b2]) / a0
    a = np.array([1.0, a1 / a0, a2 / a0])

    try:
        from scipy.signal import lfilter  # type: ignore

        samples = clip.samples.astype(np.float32, copy=True)
        for ch in range(samples.shape[1]):
            samples[:, ch] = lfilter(b, a, samples[:, ch])
        np.clip(samples, -1.0, 1.0, out=samples)
        return AudioClip(samples=samples, sample_rate=sr)
    except Exception:
        return clip


def compressor(clip: AudioClip, threshold_db: float = -18.0, ratio: float = 3.0) -> AudioClip:
    """Soft-knee feed-forward compressor."""

    samples = clip.samples.astype(np.float32, copy=True)
    threshold = 10.0 ** (threshold_db / 20.0)
    abs_s = np.abs(samples) + 1e-9
    over = abs_s > threshold
    gain = np.ones_like(samples)
    gain[over] = (threshold + (abs_s[over] - threshold) / ratio) / abs_s[over]
    out = samples * gain
    np.clip(out, -1.0, 1.0, out=out)
    return AudioClip(samples=out, sample_rate=clip.sample_rate)


def limiter(clip: AudioClip, ceiling_db: float = -0.3) -> AudioClip:
    ceiling = 10.0 ** (ceiling_db / 20.0)
    samples = clip.samples.astype(np.float32, copy=True)
    np.clip(samples, -ceiling, ceiling, out=samples)
    return AudioClip(samples=samples, sample_rate=clip.sample_rate)


def stereo_widen(clip: AudioClip, amount: float = 0.5) -> AudioClip:
    if clip.samples.ndim != 2 or clip.samples.shape[1] < 2:
        return clip
    samples = clip.samples.astype(np.float32, copy=True)
    mid = (samples[:, 0] + samples[:, 1]) / 2.0
    side = (samples[:, 0] - samples[:, 1]) / 2.0
    side *= 1.0 + amount
    out = np.stack([mid + side, mid - side], axis=1)
    np.clip(out, -1.0, 1.0, out=out)
    return AudioClip(samples=out, sample_rate=clip.sample_rate)
