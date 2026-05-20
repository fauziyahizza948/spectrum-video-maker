"""Pure-numpy music visualisers.

These functions render straight to RGBA numpy arrays so they can be either
displayed on a Qt widget (via ``QImage.fromBuffer``) or composited onto video
frames during export.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from ..audio.reader import AudioBuffer, to_mono


@dataclass
class VisualizerOptions:
    width: int = 1280
    height: int = 360
    bar_count: int = 64
    accent_rgb: tuple[int, int, int] = (108, 92, 231)
    bg_rgb: tuple[int, int, int] = (12, 14, 24)
    sensitivity: float = 1.5
    smoothing: float = 0.6


def compute_fft_frames(buf: AudioBuffer, fps: float, bar_count: int = 64) -> Any:
    """Return ``(num_video_frames, bar_count)`` magnitude spectrum.

    We split the audio into frames of ``sample_rate / fps`` samples, run an FFT,
    and bin the magnitude into ``bar_count`` log-spaced buckets. Values are
    normalised to ``[0, 1]``.
    """
    import numpy as np

    mono = to_mono(buf).samples
    sr = buf.sample_rate
    samples_per_frame = max(64, int(sr / max(fps, 1.0)))
    n_frames = mono.shape[0] // samples_per_frame
    if n_frames <= 0 or bar_count <= 0:
        return np.zeros((1, bar_count), dtype="float32")

    out = np.zeros((n_frames, bar_count), dtype="float32")
    bin_edges = np.geomspace(2, samples_per_frame // 2, num=bar_count + 1).astype(int)

    window = np.hanning(samples_per_frame).astype("float32")
    for i in range(n_frames):
        chunk = mono[i * samples_per_frame : (i + 1) * samples_per_frame] * window
        spec = np.abs(np.fft.rfft(chunk))
        for j in range(bar_count):
            lo, hi = bin_edges[j], max(bin_edges[j] + 1, bin_edges[j + 1])
            if hi <= spec.shape[0]:
                out[i, j] = float(spec[lo:hi].mean())

    peak = float(out.max())
    if peak > 0:
        out = out / peak
    return out


def _new_canvas(w: int, h: int, bg: tuple[int, int, int]) -> Any:
    import numpy as np

    canvas = np.zeros((h, w, 4), dtype="uint8")
    canvas[..., 0] = bg[0]
    canvas[..., 1] = bg[1]
    canvas[..., 2] = bg[2]
    canvas[..., 3] = 255
    return canvas


def _draw_rect(canvas: Any, x: int, y: int, w: int, h: int, rgb: tuple[int, int, int]) -> None:
    h_canvas, w_canvas = canvas.shape[:2]
    x0 = max(0, x)
    y0 = max(0, y)
    x1 = min(w_canvas, x + w)
    y1 = min(h_canvas, y + h)
    if x1 <= x0 or y1 <= y0:
        return
    canvas[y0:y1, x0:x1, 0] = rgb[0]
    canvas[y0:y1, x0:x1, 1] = rgb[1]
    canvas[y0:y1, x0:x1, 2] = rgb[2]
    canvas[y0:y1, x0:x1, 3] = 255


def render_bar(magnitudes: Any, opts: VisualizerOptions) -> Any:
    """Bar visualiser. ``magnitudes`` is a 1D array of length ``opts.bar_count``."""
    canvas = _new_canvas(opts.width, opts.height, opts.bg_rgb)
    n = magnitudes.shape[0]
    if n == 0:
        return canvas
    bar_w = max(2, opts.width // (n + 1))
    gap = max(1, bar_w // 4)
    inner = bar_w - gap
    for i in range(n):
        mag = float(min(1.0, magnitudes[i] * opts.sensitivity))
        bar_h = int(mag * opts.height * 0.9)
        x = i * bar_w
        y = opts.height - bar_h
        _draw_rect(canvas, x, y, inner, bar_h, opts.accent_rgb)
    return canvas


def render_spectrum(magnitudes: Any, opts: VisualizerOptions) -> Any:
    """Mirror-symmetric spectrum (classic equaliser look)."""
    canvas = _new_canvas(opts.width, opts.height, opts.bg_rgb)
    n = magnitudes.shape[0]
    if n == 0:
        return canvas
    half_w = opts.width // 2
    bar_w = max(2, half_w // (n + 1))
    inner = max(1, bar_w - 2)
    mid_y = opts.height // 2
    for i in range(n):
        mag = float(min(1.0, magnitudes[i] * opts.sensitivity))
        h = int(mag * opts.height * 0.45)
        x_right = half_w + i * bar_w
        x_left = half_w - (i + 1) * bar_w
        _draw_rect(canvas, x_right, mid_y - h, inner, h * 2, opts.accent_rgb)
        _draw_rect(canvas, x_left, mid_y - h, inner, h * 2, opts.accent_rgb)
    return canvas


def render_circle(magnitudes: Any, opts: VisualizerOptions) -> Any:
    """Circle/ring visualiser with bars radiating outward."""
    import numpy as np

    canvas = _new_canvas(opts.width, opts.height, opts.bg_rgb)
    n = magnitudes.shape[0]
    if n == 0:
        return canvas
    cx, cy = opts.width // 2, opts.height // 2
    base_r = min(cx, cy) // 3
    max_len = min(cx, cy) - base_r - 6
    for i in range(n):
        ang = (i / n) * 2 * np.pi
        mag = float(min(1.0, magnitudes[i] * opts.sensitivity))
        length = int(mag * max_len)
        x0 = int(cx + np.cos(ang) * base_r)
        y0 = int(cy + np.sin(ang) * base_r)
        x1 = int(cx + np.cos(ang) * (base_r + length))
        y1 = int(cy + np.sin(ang) * (base_r + length))
        _bresenham(canvas, x0, y0, x1, y1, opts.accent_rgb, thickness=2)
    return canvas


def render_wave(magnitudes: Any, opts: VisualizerOptions) -> Any:
    """Smooth waveform/ribbon visualiser."""
    import numpy as np

    canvas = _new_canvas(opts.width, opts.height, opts.bg_rgb)
    n = magnitudes.shape[0]
    if n < 2:
        return canvas
    xs = np.linspace(0, opts.width - 1, n).astype(int)
    mid = opts.height // 2
    ys = (mid - np.clip(magnitudes, 0, 1) * opts.sensitivity * mid * 0.9).astype(int)
    for i in range(1, n):
        _bresenham(canvas, int(xs[i - 1]), int(ys[i - 1]), int(xs[i]), int(ys[i]), opts.accent_rgb, thickness=2)
    return canvas


def _bresenham(canvas: Any, x0: int, y0: int, x1: int, y1: int, rgb: tuple[int, int, int], thickness: int = 1) -> None:
    """Naive thick-line drawer. Adequate for visualiser output."""
    h_canvas, w_canvas = canvas.shape[:2]
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        for ox in range(-thickness // 2, thickness // 2 + 1):
            for oy in range(-thickness // 2, thickness // 2 + 1):
                px, py = x0 + ox, y0 + oy
                if 0 <= px < w_canvas and 0 <= py < h_canvas:
                    canvas[py, px, 0] = rgb[0]
                    canvas[py, px, 1] = rgb[1]
                    canvas[py, px, 2] = rgb[2]
                    canvas[py, px, 3] = 255
        if x0 == x1 and y0 == y1:
            return
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy
