"""Project model + save/load + auto-backup."""
from __future__ import annotations

import json
import shutil
import time
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

from ..utils.paths import projects_dir

PROJECT_EXT = ".vlsproj"
SCHEMA_VERSION = 1


@dataclass
class VideoClip:
    path: str
    in_seconds: float = 0.0
    out_seconds: float | None = None
    loop_mode: str = "seamless"  # seamless | reverse | ping_pong | normal
    crossfade_seconds: float = 0.5
    target_duration: float = 60.0


@dataclass
class AudioTrack:
    path: str
    volume: float = 1.0
    fade_in: float = 0.0
    fade_out: float = 0.0
    crossfade: float = 0.5
    loop: bool = True
    offset: float = 0.0


@dataclass
class VisualizerConfig:
    enabled: bool = False
    style: str = "spectrum"  # spectrum | bar | circle | wave
    accent_color: str = "#6c5ce7"
    sensitivity: float = 1.0
    smoothing: float = 0.7
    bass_react: bool = True


@dataclass
class ExportConfig:
    width: int = 1920
    height: int = 1080
    fps: int = 30
    bitrate: str = "8M"
    container: str = "mp4"  # mp4 | mkv | webm | gif
    video_codec: str = "auto"  # auto | libx264 | libx265 | h264_nvenc | h264_qsv | h264_amf
    audio_codec: str = "aac"
    audio_bitrate: str = "192k"
    preset_name: str = "youtube_1080p"


@dataclass
class Project:
    name: str = "Untitled Project"
    schema_version: int = SCHEMA_VERSION
    created_at: float = field(default_factory=time.time)
    modified_at: float = field(default_factory=time.time)
    clips: list[VideoClip] = field(default_factory=list)
    audio: list[AudioTrack] = field(default_factory=list)
    visualizer: VisualizerConfig = field(default_factory=VisualizerConfig)
    export: ExportConfig = field(default_factory=ExportConfig)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Project:
        clips = [VideoClip(**c) for c in data.get("clips", [])]
        audio = [AudioTrack(**a) for a in data.get("audio", [])]
        viz = VisualizerConfig(**data.get("visualizer", {}))
        exp = ExportConfig(**data.get("export", {}))
        return cls(
            name=data.get("name", "Untitled Project"),
            schema_version=int(data.get("schema_version", SCHEMA_VERSION)),
            created_at=float(data.get("created_at", time.time())),
            modified_at=float(data.get("modified_at", time.time())),
            clips=clips,
            audio=audio,
            visualizer=viz,
            export=exp,
        )


def save_project(project: Project, path: str | Path) -> Path:
    p = Path(path)
    if p.suffix != PROJECT_EXT:
        p = p.with_suffix(PROJECT_EXT)
    p.parent.mkdir(parents=True, exist_ok=True)

    # Backup any existing file before overwriting.
    if p.exists():
        backup = p.with_suffix(p.suffix + ".bak")
        try:
            shutil.copy2(p, backup)
        except OSError:
            pass

    project.modified_at = time.time()
    with p.open("w", encoding="utf-8") as f:
        json.dump(project.to_dict(), f, indent=2)
    return p


def load_project(path: str | Path) -> Project:
    p = Path(path)
    with p.open("r", encoding="utf-8") as f:
        data = json.load(f)
    return Project.from_dict(data)


def new_project(name: str = "Untitled Project") -> Project:
    return Project(name=name)


def autosave(project: Project) -> Path:
    """Write an autosave snapshot under the app data dir."""
    p = projects_dir() / f"autosave-{int(time.time())}{PROJECT_EXT}"
    save_project(project, p)

    # Keep only the 5 most-recent autosaves.
    autos = sorted(projects_dir().glob(f"autosave-*{PROJECT_EXT}"), reverse=True)
    for old in autos[5:]:
        try:
            old.unlink()
        except OSError:
            pass
    return p
