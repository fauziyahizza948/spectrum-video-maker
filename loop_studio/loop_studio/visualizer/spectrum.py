"""Classic mirrored spectrum visualizer."""

from __future__ import annotations

import numpy as np

from .base import Visualizer


class SpectrumVisualizer(Visualizer):
    def draw_frame(self, canvas: np.ndarray, bands: np.ndarray) -> np.ndarray:
        h, w = canvas.shape[:2]
        n = len(bands)
        if n == 0:
            return canvas
        band_w = max(1, w // (n * 2))
        center_y = h - h // 6 if self.config.position == "bottom" else h // 2
        max_h = h // 3
        color = self.config.color_bgr
        for i, b in enumerate(bands):
            x_left = w // 2 - (i + 1) * band_w
            x_right = w // 2 + i * band_w
            bar_h = int(b * max_h * self.config.intensity)
            if bar_h <= 0:
                continue
            for x in (x_left, x_right):
                if 0 <= x < w:
                    y0 = max(0, center_y - bar_h)
                    canvas[y0:center_y, max(0, x) : min(w, x + band_w - 1)] = color
        return canvas
