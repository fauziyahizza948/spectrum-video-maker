"""AI module: optional upscale, denoise, interpolation, restoration.

All heavyweight models are loaded lazily. If the required Python / model
files are missing the wrappers raise :class:`AIModelError` so the UI can
guide the user to install them (instead of crashing the app at start-up).
"""

from .registry import MODEL_REGISTRY, ModelEntry, ensure_model

__all__ = ["MODEL_REGISTRY", "ModelEntry", "ensure_model"]
