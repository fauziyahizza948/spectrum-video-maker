"""Flat bar visualizer (left-to-right)."""

from __future__ import annotations

import numpy as np

from .base import Visualizer


class BarVisualizer(Visualizer):
    def draw_frame(self, canvas: np.ndarray, bands: np.ndarray) -> np.ndarray:
        h, w = canvas.shape[:2]
        n = len(bands)
        if n == 0:
            return canvas
        bw = max(1, w // n)
        base_y = h - 10
        max_h = h // 3
        color = self.config.color_bgr
        for i, b in enumerate(bands):
            bar_h = int(b * max_h * self.config.intensity)
            if bar_h <= 0:
                continue
            x = i * bw
            canvas[max(0, base_y - bar_h) : base_y, x : min(w, x + bw - 2)] = color
        return canvas
