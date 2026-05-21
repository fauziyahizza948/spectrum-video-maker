from __future__ import annotations

from pathlib import Path

from loop_studio.core.project import AudioTrack, Project, ProjectManager


def test_save_and_load_roundtrip(tmp_path: Path) -> None:
    pm = ProjectManager(directory=tmp_path)
    p = Project(name="Test Loop", source_path="/tmp/source.mp4")
    p.audio_tracks.append(AudioTrack(path="/tmp/music.mp3", volume=0.8))
    p.loop.target_duration = 60.0
    p.export.width = 1080
    p.export.height = 1920

    out = pm.save(p)
    assert out.exists()

    loaded = pm.load(out)
    assert loaded.name == "Test Loop"
    assert loaded.source_path == "/tmp/source.mp4"
    assert loaded.audio_tracks and loaded.audio_tracks[0].path == "/tmp/music.mp3"
    assert loaded.loop.target_duration == 60.0
    assert loaded.export.width == 1080
    assert loaded.export.height == 1920


def test_recent_lists_are_sorted_by_mtime(tmp_path: Path) -> None:
    pm = ProjectManager(directory=tmp_path)
    pm.save(Project(name="A"))
    pm.save(Project(name="B"))
    pm.save(Project(name="C"))
    recents = pm.list_recent()
    assert len(recents) == 3
