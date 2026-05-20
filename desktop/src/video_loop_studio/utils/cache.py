"""Smart cache helpers (frame cache, thumbnail cache, etc)."""
from __future__ import annotations

import hashlib
import shutil
import time
from pathlib import Path

from .paths import cache_dir


def cache_key(*parts: object) -> str:
    h = hashlib.sha256()
    for p in parts:
        h.update(repr(p).encode("utf-8"))
    return h.hexdigest()[:24]


def thumb_path(key: str) -> Path:
    p = cache_dir() / "thumbs"
    p.mkdir(parents=True, exist_ok=True)
    return p / f"{key}.jpg"


def frame_path(key: str, index: int) -> Path:
    p = cache_dir() / "frames" / key
    p.mkdir(parents=True, exist_ok=True)
    return p / f"{index:08d}.png"


def clean_old(days: int = 7) -> int:
    """Remove cache entries older than ``days`` days. Returns bytes freed."""
    cutoff = time.time() - days * 86400
    freed = 0
    for f in cache_dir().rglob("*"):
        if not f.is_file():
            continue
        try:
            if f.stat().st_mtime < cutoff:
                freed += f.stat().st_size
                f.unlink(missing_ok=True)
        except OSError:
            continue
    return freed


def purge_all() -> None:
    """Delete everything in the cache directory."""
    root = cache_dir()
    for child in root.iterdir():
        if child.is_dir():
            shutil.rmtree(child, ignore_errors=True)
        else:
            child.unlink(missing_ok=True)
