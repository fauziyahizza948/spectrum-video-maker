"""AI enhancement plug-in points.

The heavy AI models (Real-ESRGAN, GFPGAN, RIFE, DAIN, Anime4K, Waifu2x) are not
shipped in this repository because their weights are large and licensed
separately. This module exposes a small **registry** so future PRs can drop in
ONNX or PyTorch backends without touching the rest of the codebase.
"""
from .registry import AIBackend, available_backends, get_backend, register_backend  # noqa: F401
