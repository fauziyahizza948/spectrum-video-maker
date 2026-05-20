"""Batch render queue manager.

The render queue is intentionally engine-agnostic: callers push :class:`QueueJob`
items, the manager runs them on a small worker pool and emits status updates via
a callback. UI code can subscribe without coupling to Qt threads here.
"""
from __future__ import annotations

import enum
import threading
import time
import uuid
from collections.abc import Callable
from concurrent.futures import Future, ThreadPoolExecutor
from dataclasses import dataclass, field
from typing import Any

JobRunner = Callable[["QueueJob", "ProgressReporter"], None]


class JobStatus(str, enum.Enum):
    PENDING = "pending"
    RUNNING = "running"
    DONE = "done"
    FAILED = "failed"
    CANCELLED = "cancelled"


@dataclass
class QueueJob:
    name: str
    runner: JobRunner
    payload: dict[str, Any] = field(default_factory=dict)
    job_id: str = field(default_factory=lambda: uuid.uuid4().hex[:12])
    status: JobStatus = JobStatus.PENDING
    progress: float = 0.0
    message: str = ""
    error: str | None = None
    started_at: float | None = None
    finished_at: float | None = None


class ProgressReporter:
    """Passed to runners; thread-safe."""

    def __init__(self, job: QueueJob, on_update: Callable[[QueueJob], None]) -> None:
        self._job = job
        self._on_update = on_update
        self._cancel = threading.Event()

    def update(self, progress: float, message: str = "") -> None:
        self._job.progress = max(0.0, min(1.0, float(progress)))
        if message:
            self._job.message = message
        self._on_update(self._job)

    def request_cancel(self) -> None:
        self._cancel.set()

    @property
    def cancelled(self) -> bool:
        return self._cancel.is_set()


class QueueManager:
    """Manages a pool of background render jobs."""

    def __init__(self, max_workers: int = 1) -> None:
        self._pool = ThreadPoolExecutor(max_workers=max_workers, thread_name_prefix="vls-queue")
        self._jobs: dict[str, QueueJob] = {}
        self._futures: dict[str, Future] = {}
        self._reporters: dict[str, ProgressReporter] = {}
        self._listeners: list[Callable[[QueueJob], None]] = []
        self._lock = threading.Lock()

    # ----- listeners -------------------------------------------------------
    def add_listener(self, fn: Callable[[QueueJob], None]) -> None:
        self._listeners.append(fn)

    def _emit(self, job: QueueJob) -> None:
        for fn in list(self._listeners):
            try:
                fn(job)
            except Exception:  # pragma: no cover - listener defensive
                pass

    # ----- queue ops -------------------------------------------------------
    def enqueue(self, job: QueueJob) -> str:
        with self._lock:
            self._jobs[job.job_id] = job
            reporter = ProgressReporter(job, self._emit)
            self._reporters[job.job_id] = reporter
            self._futures[job.job_id] = self._pool.submit(self._run, job, reporter)
        self._emit(job)
        return job.job_id

    def _run(self, job: QueueJob, reporter: ProgressReporter) -> None:
        job.status = JobStatus.RUNNING
        job.started_at = time.time()
        self._emit(job)
        try:
            job.runner(job, reporter)
            if reporter.cancelled:
                job.status = JobStatus.CANCELLED
            else:
                job.status = JobStatus.DONE
                job.progress = 1.0
        except Exception as exc:
            job.status = JobStatus.FAILED
            job.error = str(exc)
        finally:
            job.finished_at = time.time()
            self._emit(job)

    def cancel(self, job_id: str) -> bool:
        with self._lock:
            reporter = self._reporters.get(job_id)
        if reporter is None:
            return False
        reporter.request_cancel()
        return True

    def jobs(self) -> list[QueueJob]:
        with self._lock:
            return list(self._jobs.values())

    def shutdown(self, wait: bool = True) -> None:
        self._pool.shutdown(wait=wait)
