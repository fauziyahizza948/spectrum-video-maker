"""Video denoise / sharpen helpers (OpenCV-based, optional AI hooks)."""

from __future__ import annotations

import numpy as np


def denoise(frame: np.ndarray, strength: int = 7) -> np.ndarray:
    import cv2  # type: ignore

    if frame.size == 0:
        return frame
    return cv2.fastNlMeansDenoisingColored(frame, None, strength, strength, 7, 21)


def sharpen(frame: np.ndarray, amount: float = 1.2) -> np.ndarray:
    import cv2  # type: ignore

    blurred = cv2.GaussianBlur(frame, (0, 0), sigmaX=1.4)
    sharp = cv2.addWeighted(frame, 1.0 + amount, blurred, -amount, 0)
    return np.clip(sharp, 0, 255).astype(np.uint8)


def stabilize(frames: list[np.ndarray]) -> list[np.ndarray]:
    """Very cheap stabilizer: align each frame against a moving average."""

    import cv2  # type: ignore

    if len(frames) <= 2:
        return frames
    out = [frames[0]]
    base_gray = cv2.cvtColor(frames[0], cv2.COLOR_BGR2GRAY)
    accum_dx = 0.0
    accum_dy = 0.0
    for i in range(1, len(frames)):
        gray = cv2.cvtColor(frames[i], cv2.COLOR_BGR2GRAY)
        flow = cv2.calcOpticalFlowFarneback(base_gray, gray, None, 0.5, 3, 15, 3, 5, 1.1, 0)
        dx = -float(np.mean(flow[..., 0]))
        dy = -float(np.mean(flow[..., 1]))
        accum_dx = 0.85 * accum_dx + 0.15 * dx
        accum_dy = 0.85 * accum_dy + 0.15 * dy
        M = np.array([[1.0, 0.0, accum_dx], [0.0, 1.0, accum_dy]], dtype=np.float32)
        h, w = frames[i].shape[:2]
        out.append(cv2.warpAffine(frames[i], M, (w, h), borderMode=cv2.BORDER_REFLECT))
        base_gray = gray
    return out
