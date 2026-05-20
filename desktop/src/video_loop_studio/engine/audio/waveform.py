"""Waveform downsampling for fast UI rendering."""
from __future__ import annotations

from typing import Any

from .reader import AudioBuffer


def waveform_peaks(buf: AudioBuffer, num_bins: int = 800) -> Any:
    """Return a (num_bins, 2) array of (min, max) sample values for visual rendering."""
    import numpy as np

    mono = buf.samples if buf.samples.ndim == 1 else buf.samples.mean(axis=1)
    n = mono.shape[0]
    if n == 0 or num_bins <= 0:
        return np.zeros((max(1, num_bins), 2), dtype="float32")

    bin_size = max(1, n // num_bins)
    bins = mono[: bin_size * num_bins].reshape(num_bins, bin_size)
    peaks = np.stack([bins.min(axis=1), bins.max(axis=1)], axis=1).astype("float32")
    return peaks


def rms(buf: AudioBuffer, num_bins: int = 800) -> Any:
    """Per-bin RMS envelope, useful for beat reactive visualisation."""
    import numpy as np

    mono = buf.samples if buf.samples.ndim == 1 else buf.samples.mean(axis=1)
    n = mono.shape[0]
    if n == 0 or num_bins <= 0:
        return np.zeros((max(1, num_bins),), dtype="float32")

    bin_size = max(1, n // num_bins)
    bins = mono[: bin_size * num_bins].reshape(num_bins, bin_size)
    return np.sqrt((bins**2).mean(axis=1)).astype("float32")
