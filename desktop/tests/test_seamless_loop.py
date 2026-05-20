"""Loop planner behaviour."""
from __future__ import annotations

import pytest

np = pytest.importorskip("numpy")
pytest.importorskip("cv2")

from video_loop_studio.engine.loop import LoopMode  # noqa: E402
from video_loop_studio.engine.loop.frame_matching import (  # noqa: E402
    best_loop_pair,
    downsample,
    pixel_similarity,
)
from video_loop_studio.engine.loop.motion_blend import (  # noqa: E402
    build_transition,
    crossfade,
)
from video_loop_studio.engine.loop.seamless_loop import (  # noqa: E402
    LoopOptions,
    SeamlessLoopEngine,
)


def _gradient_frame(h: int = 32, w: int = 32, shift: int = 0):
    """Generate a tiny BGR test frame."""
    x = (np.arange(w, dtype=np.float32) + shift) % 255
    y = np.arange(h, dtype=np.float32) % 255
    canvas = np.zeros((h, w, 3), dtype=np.uint8)
    canvas[..., 0] = np.tile(x, (h, 1)).astype(np.uint8)
    canvas[..., 1] = np.tile(y[:, None], (1, w)).astype(np.uint8)
    canvas[..., 2] = ((x + y[:, None]) / 2).astype(np.uint8)
    return canvas


def test_pixel_similarity_identity():
    a = downsample(_gradient_frame())
    assert pixel_similarity(a, a) == pytest.approx(1.0, abs=1e-6)


def test_pixel_similarity_different():
    a = downsample(_gradient_frame(shift=0))
    b = downsample(_gradient_frame(shift=120))
    assert pixel_similarity(a, b) < 0.95


def test_crossfade_endpoints():
    a = _gradient_frame()
    b = _gradient_frame(shift=64)
    assert np.array_equal(crossfade(a, b, 0.0), a)
    assert np.array_equal(crossfade(a, b, 1.0), b)


def test_build_transition_length():
    tail = [_gradient_frame() for _ in range(4)]
    head = [_gradient_frame(shift=128) for _ in range(4)]
    out = build_transition(tail, head, style="crossfade")
    assert len(out) == 4
    assert out[0].shape == tail[0].shape


def test_best_loop_pair_top_k():
    thumbs = [downsample(_gradient_frame(shift=s)) for s in (0, 20, 40, 80, 5)]
    pairs = best_loop_pair(thumbs, min_gap_frames=1, top_k=3)
    assert len(pairs) <= 3
    assert all(p.start_index < p.end_index for p in pairs)
    # Sorted descending by combined_score.
    assert pairs == sorted(pairs, key=lambda p: p.combined_score, reverse=True)


def test_engine_plan_normal_mode_repeats_clip():
    engine = SeamlessLoopEngine()
    thumbs = [_gradient_frame(shift=s) for s in range(0, 200, 20)]
    plan = engine.plan(
        source_fps=30.0,
        source_frame_count=100,
        thumbnails=thumbs,
        options=LoopOptions(target_duration=2.0, mode=LoopMode.NORMAL, crossfade_seconds=0.0),
    )
    assert plan.output_frames == 60  # 2s @ 30fps
    assert plan.mode == LoopMode.NORMAL


def test_engine_plan_seamless_picks_loop_region():
    engine = SeamlessLoopEngine()
    # Make a sequence where the first and last frames are highly similar.
    thumbs = [_gradient_frame(shift=s) for s in (0, 40, 80, 120, 80, 40, 0)]
    plan = engine.plan(
        source_fps=30.0,
        source_frame_count=70,
        thumbnails=thumbs,
        options=LoopOptions(target_duration=1.0, mode=LoopMode.SEAMLESS),
    )
    # We don't assert exact indices because of small-sample noise, but the loop must be valid.
    assert plan.loop_out > plan.loop_in
    assert plan.output_frames == 30


def test_ping_pong_mode():
    engine = SeamlessLoopEngine()
    thumbs = [_gradient_frame(shift=s) for s in range(0, 80, 10)]
    plan = engine.plan(
        source_fps=30.0,
        source_frame_count=30,
        thumbnails=thumbs,
        options=LoopOptions(target_duration=2.0, mode=LoopMode.PING_PONG, crossfade_seconds=0.0),
    )
    assert plan.mode == LoopMode.PING_PONG
    assert plan.output_frames == 60
    # Ensure reverse markers appear at some point.
    assert any(op.reverse for op in plan.operations)
