"""Find the best frame pair for seamlessly looping a video.

The algorithm is a hybrid:

1. **Pixel similarity** -- mean structural similarity between candidate frame
   pairs (downscaled grayscale, fast).
2. **Optical flow continuity** -- motion vectors should be consistent so the
   eye perceives smooth motion across the loop join, not just a colour match.
3. **Edge histogram** -- penalise pairs where strong edges (subjects) are in
   wildly different positions.

The combined score is normalised to ``[0, 1]`` (higher = better).
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass
class MatchResult:
    start_index: int
    end_index: int
    score: float
    pixel_score: float
    motion_score: float
    edge_score: float


def _to_gray_small(frame: np.ndarray, target: int = 192) -> np.ndarray:
    """Downscale to ``target`` width (preserving aspect) and convert to gray."""

    import cv2  # type: ignore

    h, w = frame.shape[:2]
    if w <= 0 or h <= 0:
        return frame
    scale = target / float(max(w, 1))
    if scale < 1.0:
        new_w = max(1, round(w * scale))
        new_h = max(1, round(h * scale))
        frame = cv2.resize(frame, (new_w, new_h), interpolation=cv2.INTER_AREA)
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    return gray


def _pixel_similarity(a: np.ndarray, b: np.ndarray) -> float:
    """Return 1 / (1 + MSE) -- bounded similarity score in (0, 1]."""

    if a.shape != b.shape:
        return 0.0
    diff = a.astype(np.float32) - b.astype(np.float32)
    mse = float(np.mean(diff * diff))
    return 1.0 / (1.0 + mse / 64.0)


def _edge_similarity(a: np.ndarray, b: np.ndarray) -> float:
    import cv2  # type: ignore

    ea = cv2.Canny(a, 80, 160)
    eb = cv2.Canny(b, 80, 160)
    if ea.shape != eb.shape:
        return 0.0
    inter = float(np.logical_and(ea, eb).sum())
    union = float(np.logical_or(ea, eb).sum())
    if union <= 0:
        return 1.0
    return inter / union


def _motion_consistency(prev_a: np.ndarray, a: np.ndarray, b: np.ndarray, next_b: np.ndarray) -> float:
    """Compare optical flow leaving ``a`` with flow entering ``b``.

    A perfect loop has near-identical motion vectors at the join, so the
    viewer never perceives an instantaneous change in velocity.
    """

    import cv2  # type: ignore

    flow_a = cv2.calcOpticalFlowFarneback(
        prev_a, a, None, 0.5, 3, 15, 3, 5, 1.1, 0
    )
    flow_b = cv2.calcOpticalFlowFarneback(
        b, next_b, None, 0.5, 3, 15, 3, 5, 1.1, 0
    )
    if flow_a.shape != flow_b.shape:
        return 0.0
    diff = flow_a - flow_b
    mean_err = float(np.mean(np.linalg.norm(diff, axis=2)))
    return 1.0 / (1.0 + mean_err)


def find_best_loop(
    frames_gray: list[np.ndarray],
    *,
    min_length: int = 60,
    use_motion: bool = True,
    progress=None,
) -> MatchResult:
    """Search for the best (start, end) pair across all downsampled frames.

    Parameters
    ----------
    frames_gray:
        Pre-downscaled grayscale frames (use :func:`_to_gray_small`).
    min_length:
        Minimum loop length in frames -- the search excludes pairs closer
        together than this so we don't degenerate to a one-frame loop.
    use_motion:
        When ``True`` (and there are enough neighbouring frames), include the
        optical-flow continuity term.
    progress:
        Optional callable ``progress(fraction: float, message: str)``.
    """

    n = len(frames_gray)
    if n < min_length + 2:
        # Not enough frames for a meaningful match -- treat the whole clip as
        # the loop.
        return MatchResult(
            start_index=0,
            end_index=max(1, n - 1),
            score=0.5,
            pixel_score=0.5,
            motion_score=0.0,
            edge_score=0.0,
        )

    best = MatchResult(0, n - 1, -1.0, 0.0, 0.0, 0.0)

    # Heuristic: prefer an end frame near the end of the clip so we keep the
    # majority of the input footage. We scan all valid (start, end) pairs but
    # weight the score lightly toward longer loops.

    total_pairs = max(1, (n - min_length) ** 2 // 2)
    examined = 0

    for end in range(min_length, n):
        for start in range(0, end - min_length):
            pix = _pixel_similarity(frames_gray[start], frames_gray[end])

            edge = _edge_similarity(frames_gray[start], frames_gray[end])

            motion = 0.0
            if (
                use_motion
                and start > 0
                and end + 1 < n
            ):
                motion = _motion_consistency(
                    frames_gray[start - 1],
                    frames_gray[start],
                    frames_gray[end],
                    frames_gray[end + 1],
                )

            length_bonus = (end - start) / float(n)
            score = 0.55 * pix + 0.25 * motion + 0.15 * edge + 0.05 * length_bonus

            if score > best.score:
                best = MatchResult(start, end, score, pix, motion, edge)

            examined += 1
            if progress and examined % 256 == 0:
                progress(min(1.0, examined / total_pairs), "Searching frame pairs")

    if progress:
        progress(1.0, "Done")
    return best
