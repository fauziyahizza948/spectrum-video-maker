"""Smoke test: every public module imports without side-effects."""

from __future__ import annotations

import importlib

import pytest

MODULES = [
    "loop_studio",
    "loop_studio.core.errors",
    "loop_studio.core.logger",
    "loop_studio.core.paths",
    "loop_studio.core.settings",
    "loop_studio.core.cache",
    "loop_studio.core.hardware",
    "loop_studio.core.dependency",
    "loop_studio.core.project",
    "loop_studio.utils.format",
    "loop_studio.utils.async_run",
    "loop_studio.video.ffmpeg_wrapper",
    "loop_studio.video.metadata",
    "loop_studio.video.reader",
    "loop_studio.video.frame_matcher",
    "loop_studio.video.transitions",
    "loop_studio.video.loop_engine",
    "loop_studio.audio.io",
    "loop_studio.audio.crossfade",
    "loop_studio.audio.bpm",
    "loop_studio.audio.normalize",
    "loop_studio.audio.effects",
    "loop_studio.audio.mixer",
    "loop_studio.visualizer",
    "loop_studio.ai.registry",
    "loop_studio.ai.upscale",
    "loop_studio.ai.denoise",
    "loop_studio.ai.interp",
    "loop_studio.export.presets",
    "loop_studio.export.encoder",
    "loop_studio.export.queue",
    "loop_studio.stream.rtmp",
]


@pytest.mark.parametrize("module", MODULES)
def test_import(module: str) -> None:
    importlib.import_module(module)
