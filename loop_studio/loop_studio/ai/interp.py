"""Frame interpolation -- RIFE/DAIN wrapper with optical-flow fallback."""

from __future__ import annotations

import numpy as np

from ..video.transitions import motion_blend


def interpolate(a: np.ndarray, b: np.ndarray, factor: int = 2) -> list[np.ndarray]:
    """Insert ``factor - 1`` frames between ``a`` and ``b``.

    Without AI models this uses the in-house optical-flow morph from
    :mod:`loop_studio.video.transitions`.
    """

    factor = max(1, int(factor))
    if factor == 1:
        return [a]
    inserted = []
    for i in range(factor - 1):
        alpha = (i + 1) / factor
        inserted.append(motion_blend(a, b, alpha))
    return [a, *inserted]
