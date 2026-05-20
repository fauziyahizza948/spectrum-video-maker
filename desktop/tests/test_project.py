"""Project save/load round-trip."""
from __future__ import annotations

from pathlib import Path

from video_loop_studio.core.project import (
    ExportConfig,
    Project,
    VideoClip,
    load_project,
    save_project,
)


def test_round_trip(tmp_path: Path) -> None:
    project = Project(
        name="Test",
        clips=[VideoClip(path="/tmp/example.mp4", target_duration=42.0, loop_mode="seamless")],
        export=ExportConfig(width=1280, height=720, fps=24),
    )
    out = save_project(project, tmp_path / "project.vlsproj")
    loaded = load_project(out)
    assert loaded.name == "Test"
    assert loaded.clips[0].path == "/tmp/example.mp4"
    assert loaded.clips[0].target_duration == 42.0
    assert loaded.export.width == 1280
    assert loaded.export.fps == 24
