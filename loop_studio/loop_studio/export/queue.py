"""Background batch export queue."""

from __future__ import annotations

import queue
import threading
import time
import uuid
from collections.abc import Callable
from dataclasses import dataclass, field
from enum import Enum

from ..core.logger import get_logger
from .encoder import ExportJob, ExportResult, export

log = get_logger(__name__)


class JobState(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    DONE = "done"
    FAILED = "failed"
    CANCELLED = "cancelled"


@dataclass
class QueuedJob:
    job: ExportJob
    state: JobState = JobState.PENDING
    progress: float = 0.0
    status: str = ""
    result: ExportResult | None = None
    error: str | None = None
    id: str = field(default_factory=lambda: uuid.uuid4().hex[:10])
    created_at: float = field(default_factory=time.time)


class ExportQueue:
    """Single-worker queue (multi-worker would saturate GPU/disk anyway)."""

    def __init__(self, on_update: Callable[[QueuedJob], None] | None = None) -> None:
        self._jobs: list[QueuedJob] = []
        self._q: queue.Queue[QueuedJob] = queue.Queue()
        self._stop = threading.Event()
        self._on_update = on_update
        self._worker = threading.Thread(target=self._run, name="ExportWorker", daemon=True)
        self._worker.start()

    def submit(self, job: ExportJob) -> QueuedJob:
        q = QueuedJob(job=job)
        self._jobs.append(q)
        self._q.put(q)
        self._emit(q)
        return q

    def cancel(self, job_id: str) -> bool:
        for q in self._jobs:
            if q.id == job_id and q.state == JobState.PENDING:
                q.state = JobState.CANCELLED
                self._emit(q)
                return True
        return False

    def jobs(self) -> list[QueuedJob]:
        return list(self._jobs)

    def stop(self) -> None:
        self._stop.set()
        # Drain the queue so the worker can exit promptly.
        try:
            while True:
                self._q.get_nowait()
        except queue.Empty:
            pass

    def _emit(self, q: QueuedJob) -> None:
        if self._on_update:
            try:
                self._on_update(q)
            except Exception as exc:  # pragma: no cover
                log.exception("on_update raised: %s", exc)

    def _run(self) -> None:
        while not self._stop.is_set():
            try:
                qjob = self._q.get(timeout=0.3)
            except queue.Empty:
                continue
            if qjob.state == JobState.CANCELLED:
                continue
            qjob.state = JobState.RUNNING
            qjob.status = "Starting"
            self._emit(qjob)

            def _prog(f: float, m: str, _qjob=qjob) -> None:
                _qjob.progress = float(f)
                _qjob.status = m
                self._emit(_qjob)

            try:
                qjob.result = export(qjob.job, progress=_prog)
                qjob.state = JobState.DONE
                qjob.progress = 1.0
                qjob.status = "Done"
            except Exception as exc:
                qjob.state = JobState.FAILED
                qjob.error = f"{type(exc).__name__}: {exc}"
                log.exception("Export job failed: %s", exc)
            self._emit(qjob)
