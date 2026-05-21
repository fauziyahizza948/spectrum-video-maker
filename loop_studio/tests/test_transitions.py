from __future__ import annotations

import numpy as np
import pytest

cv2 = pytest.importorskip("cv2")

from loop_studio.video.transitions import cinematic, crossfade, dissolve, get, motion_blend


def _checker(h: int = 32, w: int = 32, color: tuple[int, int, int] = (200, 100, 50)) -> np.ndarray:
    img = np.zeros((h, w, 3), dtype=np.uint8)
    img[: h // 2] = color
    return img


def test_crossfade_endpoints() -> None:
    a = _checker(color=(255, 0, 0))
    b = _checker(color=(0, 0, 255))
    assert np.array_equal(crossfade(a, b, 0.0), a)
    assert np.array_equal(crossfade(a, b, 1.0), b)


def test_dissolve_dims_match() -> None:
    a = _checker(color=(10, 20, 30))
    b = _checker(color=(200, 150, 100))
    assert dissolve(a, b, 0.5).shape == a.shape


def test_cinematic_returns_uint8() -> None:
    a = _checker()
    b = _checker(color=(0, 200, 200))
    out = cinematic(a, b, 0.5)
    assert out.dtype == np.uint8


def test_motion_blend_runs() -> None:
    a = _checker(color=(120, 200, 50))
    b = _checker(color=(50, 120, 200))
    out = motion_blend(a, b, 0.5)
    assert out.shape == a.shape


def test_get_unknown_falls_back_to_crossfade() -> None:
    fn = get("nonexistent")
    assert fn is crossfade
