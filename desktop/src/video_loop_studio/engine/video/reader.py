"""Frame-by-frame video reader.

We use OpenCV's VideoCapture under the hood because it gives us direct numpy
arrays (BGR) and supports per-frame seeking which the loop engine relies on.
"""
from __future__ import annotations

from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    import numpy as np


class FrameReader:
    """Thin wrapper around ``cv2.VideoCapture`` with lazy import."""

    def __init__(self, path: str | Path) -> None:
        try:
            import cv2  # type: ignore
        except ImportError as exc:  # pragma: no cover
            raise RuntimeError("opencv-python is required for video reading") from exc
        self._cv2 = cv2
        self.path = str(path)
        self._cap = cv2.VideoCapture(self.path)
        if not self._cap.isOpened():
            raise RuntimeError(f"Cannot open video: {self.path}")

    # ----- properties ------------------------------------------------------
    @property
    def fps(self) -> float:
        return float(self._cap.get(self._cv2.CAP_PROP_FPS))

    @property
    def frame_count(self) -> int:
        return int(self._cap.get(self._cv2.CAP_PROP_FRAME_COUNT))

    @property
    def width(self) -> int:
        return int(self._cap.get(self._cv2.CAP_PROP_FRAME_WIDTH))

    @property
    def height(self) -> int:
        return int(self._cap.get(self._cv2.CAP_PROP_FRAME_HEIGHT))

    # ----- iteration -------------------------------------------------------
    def seek(self, frame_index: int) -> None:
        self._cap.set(self._cv2.CAP_PROP_POS_FRAMES, max(0, int(frame_index)))

    def read(self) -> Any | None:
        ok, frame = self._cap.read()
        if not ok:
            return None
        return frame

    def iter_frames(self, start: int = 0, end: int | None = None) -> Iterator[Any]:
        """Yield BGR frames as numpy arrays."""
        self.seek(start)
        end = end if end is not None else self.frame_count
        for _ in range(end - start):
            f = self.read()
            if f is None:
                break
            yield f

    def sample_frames(self, num: int) -> list[Any]:
        """Sample ``num`` frames evenly across the clip (used for thumbnails / similarity)."""
        total = self.frame_count
        if total <= 0:
            return []
        if num >= total:
            indices = list(range(total))
        else:
            step = total / num
            indices = [int(i * step) for i in range(num)]
        frames = []
        for idx in indices:
            self.seek(idx)
            f = self.read()
            if f is not None:
                frames.append(f)
        return frames

    def close(self) -> None:
        try:
            self._cap.release()
        except Exception:  # pragma: no cover
            pass

    def __enter__(self) -> FrameReader:
        return self

    def __exit__(self, *_exc: object) -> None:
        self.close()


@contextmanager
def open_reader(path: str | Path) -> Iterator[FrameReader]:
    r = FrameReader(path)
    try:
        yield r
    finally:
        r.close()


def thumbnail(path: str | Path, at_second: float = 1.0) -> np.ndarray | None:
    """Grab a single frame at ``at_second`` seconds for use as a thumbnail."""
    with open_reader(path) as r:
        idx = int(max(0, at_second) * (r.fps or 30))
        r.seek(min(idx, max(0, r.frame_count - 1)))
        return r.read()
