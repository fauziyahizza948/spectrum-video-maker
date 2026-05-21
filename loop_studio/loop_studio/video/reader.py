"""OpenCV-based video frame reader with sample/range helpers."""

from __future__ import annotations

from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

import numpy as np

from ..core.errors import MediaError


@contextmanager
def open_video(path: str | Path):
    import cv2  # type: ignore

    cap = cv2.VideoCapture(str(path))
    if not cap.isOpened():
        raise MediaError(f"Could not open video: {path}")
    try:
        yield cap
    finally:
        cap.release()


def read_frame_at(path: str | Path, index: int) -> np.ndarray:
    """Read a single frame (BGR uint8) at frame ``index``."""

    import cv2  # type: ignore

    with open_video(path) as cap:
        cap.set(cv2.CAP_PROP_POS_FRAMES, max(0, int(index)))
        ok, frame = cap.read()
        if not ok or frame is None:
            raise MediaError(f"Could not read frame {index} from {path}")
        return frame


def iter_frames(
    path: str | Path,
    start: int = 0,
    end: int | None = None,
    step: int = 1,
) -> Iterator[tuple[int, np.ndarray]]:
    """Yield ``(index, frame_bgr)`` for the requested range."""

    import cv2  # type: ignore

    with open_video(path) as cap:
        total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
        stop = total if end is None else min(total, int(end))
        idx = max(0, int(start))
        cap.set(cv2.CAP_PROP_POS_FRAMES, idx)
        while idx < stop:
            ok, frame = cap.read()
            if not ok or frame is None:
                return
            yield idx, frame
            idx += 1
            if step > 1:
                # Skip ahead by seeking, faster on long videos.
                cap.set(cv2.CAP_PROP_POS_FRAMES, idx + step - 1)
                idx += step - 1


def sample_indices(total_frames: int, sample_count: int) -> list[int]:
    """Choose ``sample_count`` evenly spaced indices."""

    if total_frames <= 0 or sample_count <= 0:
        return []
    if sample_count >= total_frames:
        return list(range(total_frames))
    step = total_frames / sample_count
    return [int(i * step) for i in range(sample_count)]
