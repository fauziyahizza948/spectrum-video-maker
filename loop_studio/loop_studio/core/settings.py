"""Persisted user settings (JSON-backed).

A tiny, dependency-free settings store. Lives in ``config_dir() / settings.json``.
The UI binds against the singleton via :func:`load`/:func:`save`.
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

from .paths import config_dir

SETTINGS_PATH: Path = config_dir() / "settings.json"


@dataclass
class Settings:
    # General
    theme: str = "dark"
    accent_color: str = "#00E5FF"
    language: str = "en"

    # Performance
    gpu_acceleration: bool = True
    preferred_encoder: str = "auto"  # "auto" | "nvenc_h264" | "qsv_h264" | "amf_h264" | "libx264"
    low_ram_mode: bool = False
    threads: int = 0  # 0 means auto

    # Loop engine
    default_loop_seconds: float = 30.0
    default_transition_frames: int = 30
    default_loop_mode: str = "smart"  # smart|normal|reverse|pingpong|infinite

    # Cache
    cache_max_gb: float = 8.0

    # Live stream
    stream_reconnect: bool = True
    stream_max_retries: int = 8

    # Telemetry / safety
    enable_crash_reports: bool = False

    # Recent projects
    recent_projects: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def load() -> Settings:
    """Load settings from disk, returning defaults if the file is missing/corrupt."""

    if not SETTINGS_PATH.exists():
        return Settings()
    try:
        raw = json.loads(SETTINGS_PATH.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return Settings()
    defaults = Settings()
    for key in defaults.to_dict():
        if key in raw:
            setattr(defaults, key, raw[key])
    return defaults


def save(settings: Settings) -> None:
    SETTINGS_PATH.parent.mkdir(parents=True, exist_ok=True)
    SETTINGS_PATH.write_text(
        json.dumps(settings.to_dict(), indent=2, ensure_ascii=False), encoding="utf-8"
    )
