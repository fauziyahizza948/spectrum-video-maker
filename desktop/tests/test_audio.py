"""Audio crossfade / waveform tests."""
from __future__ import annotations

import pytest

np = pytest.importorskip("numpy")

from video_loop_studio.engine.audio.crossfade import (  # noqa: E402
    apply_fade,
    crossfade_loop,
    normalize,
    tile_to_duration,
)
from video_loop_studio.engine.audio.reader import AudioBuffer  # noqa: E402
from video_loop_studio.engine.audio.waveform import rms, waveform_peaks  # noqa: E402


def _sine(duration_s: float = 1.0, freq: float = 440.0, sr: int = 22050):
    t = np.arange(int(duration_s * sr)) / sr
    return AudioBuffer(samples=np.sin(2 * np.pi * freq * t).astype("float32"), sample_rate=sr)


def test_fade_in_starts_at_zero():
    buf = _sine(1.0)
    out = apply_fade(buf, fade_in=0.2)
    n = int(0.2 * buf.sample_rate)
    # First sample is forced to ~0 by the linear envelope.
    assert abs(out.samples[0]) < 1e-3
    # Sample at the boundary is near full amplitude.
    assert abs(out.samples[n - 1]) > 0.9 * abs(buf.samples[n - 1])


def test_fade_out_ends_at_zero():
    buf = _sine(1.0)
    out = apply_fade(buf, fade_out=0.2)
    assert abs(out.samples[-1]) < 1e-3


def test_crossfade_loop_endpoints_align():
    buf = _sine(1.0, freq=110.0)
    looped = crossfade_loop(buf, crossfade_seconds=0.1)
    # Length is reduced by the crossfade length.
    expected_len = buf.samples.shape[0] - int(0.1 * buf.sample_rate)
    assert abs(looped.samples.shape[0] - expected_len) <= 1
    # Concatenating two cycles should not introduce a giant discontinuity.
    cycle = looped.samples
    boundary_delta = abs(float(cycle[0]) - float(cycle[-1]))
    assert boundary_delta < 0.5


def test_normalize_peaks_to_target():
    buf = AudioBuffer(samples=np.array([0.1, -0.1, 0.05], dtype="float32"), sample_rate=44100)
    out = normalize(buf, target_peak=0.9)
    assert np.max(np.abs(out.samples)) == pytest.approx(0.9, abs=1e-3)


def test_tile_to_duration_exact():
    buf = _sine(0.5)
    out = tile_to_duration(buf, 2.0)
    assert abs(out.samples.shape[0] - int(2.0 * buf.sample_rate)) <= 1


def test_waveform_peaks_shape():
    buf = _sine(1.0)
    peaks = waveform_peaks(buf, num_bins=128)
    assert peaks.shape == (128, 2)
    assert (peaks[:, 1] >= peaks[:, 0]).all()


def test_rms_envelope_positive():
    buf = _sine(1.0)
    env = rms(buf, num_bins=64)
    assert env.shape == (64,)
    assert (env >= 0).all()
    assert env.max() > 0.1
