"""Queue manager behaviour."""
from __future__ import annotations

import threading
import time

from video_loop_studio.core.queue import JobStatus, QueueJob, QueueManager


def test_runs_jobs_to_completion() -> None:
    mgr = QueueManager(max_workers=2)
    done = threading.Event()

    def runner(job: QueueJob, reporter) -> None:
        for i in range(5):
            reporter.update((i + 1) / 5, f"step {i + 1}")
        done.set()

    mgr.enqueue(QueueJob(name="t1", runner=runner))
    assert done.wait(timeout=5)
    # Allow the worker thread to flip status.
    for _ in range(20):
        jobs = mgr.jobs()
        if jobs and jobs[0].status == JobStatus.DONE:
            break
        time.sleep(0.05)
    mgr.shutdown(wait=True)
    assert jobs[0].status == JobStatus.DONE
    assert jobs[0].progress == 1.0


def test_failure_is_captured() -> None:
    mgr = QueueManager(max_workers=1)

    def boom(job: QueueJob, reporter) -> None:
        raise RuntimeError("kaboom")

    mgr.enqueue(QueueJob(name="boom", runner=boom))
    for _ in range(40):
        jobs = mgr.jobs()
        if jobs and jobs[0].status == JobStatus.FAILED:
            break
        time.sleep(0.05)
    mgr.shutdown(wait=True)
    assert jobs[0].status == JobStatus.FAILED
    assert "kaboom" in (jobs[0].error or "")
