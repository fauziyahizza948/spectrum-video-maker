"""Smoke test: every public module imports cleanly without GUI/heavy deps."""
from __future__ import annotations


def test_package_root_imports() -> None:
    import video_loop_studio

    assert video_loop_studio.__version__


def test_engine_modules_importable() -> None:
    from video_loop_studio.engine import ai  # noqa: F401
    from video_loop_studio.engine.audio import crossfade  # noqa: F401
    from video_loop_studio.engine.export import encoder_detect, presets  # noqa: F401
    from video_loop_studio.engine.loop import (  # noqa: F401
        LoopMode,
        frame_matching,
        motion_blend,
        seamless_loop,
    )
    from video_loop_studio.engine.video import metadata  # noqa: F401


def test_core_modules_importable() -> None:
    from video_loop_studio.core import config, dependencies, hardware, logger, project, queue  # noqa: F401


def test_utils_importable() -> None:
    from video_loop_studio.utils import cache, paths  # noqa: F401
