"""Base visualizer + helpers for FFT-based audio reactivity."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass
class VisualizerConfig:
    width: int = 1920
    height: int = 1080
    bands: int = 64
    color_bgr: tuple[int, int, int] = (255, 229, 0)  # BGR for OpenCV
    intensity: float = 1.0
    position: str = "bottom"  # top|bottom|center|fullscreen


def compute_fft_bands(samples: np.ndarray, sample_rate: int, bands: int) -> np.ndarray:
    """Return ``bands`` log-spaced magnitudes in ``[0, 1]``."""

    if samples.size == 0:
        return np.zeros(bands, dtype=np.float32)
    mono = samples.mean(axis=1) if samples.ndim == 2 else samples
    n = min(2048, mono.shape[0])
    window = np.hanning(n).astype(np.float32)
    chunk = mono[:n] * window
    spec = np.abs(np.fft.rfft(chunk)) + 1e-9
    db = 20.0 * np.log10(spec)
    db = np.clip((db + 80.0) / 80.0, 0.0, 1.0)
    freqs = np.fft.rfftfreq(n, d=1.0 / sample_rate)

    # Log-spaced band edges between 60 Hz and Nyquist.
    low = 60.0
    high = sample_rate / 2.0
    edges = np.logspace(np.log10(low), np.log10(high), bands + 1)
    out = np.zeros(bands, dtype=np.float32)
    for i in range(bands):
        sel = (freqs >= edges[i]) & (freqs < edges[i + 1])
        if np.any(sel):
            out[i] = float(np.mean(db[sel]))
    return out


class Visualizer:
    """Base class -- subclasses implement :meth:`draw_frame`."""

    def __init__(self, config: VisualizerConfig | None = None) -> None:
        self.config = config or VisualizerConfig()

    def draw_frame(self, canvas: np.ndarray, bands: np.ndarray) -> np.ndarray:
        """Render the visualizer onto ``canvas`` (BGR uint8) in-place + return."""

        raise NotImplementedError
