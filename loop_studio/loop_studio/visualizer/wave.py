"""Continuous waveform visualizer."""

from __future__ import annotations

import numpy as np

from .base import Visualizer


class WaveVisualizer(Visualizer):
    def draw_frame(self, canvas: np.ndarray, bands: np.ndarray) -> np.ndarray:
        import cv2  # type: ignore

        h, w = canvas.shape[:2]
        n = len(bands)
        if n < 2:
            return canvas
        xs = np.linspace(0, w - 1, n).astype(np.int32)
        center = h // 2
        amplitude = (h // 4) * self.config.intensity
        ys = (center - bands * amplitude).astype(np.int32)
        pts = np.stack([xs, ys], axis=1).reshape(-1, 1, 2)
        cv2.polylines(canvas, [pts], isClosed=False, color=self.config.color_bgr, thickness=3, lineType=cv2.LINE_AA)
        return canvas
