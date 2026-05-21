"""Radial / circular spectrum visualizer."""

from __future__ import annotations

import numpy as np

from .base import Visualizer


class CircleVisualizer(Visualizer):
    def draw_frame(self, canvas: np.ndarray, bands: np.ndarray) -> np.ndarray:
        import cv2  # type: ignore

        h, w = canvas.shape[:2]
        n = len(bands)
        if n == 0:
            return canvas
        cx, cy = w // 2, h // 2
        r0 = min(w, h) // 6
        r_max = min(w, h) // 3
        color = self.config.color_bgr
        for i, b in enumerate(bands):
            angle = 2.0 * np.pi * i / n
            r1 = r0 + int(b * (r_max - r0) * self.config.intensity)
            x0 = int(cx + r0 * np.cos(angle))
            y0 = int(cy + r0 * np.sin(angle))
            x1 = int(cx + r1 * np.cos(angle))
            y1 = int(cy + r1 * np.sin(angle))
            cv2.line(canvas, (x0, y0), (x1, y1), color, 2, lineType=cv2.LINE_AA)
        cv2.circle(canvas, (cx, cy), r0, color, 1, lineType=cv2.LINE_AA)
        return canvas
