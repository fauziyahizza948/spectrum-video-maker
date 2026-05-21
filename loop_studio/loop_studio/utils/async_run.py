"""Lightweight QThread-based background worker.

The UI layer dispatches long-running engine calls via :class:`Worker` so the
event loop stays responsive. Engine modules themselves stay UI-free and emit
plain Python callbacks/progress.
"""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

try:
    from PyQt6.QtCore import QObject, QThread, pyqtSignal
except Exception:  # pragma: no cover - allows non-GUI test import
    QObject = object  # type: ignore[misc,assignment]
    QThread = object  # type: ignore[misc,assignment]

    def pyqtSignal(*_a, **_k):  # type: ignore[no-redef]
        return None


class Worker(QObject):  # type: ignore[misc]
    """Run ``fn(*args, **kwargs)`` in a background thread.

    Signals:
        progress(float, str): 0..1 progress + status text.
        finished(object): on success, emits the function's return value.
        failed(str): on exception, emits the str(exception).
    """

    progress = pyqtSignal(float, str)
    finished = pyqtSignal(object)
    failed = pyqtSignal(str)

    def __init__(self, fn: Callable[..., Any], *args: Any, **kwargs: Any) -> None:
        super().__init__()
        self._fn = fn
        self._args = args
        self._kwargs = kwargs

    def run(self) -> None:  # pragma: no cover - exercised at runtime via QThread
        try:
            result = self._fn(*self._args, **self._kwargs)
        except Exception as exc:
            self.failed.emit(f"{type(exc).__name__}: {exc}")
            return
        self.finished.emit(result)
