"""High-level export job runner that wires the loop engine + audio + muxing."""

from __future__ import annotations

import shutil
import tempfile
import time
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path

from ..audio import crossfade as audio_crossfade
from ..audio import io as audio_io
from ..audio.io import AudioClip
from ..core.errors import ExportError
from ..core.logger import get_logger
from ..core.project import Project
from ..video.ffmpeg_wrapper import encoders, run
from ..video.loop_engine import LoopEngineConfig, analyse, render_to_file

log = get_logger(__name__)

ProgressFn = Callable[[float, str], None]


@dataclass
class ExportJob:
    project: Project
    output: Path
    engine_config: LoopEngineConfig = field(default_factory=LoopEngineConfig)


@dataclass
class ExportResult:
    output: Path
    duration: float
    elapsed: float
    encoder: str


def _build_audio(project: Project, target_duration: float, sr: int = 48000) -> AudioClip | None:
    """Build the project's audio track at the requested duration."""

    clips: list[AudioClip] = []
    for t in project.audio_tracks:
        if t.muted:
            continue
        try:
            c = audio_io.load(t.path, target_sr=sr)
        except Exception as exc:
            log.warning("Skipping audio %s: %s", t.path, exc)
            continue
        c = AudioClip(samples=c.samples * float(t.volume), sample_rate=c.sample_rate)
        if t.fade_in:
            c = audio_crossfade.fade_in(c, int(t.fade_in * 1000))
        if t.fade_out:
            c = audio_crossfade.fade_out(c, int(t.fade_out * 1000))
        clips.append(c)
    # Fall back to the source video's own audio track when no explicit audio.
    if not clips and project.source_path:
        extracted = audio_io.extract_audio(project.source_path, target_sr=sr)
        if extracted:
            clips.append(extracted)
    if not clips:
        return None

    # Loop each clip to target duration with crossfade, then sum.
    looped = [audio_crossfade.crossfade_loop(c, target_duration=target_duration, crossfade_ms=250) for c in clips]

    length = min(c.samples.shape[0] for c in looped)
    summed = sum(c.samples[:length] for c in looped) / len(looped)
    return AudioClip(samples=summed.astype("float32"), sample_rate=sr)


def export(job: ExportJob, progress: ProgressFn | None = None) -> ExportResult:
    """Render + encode + mux the project into ``job.output``."""

    project = job.project
    src = Path(project.source_path)
    if not src.exists():
        raise ExportError(f"Source video not found: {src}")

    start = time.time()
    if progress:
        progress(0.0, "Analysing source")

    plan = analyse(
        src,
        LoopEngineConfig(
            transition_frames=project.loop.transition_frames,
            transition_kind=project.loop.transition_kind,
            target_duration=project.loop.target_duration,
            loop_mode=project.loop.mode,
            output_fps=project.loop.fps_override or float(project.export.fps),
            video_codec=project.export.codec,
            video_bitrate_kbps=project.export.bitrate_kbps,
            crf=project.export.crf,
            preferred_encoder=project.export.encoder,
            pixel_format=project.export.pixel_format,
        ),
        progress=lambda f, m: progress and progress(0.05 + 0.25 * f, m),
    )

    if progress:
        progress(0.32, "Rendering frames")

    tmp_dir = Path(tempfile.mkdtemp(prefix="loopstudio_"))
    video_only = tmp_dir / "video.mp4"

    try:
        render_to_file(
            plan,
            video_only,
            LoopEngineConfig(
                transition_frames=project.loop.transition_frames,
                transition_kind=project.loop.transition_kind,
                target_duration=project.loop.target_duration,
                loop_mode=project.loop.mode,
                output_fps=project.loop.fps_override or float(project.export.fps),
                video_codec=project.export.codec,
                video_bitrate_kbps=project.export.bitrate_kbps,
                crf=project.export.crf,
                preferred_encoder=project.export.encoder,
                pixel_format=project.export.pixel_format,
            ),
            progress=lambda f, m: progress and progress(0.32 + 0.45 * f, m),
        )

        # Build audio track
        if progress:
            progress(0.80, "Building audio track")
        audio_clip = _build_audio(project, target_duration=project.loop.target_duration)
        audio_path: Path | None = None
        if audio_clip is not None:
            audio_path = tmp_dir / "audio.wav"
            audio_io.save_wav(audio_clip, audio_path)

        # Resize / final encode -- if output dimensions differ from source we
        # let FFmpeg do a single scale pass while muxing audio.
        if progress:
            progress(0.88, "Muxing & finalising")
        output = Path(job.output)
        output.parent.mkdir(parents=True, exist_ok=True)

        cap = encoders()
        encoder = cap.best_encoder(project.export.codec, prefer=project.export.encoder)
        ff_args = [
            "-y",
            "-hide_banner",
            "-loglevel",
            "warning",
            "-i",
            str(video_only),
        ]
        if audio_path is not None:
            ff_args += ["-i", str(audio_path)]
        scale = f"scale={project.export.width}:{project.export.height}:flags=lanczos"
        ff_args += [
            "-vf",
            scale,
            "-c:v",
            encoder,
            "-pix_fmt",
            project.export.pixel_format,
            "-b:v",
            f"{project.export.bitrate_kbps}k",
            "-r",
            str(project.export.fps),
        ]
        if encoder == "libx264":
            ff_args += ["-preset", "medium", "-crf", str(project.export.crf)]
        if encoder == "h264_nvenc":
            ff_args += ["-preset", "p4", "-rc", "vbr_hq", "-cq", str(project.export.crf)]
        if audio_path is not None:
            ff_args += ["-c:a", "aac", "-b:a", "256k", "-shortest"]
        else:
            ff_args += ["-an"]
        ff_args += [str(output)]
        run(ff_args, timeout=None)

        elapsed = time.time() - start
        if progress:
            progress(1.0, "Export complete")
        return ExportResult(output=output, duration=plan.target_duration, elapsed=elapsed, encoder=encoder)
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)
