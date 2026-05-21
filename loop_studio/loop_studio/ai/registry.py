"""Catalogue of supported AI models with on-demand download metadata."""

from __future__ import annotations

import hashlib
from dataclasses import dataclass
from pathlib import Path

import requests

from ..core.errors import AIModelError
from ..core.logger import get_logger
from ..core.paths import models_dir

log = get_logger(__name__)


@dataclass
class ModelEntry:
    name: str
    family: str  # upscale|interp|restore|denoise
    filename: str
    download_url: str
    sha256: str | None = None
    description: str = ""

    @property
    def local_path(self) -> Path:
        return models_dir() / self.filename


MODEL_REGISTRY: dict[str, ModelEntry] = {
    "real_esrgan_x4": ModelEntry(
        name="real_esrgan_x4",
        family="upscale",
        filename="RealESRGAN_x4plus.pth",
        download_url="https://github.com/xinntao/Real-ESRGAN/releases/download/v0.1.0/RealESRGAN_x4plus.pth",
        description="Real-ESRGAN x4 general upscaler (~64MB)",
    ),
    "anime4k": ModelEntry(
        name="anime4k",
        family="upscale",
        filename="Anime4K_v4_1.onnx",
        download_url="",  # user-provided model
        description="Anime4K real-time anime upscaler (provide ONNX file)",
    ),
    "rife_v4": ModelEntry(
        name="rife_v4",
        family="interp",
        filename="rife_v4.pkl",
        download_url="",
        description="RIFE v4 frame interpolation",
    ),
    "gfpgan_v1.4": ModelEntry(
        name="gfpgan_v1.4",
        family="restore",
        filename="GFPGANv1.4.pth",
        download_url="https://github.com/TencentARC/GFPGAN/releases/download/v1.3.0/GFPGANv1.4.pth",
        description="GFPGAN face restoration v1.4 (~333MB)",
    ),
}


def ensure_model(name: str, progress=None) -> Path:
    """Return the local path for ``name``, downloading if needed.

    The downloader streams to a ``.part`` file and renames atomically on
    success so an interrupted download is never mistaken for a complete one.
    """

    entry = MODEL_REGISTRY.get(name)
    if not entry:
        raise AIModelError(f"Unknown model: {name}")

    target = entry.local_path
    if target.exists():
        return target

    if not entry.download_url:
        raise AIModelError(
            f"Model '{name}' has no public download URL. Place the file manually at {target}."
        )

    target.parent.mkdir(parents=True, exist_ok=True)
    part = target.with_suffix(target.suffix + ".part")

    log.info("Downloading %s to %s", entry.download_url, target)
    try:
        with requests.get(entry.download_url, stream=True, timeout=60) as resp:
            resp.raise_for_status()
            total = int(resp.headers.get("Content-Length") or 0)
            downloaded = 0
            with part.open("wb") as f:
                for chunk in resp.iter_content(chunk_size=1024 * 256):
                    if not chunk:
                        continue
                    f.write(chunk)
                    downloaded += len(chunk)
                    if progress and total:
                        progress(downloaded / total, f"Downloading {entry.name}")
    except requests.RequestException as exc:
        if part.exists():
            part.unlink(missing_ok=True)
        raise AIModelError(f"Failed to download {entry.name}: {exc}") from exc

    if entry.sha256:
        h = hashlib.sha256()
        with part.open("rb") as f:
            for blk in iter(lambda: f.read(1024 * 1024), b""):
                h.update(blk)
        if h.hexdigest() != entry.sha256:
            part.unlink(missing_ok=True)
            raise AIModelError(f"SHA256 mismatch for {entry.name}")
    part.replace(target)
    return target
