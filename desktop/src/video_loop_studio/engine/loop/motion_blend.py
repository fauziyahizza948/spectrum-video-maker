"""Frame blending utilities used when stitching loop boundaries.

These are pure numpy implementations so they work in tests / headless contexts.
"""
from __future__ import annotations

from typing import Any


def _np() -> Any:
    try:
        import numpy as np  # type: ignore
    except ImportError as exc:  # pragma: no cover
        raise RuntimeError("numpy is required for motion blending") from exc
    return np


def crossfade(frame_a: Any, frame_b: Any, alpha: float) -> Any:
    """Linear crossfade. ``alpha=0`` returns ``frame_a``, ``alpha=1`` returns ``frame_b``."""
    _np()  # ensure numpy is importable before the math below.
    alpha = float(max(0.0, min(1.0, alpha)))
    a = frame_a.astype("float32")
    b = frame_b.astype("float32")
    out = (1.0 - alpha) * a + alpha * b
    return out.clip(0, 255).astype(frame_a.dtype)


def smoothstep(t: float) -> float:
    """Hermite ease-in-out used for cinematic transitions."""
    t = max(0.0, min(1.0, t))
    return t * t * (3.0 - 2.0 * t)


def cinematic_blend(frame_a: Any, frame_b: Any, alpha: float) -> Any:
    return crossfade(frame_a, frame_b, smoothstep(alpha))


def motion_warp_blend(frame_a: Any, frame_b: Any, alpha: float) -> Any:
    """Optical-flow-warped blend. Falls back to crossfade if OpenCV is unavailable."""
    try:
        import cv2  # type: ignore
    except ImportError:
        return crossfade(frame_a, frame_b, alpha)

    np = _np()
    g_a = cv2.cvtColor(frame_a, cv2.COLOR_BGR2GRAY)
    g_b = cv2.cvtColor(frame_b, cv2.COLOR_BGR2GRAY)
    flow = cv2.calcOpticalFlowFarneback(g_a, g_b, None, 0.5, 3, 15, 3, 5, 1.2, 0)

    h, w = g_a.shape
    grid_x, grid_y = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
    map_x = (grid_x + flow[..., 0] * alpha).astype("float32")
    map_y = (grid_y + flow[..., 1] * alpha).astype("float32")
    warped_a = cv2.remap(frame_a, map_x, map_y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    return crossfade(warped_a, frame_b, alpha)


def build_transition(
    tail: list[Any],
    head: list[Any],
    style: str = "crossfade",
) -> list[Any]:
    """Blend ``tail`` (end of clip) with ``head`` (start of clip) across an equal length.

    ``tail`` and ``head`` must already be the same length; the result is a list
    of blended frames covering the transition region.
    """
    if len(tail) != len(head):
        raise ValueError("tail and head must have the same length")

    n = len(tail)
    if n == 0:
        return []

    blender = {
        "crossfade": crossfade,
        "cinematic": cinematic_blend,
        "smooth_morph": cinematic_blend,
        "motion_blend": motion_warp_blend,
        "dynamic_dissolve": cinematic_blend,
    }.get(style, crossfade)

    out: list[Any] = []
    for i in range(n):
        alpha = (i + 1) / (n + 1)
        out.append(blender(tail[i], head[i], alpha))
    return out
