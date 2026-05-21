"""Disk cache helpers (LRU-style) for intermediate render artefacts."""

from __future__ import annotations

import shutil
import time
from dataclasses import dataclass
from pathlib import Path

from .paths import cache_dir


@dataclass
class CacheStats:
    total_bytes: int
    entries: int

    @property
    def total_mb(self) -> float:
        return self.total_bytes / (1024 * 1024)

    @property
    def total_gb(self) -> float:
        return self.total_bytes / (1024**3)


def _iter_files(base: Path):
    for p in base.rglob("*"):
        if p.is_file():
            yield p


def stats() -> CacheStats:
    base = cache_dir()
    total = 0
    count = 0
    for p in _iter_files(base):
        try:
            total += p.stat().st_size
            count += 1
        except OSError:
            continue
    return CacheStats(total, count)


def clear(max_age_seconds: int | None = None) -> CacheStats:
    """Remove cache files. If ``max_age_seconds`` is given, only purge older files."""

    base = cache_dir()
    now = time.time()
    removed_bytes = 0
    removed_count = 0
    for p in _iter_files(base):
        try:
            st = p.stat()
            if max_age_seconds is None or (now - st.st_mtime) > max_age_seconds:
                removed_bytes += st.st_size
                p.unlink()
                removed_count += 1
        except OSError:
            continue
    return CacheStats(removed_bytes, removed_count)


def reset() -> None:
    """Wipe and recreate the cache directory entirely."""

    base = cache_dir()
    if base.exists():
        shutil.rmtree(base, ignore_errors=True)
    base.mkdir(parents=True, exist_ok=True)


def enforce_quota(max_gb: float) -> CacheStats:
    """Trim oldest files first until the cache fits within ``max_gb``."""

    base = cache_dir()
    files = sorted(_iter_files(base), key=lambda p: p.stat().st_mtime)
    total = sum(p.stat().st_size for p in files if p.exists())
    limit = int(max_gb * (1024**3))
    removed_bytes = 0
    removed_count = 0
    for p in files:
        if total <= limit:
            break
        try:
            size = p.stat().st_size
            p.unlink()
            total -= size
            removed_bytes += size
            removed_count += 1
        except OSError:
            continue
    return CacheStats(removed_bytes, removed_count)
