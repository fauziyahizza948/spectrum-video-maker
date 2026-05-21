"""Seamless looping engine -- the heart of the application.

Workflow:

1. Probe the source clip's metadata (fps, frame count, audio).
2. Sample a coarse grid of frames and locate the best loop boundary using
   :mod:`frame_matcher`.
3. Emit the looped video to a temporary file via FFmpeg by:
      * Concatenating ``[start, end]`` of the source.
      * Cross-fading the last N frames of that segment with the first N
        frames using the chosen transition kernel.
      * Repeating the segment to reach the target duration.
4. Optionally extend audio with a matching crossfade (handled by
   :mod:`loop_studio.audio.crossfade`).

The engine is intentionally CPU-side -- we hand the finished frame stream
to FFmpeg via stdin pipe so GPU encoders (NVENC/QSV/AMF) can take over for
the heavy encoding work.
"""

from __future__ import annotations

import contextlib
import math
import subprocess
import time
from collections.abc import Callable, Iterator
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from ..core.errors import LoopEngineError
from ..core.logger import get_logger
from . import transitions
from .ffmpeg_wrapper import encoders, require_ffmpeg
from .frame_matcher import MatchResult, _to_gray_small, find_best_loop
from .metadata import VideoMetadata, probe
from .reader import iter_frames, sample_indices

log = get_logger(__name__)


ProgressFn = Callable[[float, str], None]


@dataclass
class LoopPlan:
    source: str
    metadata: VideoMetadata
    match: MatchResult
    transition_frames: int
    transition_kind: str
    target_duration: float
    loop_mode: str  # smart|normal|reverse|pingpong|infinite

    @property
    def segment_frames(self) -> int:
        return max(1, self.match.end_index - self.match.start_index)

    @property
    def segment_duration(self) -> float:
        fps = self.metadata.fps or 30.0
        return self.segment_frames / fps

    @property
    def repeats(self) -> int:
        if self.loop_mode == "infinite":
            return 1
        seg = self.segment_duration
        if seg <= 0:
            return 1
        return max(1, math.ceil(self.target_duration / seg))


@dataclass
class LoopEngineConfig:
    transition_frames: int = 30
    transition_kind: str = "crossfade"
    target_duration: float = 30.0
    loop_mode: str = "smart"
    min_loop_length_frames: int = 30
    coarse_samples: int = 96
    output_fps: float | None = None
    video_codec: str = "h264"
    video_bitrate_kbps: int = 12000
    crf: int = 18
    preferred_encoder: str = "auto"
    pixel_format: str = "yuv420p"
    keep_audio: bool = True


def analyse(source: str | Path, config: LoopEngineConfig, progress: ProgressFn | None = None) -> LoopPlan:
    """Probe the clip and locate the best loop boundary.

    No output is written -- the caller can preview the chosen frames before
    committing to a render.
    """

    md = probe(source)
    if md.frame_count <= 1 or md.fps <= 0:
        raise LoopEngineError(
            f"Source has invalid frame count/fps ({md.frame_count} frames @ {md.fps} fps)"
        )

    if progress:
        progress(0.0, "Sampling frames")

    samples = sample_indices(md.frame_count, max(8, config.coarse_samples))
    if not samples:
        raise LoopEngineError("Could not sample any frames from source video")

    frames_gray: list[np.ndarray] = []
    # Reuse the iter_frames helper -- one pass with seeking is faster than
    # opening per-frame because OpenCV keeps the keyframe cache warm.
    target_set = set(samples)
    captured = 0
    total = len(samples)
    for idx, frame in iter_frames(str(source)):
        if idx in target_set:
            frames_gray.append(_to_gray_small(frame))
            captured += 1
            if progress and total:
                progress(0.10 + 0.30 * (captured / total), f"Sampling ({captured}/{total})")
            if captured >= total:
                break
    if len(frames_gray) < 4:
        raise LoopEngineError("Not enough sampled frames to compute a loop")

    use_motion = len(frames_gray) <= 128  # too slow for very long videos
    if progress:
        progress(0.40, "Searching seamless boundaries")
    match = find_best_loop(
        frames_gray,
        min_length=max(8, int(min(len(frames_gray) - 2, config.min_loop_length_frames // max(1, md.frame_count // len(frames_gray))))),
        use_motion=use_motion,
        progress=lambda f, m: progress and progress(0.40 + 0.55 * f, m),
    )

    # Map sample-index match back to original frame indices.
    start_frame = samples[match.start_index]
    end_frame = samples[match.end_index]
    real_match = MatchResult(
        start_index=start_frame,
        end_index=end_frame,
        score=match.score,
        pixel_score=match.pixel_score,
        motion_score=match.motion_score,
        edge_score=match.edge_score,
    )
    log.info(
        "Loop chosen: frames [%d..%d] of %d (score=%.3f)",
        real_match.start_index,
        real_match.end_index,
        md.frame_count,
        real_match.score,
    )
    if progress:
        progress(1.0, "Analysis complete")
    return LoopPlan(
        source=str(source),
        metadata=md,
        match=real_match,
        transition_frames=max(0, int(config.transition_frames)),
        transition_kind=str(config.transition_kind),
        target_duration=float(config.target_duration),
        loop_mode=str(config.loop_mode),
    )


def _generate_segment_frames(plan: LoopPlan) -> Iterator[np.ndarray]:
    """Yield BGR frames for one ``segment_frames``-long loop iteration with crossfaded join."""

    src = plan.source
    start = plan.match.start_index
    end = plan.match.end_index
    transition = max(0, min(plan.transition_frames, plan.segment_frames // 3))
    blend = transitions.get(plan.transition_kind)

    # Pre-load the first ``transition`` frames of the segment for blending
    # against the tail at the join.
    head: list[np.ndarray] = []
    for _idx, frame in iter_frames(src, start=start, end=start + transition):
        head.append(frame.copy())

    # Iterate from start..end-1, blending the last ``transition`` frames with
    # the head buffer.
    last_blend_start = (end - start) - transition
    for pos, (_idx, frame) in enumerate(iter_frames(src, start=start, end=end)):
        if transition > 0 and pos >= last_blend_start:
            t_idx = pos - last_blend_start
            alpha = (t_idx + 1) / (transition + 1)
            head_frame = head[min(t_idx, len(head) - 1)] if head else frame
            yield blend(frame, head_frame, alpha)
        else:
            yield frame


def _generate_pingpong_frames(plan: LoopPlan) -> Iterator[np.ndarray]:
    forward = list(_generate_segment_frames(plan))
    backward = list(reversed(forward))[1:-1]
    yield from forward
    yield from backward


def _generate_reverse_frames(plan: LoopPlan) -> Iterator[np.ndarray]:
    frames = list(_generate_segment_frames(plan))
    yield from reversed(frames)


def iter_loop_frames(plan: LoopPlan) -> Iterator[np.ndarray]:
    """Yield frames for the *target_duration* of the loop, looping as needed."""

    mode = plan.loop_mode.lower()
    if mode == "pingpong":
        def segment_provider():
            return list(_generate_pingpong_frames(plan))
    elif mode == "reverse":
        def segment_provider():
            return list(_generate_reverse_frames(plan))
    else:
        def segment_provider():
            return list(_generate_segment_frames(plan))

    one_iter = segment_provider()
    if not one_iter:
        return

    if mode == "infinite":
        # Caller drives the loop; we just yield one iteration.
        yield from one_iter
        return

    fps = plan.metadata.fps or 30.0
    target_frames = max(len(one_iter), round(plan.target_duration * fps))
    emitted = 0
    while emitted < target_frames:
        for f in one_iter:
            if emitted >= target_frames:
                break
            yield f
            emitted += 1


def render_to_file(
    plan: LoopPlan,
    output: str | Path,
    config: LoopEngineConfig,
    progress: ProgressFn | None = None,
) -> Path:
    """Render the loop to a video file via FFmpeg (no audio).

    Audio is multiplexed separately by the export pipeline.
    """

    fps_out = config.output_fps or plan.metadata.fps or 30.0
    width = plan.metadata.width
    height = plan.metadata.height
    if width <= 0 or height <= 0:
        raise LoopEngineError("Source video has invalid dimensions")

    encoder = encoders().best_encoder(config.video_codec, prefer=config.preferred_encoder)

    cmd = [
        require_ffmpeg(),
        "-y",
        "-hide_banner",
        "-loglevel",
        "warning",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "bgr24",
        "-s",
        f"{width}x{height}",
        "-r",
        f"{fps_out:.5f}",
        "-i",
        "-",
        "-an",
        "-c:v",
        encoder,
        "-pix_fmt",
        config.pixel_format,
        "-b:v",
        f"{config.video_bitrate_kbps}k",
    ]
    if encoder == "libx264":
        cmd += ["-preset", "medium", "-crf", str(config.crf)]
    if encoder == "h264_nvenc":
        cmd += ["-preset", "p4", "-rc", "vbr_hq", "-cq", str(config.crf)]
    cmd += [str(output)]

    log.info("Render encoder=%s -> %s", encoder, output)
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    assert proc.stdin is not None

    start_time = time.time()
    target_frames = max(1, round(plan.target_duration * fps_out))
    emitted = 0
    last_progress = 0.0
    try:
        for frame in iter_loop_frames(plan):
            try:
                proc.stdin.write(np.ascontiguousarray(frame).tobytes())
            except BrokenPipeError as exc:
                raise LoopEngineError(
                    f"FFmpeg closed pipe unexpectedly after {emitted} frames"
                ) from exc
            emitted += 1
            if progress and emitted % 8 == 0:
                pct = min(1.0, emitted / target_frames)
                if pct - last_progress > 0.01:
                    progress(pct, f"Rendering frame {emitted}/{target_frames}")
                    last_progress = pct
    finally:
        with contextlib.suppress(Exception):
            proc.stdin.close()
        proc.wait()

    elapsed = time.time() - start_time
    if proc.returncode != 0:
        stderr = (proc.stderr.read().decode("utf-8", errors="replace") if proc.stderr else "")
        raise LoopEngineError(f"FFmpeg encoder exited {proc.returncode}: {stderr[-1500:]}")
    log.info("Render done: %d frames in %.1fs (%.2f fps)", emitted, elapsed, emitted / max(elapsed, 1e-6))
    if progress:
        progress(1.0, "Encoding complete")
    return Path(output)
