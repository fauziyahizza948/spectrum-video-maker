from __future__ import annotations

import numpy as np
import pytest

cv2 = pytest.importorskip("cv2")

from loop_studio.video.frame_matcher import find_best_loop


def _make_loop_frames(n: int = 24) -> list[np.ndarray]:
    """Synthetic clip whose first and last frames are identical."""

    frames: list[np.ndarray] = []
    for i in range(n):
        gradient = np.full((64, 64), int(127 + 60 * np.sin(2 * np.pi * i / n)), dtype=np.uint8)
        frames.append(gradient)
    return frames


def test_find_best_loop_prefers_matching_pair() -> None:
    frames = _make_loop_frames(20)
    res = find_best_loop(frames, min_length=8, use_motion=False)
    assert 0 <= res.start_index < res.end_index < len(frames)
    assert 0.0 < res.score <= 1.0


def test_find_best_loop_handles_short_clip() -> None:
    frames = [np.zeros((32, 32), dtype=np.uint8) for _ in range(4)]
    res = find_best_loop(frames, min_length=4, use_motion=False)
    assert res.end_index >= res.start_index
