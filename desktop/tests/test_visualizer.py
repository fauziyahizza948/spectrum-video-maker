"""Visualizer rendering smoke tests."""
from __future__ import annotations

import pytest

np = pytest.importorskip("numpy")

from video_loop_studio.engine.audio.reader import AudioBuffer  # noqa: E402
from video_loop_studio.engine.visualizer.spectrum import (  # noqa: E402
    VisualizerOptions,
    compute_fft_frames,
    render_bar,
    render_circle,
    render_spectrum,
    render_wave,
)


def _stub_magnitudes(n: int = 32):
    return np.linspace(0.1, 1.0, n).astype("float32")


def test_render_shapes():
    opts = VisualizerOptions(width=320, height=180, bar_count=32)
    mags = _stub_magnitudes(32)
    for fn in (render_spectrum, render_bar, render_circle, render_wave):
        canvas = fn(mags, opts)
        assert canvas.shape == (180, 320, 4)
        assert canvas.dtype == np.uint8


def test_compute_fft_frames_normalised():
    sr = 22050
    t = np.arange(sr // 2) / sr
    mono = np.sin(2 * np.pi * 1000 * t).astype("float32")
    buf = AudioBuffer(samples=mono, sample_rate=sr)
    frames = compute_fft_frames(buf, fps=30, bar_count=16)
    assert frames.shape[1] == 16
    assert frames.max() <= 1.0 + 1e-5
    assert frames.min() >= 0.0
