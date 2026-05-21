"""Domain-specific exceptions used across the engines and UI."""

from __future__ import annotations


class LoopStudioError(Exception):
    """Base class for all application errors."""


class DependencyError(LoopStudioError):
    """A required runtime dependency (FFmpeg, codec, model) is missing."""


class MediaError(LoopStudioError):
    """A media file could not be decoded or is corrupted."""


class LoopEngineError(LoopStudioError):
    """The seamless loop engine could not produce a valid loop."""


class ExportError(LoopStudioError):
    """Encoder/export pipeline failed."""


class StreamError(LoopStudioError):
    """Live stream connection error."""


class AIModelError(LoopStudioError):
    """An AI model failed to load or run."""
