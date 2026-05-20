"""Pluggable AI backend registry."""
from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any


@dataclass
class AIBackend:
    name: str
    purpose: str  # upscale | denoise | sharpen | interpolate | colorize
    available: bool
    description: str
    runner: Callable[[Any], Any] | None = None  # backend-specific


_REGISTRY: dict[str, AIBackend] = {}


def register_backend(backend: AIBackend) -> None:
    _REGISTRY[backend.name] = backend


def get_backend(name: str) -> AIBackend | None:
    return _REGISTRY.get(name)


def available_backends(purpose: str | None = None) -> list[AIBackend]:
    items = list(_REGISTRY.values())
    if purpose:
        items = [b for b in items if b.purpose == purpose]
    return items


# ---------------------------------------------------------------------------
# Default placeholder backends so the UI can still surface the feature list.
# Replace these with real implementations in follow-up PRs.
# ---------------------------------------------------------------------------
register_backend(
    AIBackend(
        name="real_esrgan",
        purpose="upscale",
        available=False,
        description="Real-ESRGAN 2x/4x super resolution. Requires ONNX model + GPU.",
    )
)
register_backend(
    AIBackend(
        name="waifu2x",
        purpose="upscale",
        available=False,
        description="Waifu2x anime upscaler.",
    )
)
register_backend(
    AIBackend(
        name="anime4k",
        purpose="upscale",
        available=False,
        description="Anime4K shader upscaler.",
    )
)
register_backend(
    AIBackend(
        name="gfpgan",
        purpose="upscale",
        available=False,
        description="GFPGAN face restoration.",
    )
)
register_backend(
    AIBackend(
        name="rife",
        purpose="interpolate",
        available=False,
        description="RIFE frame interpolation for smooth motion / FPS up-conversion.",
    )
)
register_backend(
    AIBackend(
        name="dain",
        purpose="interpolate",
        available=False,
        description="DAIN depth-aware frame interpolation.",
    )
)
