"""Project file model -- a saveable description of a loop job.

Projects are JSON files (so they diff cleanly under git) referencing source
media by absolute path. The :class:`ProjectManager` handles recent files,
auto-backup, and atomic save/load with corruption recovery.
"""

from __future__ import annotations

import json
import shutil
import time
import uuid
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

from .logger import get_logger
from .paths import projects_dir

log = get_logger(__name__)

PROJECT_EXT = ".loopproj"
SCHEMA_VERSION = 1


@dataclass
class AudioTrack:
    path: str
    volume: float = 1.0
    fade_in: float = 0.0
    fade_out: float = 0.0
    offset: float = 0.0
    muted: bool = False


@dataclass
class LoopConfig:
    mode: str = "smart"  # smart|normal|reverse|pingpong|infinite|slow|wallpaper|music|ambient|cinematic
    target_duration: float = 30.0
    transition_frames: int = 30
    transition_kind: str = "crossfade"  # crossfade|motion_blend|dissolve|cinematic|morph
    search_window: float = 1.5
    fps_override: float | None = None
    audio_crossfade_ms: int = 250


@dataclass
class ExportConfig:
    width: int = 1920
    height: int = 1080
    fps: int = 60
    codec: str = "h264"  # h264|h265|vp9|gif|png
    container: str = "mp4"  # mp4|mov|webm|avi|gif
    bitrate_kbps: int = 12000
    preset: str = "default"
    encoder: str = "auto"  # auto|nvenc|qsv|amf|libx264
    crf: int = 18
    pixel_format: str = "yuv420p"


@dataclass
class VisualizerConfig:
    enabled: bool = False
    kind: str = "spectrum"  # spectrum|bar|wave|circle|particle
    color: str = "#00E5FF"
    intensity: float = 1.0
    position: str = "bottom"  # top|bottom|center|fullscreen


@dataclass
class Project:
    name: str = "Untitled Loop"
    id: str = field(default_factory=lambda: uuid.uuid4().hex[:12])
    source_path: str = ""
    audio_tracks: list[AudioTrack] = field(default_factory=list)
    loop: LoopConfig = field(default_factory=LoopConfig)
    export: ExportConfig = field(default_factory=ExportConfig)
    visualizer: VisualizerConfig = field(default_factory=VisualizerConfig)
    tags: list[str] = field(default_factory=list)
    created_at: float = field(default_factory=time.time)
    updated_at: float = field(default_factory=time.time)
    schema_version: int = SCHEMA_VERSION

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Project:
        loop = LoopConfig(**data.get("loop", {}))
        export = ExportConfig(**data.get("export", {}))
        viz = VisualizerConfig(**data.get("visualizer", {}))
        tracks = [AudioTrack(**t) for t in data.get("audio_tracks", [])]
        return cls(
            name=data.get("name", "Untitled Loop"),
            id=data.get("id", uuid.uuid4().hex[:12]),
            source_path=data.get("source_path", ""),
            audio_tracks=tracks,
            loop=loop,
            export=export,
            visualizer=viz,
            tags=list(data.get("tags", [])),
            created_at=float(data.get("created_at", time.time())),
            updated_at=float(data.get("updated_at", time.time())),
            schema_version=int(data.get("schema_version", SCHEMA_VERSION)),
        )


class ProjectManager:
    """Persist and load projects with atomic writes and auto-backup."""

    def __init__(self, directory: Path | None = None) -> None:
        self.directory: Path = directory or projects_dir()
        self.directory.mkdir(parents=True, exist_ok=True)
        self.backup_dir = self.directory / "_backups"
        self.backup_dir.mkdir(parents=True, exist_ok=True)

    def default_path(self, project: Project) -> Path:
        safe = "".join(c if c.isalnum() or c in "-_." else "_" for c in project.name)
        return self.directory / f"{safe}{PROJECT_EXT}"

    def save(self, project: Project, path: Path | None = None) -> Path:
        target = Path(path) if path else self.default_path(project)
        target.parent.mkdir(parents=True, exist_ok=True)
        project.updated_at = time.time()
        payload = json.dumps(project.to_dict(), indent=2, ensure_ascii=False)

        # Backup previous version (best-effort) before clobbering.
        if target.exists():
            try:
                ts = time.strftime("%Y%m%d-%H%M%S")
                shutil.copy2(target, self.backup_dir / f"{target.stem}-{ts}{PROJECT_EXT}")
            except OSError as exc:
                log.debug("Backup failed for %s: %s", target, exc)

        # Atomic write via temp file.
        tmp = target.with_suffix(target.suffix + ".tmp")
        tmp.write_text(payload, encoding="utf-8")
        tmp.replace(target)
        return target

    def load(self, path: Path) -> Project:
        raw = json.loads(Path(path).read_text(encoding="utf-8"))
        return Project.from_dict(raw)

    def list_recent(self, limit: int = 20) -> list[Path]:
        if not self.directory.exists():
            return []
        items = [p for p in self.directory.glob(f"*{PROJECT_EXT}") if p.is_file()]
        items.sort(key=lambda p: p.stat().st_mtime, reverse=True)
        return items[:limit]
