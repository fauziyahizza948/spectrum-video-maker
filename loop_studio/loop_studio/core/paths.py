"""Resolve cross-platform user data / cache / log directories.

Using :mod:`platformdirs` to be friendly on Linux (XDG), Windows (AppData),
and macOS (Application Support).
"""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

try:
    from platformdirs import PlatformDirs
except Exception:  # pragma: no cover - fallback when platformdirs missing
    PlatformDirs = None  # type: ignore[assignment]


APP_NAME = "AILoopStudio"
APP_AUTHOR = "AILoopStudio"


@lru_cache(maxsize=1)
def _dirs():
    if PlatformDirs is None:
        return None
    return PlatformDirs(APP_NAME, APP_AUTHOR, roaming=True)


def _fallback(sub: str) -> Path:
    base = Path.home() / f".{APP_NAME.lower()}"
    return base / sub


def data_dir() -> Path:
    d = _dirs()
    p = Path(d.user_data_dir) if d else _fallback("data")
    p.mkdir(parents=True, exist_ok=True)
    return p


def cache_dir() -> Path:
    d = _dirs()
    p = Path(d.user_cache_dir) if d else _fallback("cache")
    p.mkdir(parents=True, exist_ok=True)
    return p


def logs_dir() -> Path:
    d = _dirs()
    p = Path(d.user_log_dir) if d else _fallback("logs")
    p.mkdir(parents=True, exist_ok=True)
    return p


def config_dir() -> Path:
    d = _dirs()
    p = Path(d.user_config_dir) if d else _fallback("config")
    p.mkdir(parents=True, exist_ok=True)
    return p


def projects_dir() -> Path:
    p = data_dir() / "projects"
    p.mkdir(parents=True, exist_ok=True)
    return p


def models_dir() -> Path:
    p = data_dir() / "models"
    p.mkdir(parents=True, exist_ok=True)
    return p


def temp_render_dir() -> Path:
    p = cache_dir() / "render"
    p.mkdir(parents=True, exist_ok=True)
    return p
