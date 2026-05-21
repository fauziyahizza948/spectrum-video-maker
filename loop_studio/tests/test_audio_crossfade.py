from __future__ import annotations

import numpy as np

from loop_studio.audio.crossfade import crossfade_loop, fade_in, fade_out
from loop_studio.audio.io import AudioClip


def _sine(seconds: float, sr: int = 48000, freq: float = 440.0) -> AudioClip:
    t = np.arange(int(seconds * sr)) / sr
    s = 0.3 * np.sin(2 * np.pi * freq * t).astype(np.float32)
    return AudioClip(samples=np.stack([s, s], axis=1), sample_rate=sr)


def test_crossfade_loop_length() -> None:
    clip = _sine(1.0)
    looped = crossfade_loop(clip, target_duration=5.0, crossfade_ms=100)
    assert looped.sample_rate == clip.sample_rate
    # within one frame of target
    assert abs(looped.samples.shape[0] - 5 * 48000) <= 1


def test_crossfade_loop_no_xfade() -> None:
    clip = _sine(0.5)
    looped = crossfade_loop(clip, target_duration=2.0, crossfade_ms=0)
    assert looped.samples.shape[0] == 2 * 48000


def test_fade_in_zero_at_start() -> None:
    clip = _sine(0.5)
    out = fade_in(clip, ms=50)
    assert abs(float(out.samples[0, 0])) < 1e-5


def test_fade_out_zero_at_end() -> None:
    clip = _sine(0.5)
    out = fade_out(clip, ms=50)
    assert abs(float(out.samples[-1, 0])) < 1e-5
