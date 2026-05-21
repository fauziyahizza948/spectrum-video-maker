"""Per-frame transition kernels used at the loop join.

All transitions take two BGR uint8 frames (``a`` and ``b``) and a 0..1
``alpha`` factor where 0 returns ``a`` and 1 returns ``b``.
"""

from __future__ import annotations

import numpy as np


def crossfade(a: np.ndarray, b: np.ndarray, alpha: float) -> np.ndarray:
    """Straight linear blend -- safe default."""

    alpha = float(np.clip(alpha, 0.0, 1.0))
    if a.shape != b.shape:
        return a if alpha < 0.5 else b
    return (a.astype(np.float32) * (1.0 - alpha) + b.astype(np.float32) * alpha).astype(np.uint8)


def dissolve(a: np.ndarray, b: np.ndarray, alpha: float) -> np.ndarray:
    """Dynamic dissolve via per-pixel noise threshold (organic feel)."""

    alpha = float(np.clip(alpha, 0.0, 1.0))
    if a.shape != b.shape:
        return crossfade(a, b, alpha)
    noise = np.random.default_rng(0xA10A).random(a.shape[:2]).astype(np.float32)
    mask = (noise <= alpha)[..., None]
    return np.where(mask, b, a)


def cinematic(a: np.ndarray, b: np.ndarray, alpha: float) -> np.ndarray:
    """S-curve cross-fade with subtle brightness lift in the middle -- cinematic feel."""

    alpha = float(np.clip(alpha, 0.0, 1.0))
    # Smoothstep
    s = alpha * alpha * (3.0 - 2.0 * alpha)
    blend = crossfade(a, b, s)
    # Lift the midpoint slightly to disguise residual mismatch.
    lift = 1.0 + 0.06 * (1.0 - abs(0.5 - alpha) * 2.0)
    return np.clip(blend.astype(np.float32) * lift, 0, 255).astype(np.uint8)


def motion_blend(a: np.ndarray, b: np.ndarray, alpha: float) -> np.ndarray:
    """Optical-flow-based morph between ``a`` and ``b``.

    Uses Farneback flow to warp ``a`` toward ``b`` (and vice versa), then
    blends. This delivers a noticeably smoother transition than a straight
    cross-fade for handheld/landscape footage.
    """

    import cv2  # type: ignore

    alpha = float(np.clip(alpha, 0.0, 1.0))
    if a.shape != b.shape:
        return crossfade(a, b, alpha)

    gray_a = cv2.cvtColor(a, cv2.COLOR_BGR2GRAY)
    gray_b = cv2.cvtColor(b, cv2.COLOR_BGR2GRAY)
    flow_ab = cv2.calcOpticalFlowFarneback(
        gray_a, gray_b, None, 0.5, 3, 15, 3, 5, 1.1, 0
    )
    flow_ba = -flow_ab

    h, w = a.shape[:2]
    coords_x, coords_y = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))

    map_x_a = coords_x + flow_ab[..., 0] * alpha
    map_y_a = coords_y + flow_ab[..., 1] * alpha
    warped_a = cv2.remap(a, map_x_a, map_y_a, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

    map_x_b = coords_x + flow_ba[..., 0] * (1.0 - alpha)
    map_y_b = coords_y + flow_ba[..., 1] * (1.0 - alpha)
    warped_b = cv2.remap(b, map_x_b, map_y_b, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

    return crossfade(warped_a, warped_b, alpha)


def morph(a: np.ndarray, b: np.ndarray, alpha: float) -> np.ndarray:
    """Alias for :func:`motion_blend` -- intended for branded transition presets."""

    return motion_blend(a, b, alpha)


TRANSITIONS = {
    "crossfade": crossfade,
    "dissolve": dissolve,
    "cinematic": cinematic,
    "motion_blend": motion_blend,
    "morph": morph,
}


def get(name: str):
    """Look up a transition function by name (case-insensitive)."""

    return TRANSITIONS.get(name.lower(), crossfade)
