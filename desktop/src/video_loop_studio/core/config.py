"""Persisted application settings."""
from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from typing import Any

from ..utils.paths import config_file


@dataclass
class AppConfig:
    theme: str = "dark"
    accent_color: str = "#6c5ce7"
    last_export_dir: str = ""
    last_import_dir: str = ""
    preferred_encoder: str = "auto"  # auto | libx264 | h264_nvenc | h264_qsv | h264_amf
    gpu_acceleration: bool = True
    enable_telemetry: bool = False
    enable_auto_backup: bool = True
    cache_size_mb: int = 4096
    recent_projects: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> AppConfig:
        valid = {k: v for k, v in data.items() if k in cls.__dataclass_fields__}
        return cls(**valid)


def load_config() -> AppConfig:
    path = config_file()
    if not path.exists():
        return AppConfig()
    try:
        with path.open("r", encoding="utf-8") as f:
            return AppConfig.from_dict(json.load(f))
    except (OSError, ValueError, json.JSONDecodeError):
        return AppConfig()


def save_config(cfg: AppConfig) -> None:
    path = config_file()
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        json.dump(cfg.to_dict(), f, indent=2)


def add_recent_project(cfg: AppConfig, path: str, limit: int = 12) -> None:
    if path in cfg.recent_projects:
        cfg.recent_projects.remove(path)
    cfg.recent_projects.insert(0, path)
    del cfg.recent_projects[limit:]
