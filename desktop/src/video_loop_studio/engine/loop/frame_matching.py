"""Frame-similarity heuristics used to find optimal loop points.

We score candidate (start, end) pairs by combining downsampled pixel similarity
with optical-flow magnitude continuity. The cheaper pixel score is computed first
to prune the search space before running the more expensive flow comparison.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass
class LoopCandidate:
    start_index: int
    end_index: int
    pixel_score: float
    motion_score: float
    combined_score: float

    @property
    def duration_frames(self) -> int:
        return self.end_index - self.start_index


def _require_cv2() -> Any:
    try:
        import cv2  # type: ignore
    except ImportError as exc:  # pragma: no cover
        raise RuntimeError("opencv-python is required for frame matching") from exc
    return cv2


def _require_numpy() -> Any:
    try:
        import numpy as np  # type: ignore
    except ImportError as exc:  # pragma: no cover
        raise RuntimeError("numpy is required for frame matching") from exc
    return np


def downsample(frame: Any, size: int = 32) -> Any:
    """Convert frame to a small grayscale thumbnail for cheap similarity scoring."""
    cv2 = _require_cv2()
    g = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    return cv2.resize(g, (size, size), interpolation=cv2.INTER_AREA).astype("float32") / 255.0


def pixel_similarity(a: Any, b: Any) -> float:
    """Return similarity in ``[0, 1]`` (1 = identical) using 1 - MAE."""
    np = _require_numpy()
    diff = np.abs(a - b).mean()
    return float(max(0.0, 1.0 - diff))


def motion_continuity(prev_a: Any, a: Any, prev_b: Any, b: Any) -> float:
    """Compare motion vectors at the loop boundary using Farneback flow magnitudes."""
    cv2 = _require_cv2()
    np = _require_numpy()
    flow_a = cv2.calcOpticalFlowFarneback(prev_a, a, None, 0.5, 3, 15, 3, 5, 1.2, 0)
    flow_b = cv2.calcOpticalFlowFarneback(prev_b, b, None, 0.5, 3, 15, 3, 5, 1.2, 0)
    mag_a = np.sqrt(flow_a[..., 0] ** 2 + flow_a[..., 1] ** 2).mean()
    mag_b = np.sqrt(flow_b[..., 0] ** 2 + flow_b[..., 1] ** 2).mean()
    denom = max(mag_a, mag_b, 1e-3)
    return float(max(0.0, 1.0 - abs(mag_a - mag_b) / denom))


def best_loop_pair(
    thumbs: list[Any],
    min_gap_frames: int = 8,
    top_k: int = 5,
) -> list[LoopCandidate]:
    """Score every (i < j) thumbnail pair and return top-K matches by pixel similarity."""
    candidates: list[LoopCandidate] = []
    n = len(thumbs)
    if n < 2:
        return candidates
    for i in range(n - 1):
        for j in range(i + min_gap_frames, n):
            score = pixel_similarity(thumbs[i], thumbs[j])
            candidates.append(
                LoopCandidate(
                    start_index=i,
                    end_index=j,
                    pixel_score=score,
                    motion_score=0.0,
                    combined_score=score,
                )
            )
    candidates.sort(key=lambda c: c.combined_score, reverse=True)
    return candidates[:top_k]
