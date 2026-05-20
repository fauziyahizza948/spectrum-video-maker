"""Final-stage video export via FFmpeg.

The renderer accepts a :class:`LoopPlan`, a source video, optional audio buffer,
and target settings; it spawns FFmpeg, pipes raw BGR frames into it, and parses
progress lines back to the caller.
"""
from __future__ import annotations

import shutil
import subprocess
import threading
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

from ..audio.crossfade import tile_to_duration
from ..audio.reader import AudioBuffer
from ..loop.motion_blend import build_transition
from ..loop.seamless_loop import LoopPlan
from ..video.reader import open_reader
from .encoder_detect import EncoderInfo, pick_encoder

ProgressCb = Callable[[float, str], None]


@dataclass
class RenderSettings:
    width: int = 1920
    height: int = 1080
    fps: int = 30
    bitrate: str = "8M"
    container: str = "mp4"
    encoder: str = "auto"
    audio_codec: str = "aac"
    audio_bitrate: str = "192k"
    pixel_format: str = "yuv420p"


def _ffmpeg_bin() -> str:
    bin_ = shutil.which("ffmpeg")
    if not bin_:
        raise RuntimeError("ffmpeg is required for export. Install it and ensure it is on PATH.")
    return bin_


def _build_command(
    settings: RenderSettings,
    encoder: EncoderInfo,
    audio_path: Path | None,
    out_path: Path,
) -> list[str]:
    cmd: list[str] = [
        _ffmpeg_bin(),
        "-y",
        "-hide_banner",
        "-loglevel",
        "error",
        "-progress",
        "pipe:2",
        # Video input from stdin: raw BGR24 frames.
        "-f",
        "rawvideo",
        "-pix_fmt",
        "bgr24",
        "-s",
        f"{settings.width}x{settings.height}",
        "-r",
        str(settings.fps),
        "-i",
        "pipe:0",
    ]
    if audio_path is not None:
        cmd += ["-i", str(audio_path)]
    cmd += [
        "-c:v",
        encoder.name,
        "-pix_fmt",
        settings.pixel_format,
        "-b:v",
        settings.bitrate,
        "-r",
        str(settings.fps),
    ]
    if audio_path is not None:
        cmd += [
            "-c:a",
            settings.audio_codec,
            "-b:a",
            settings.audio_bitrate,
            "-shortest",
        ]
    cmd += ["-movflags", "+faststart", str(out_path)]
    return cmd


def _read_progress(stderr, cb: ProgressCb | None, total_frames: int) -> None:
    if cb is None:
        return
    for raw in iter(stderr.readline, b""):
        line = raw.decode("utf-8", errors="ignore").strip()
        if not line:
            continue
        if line.startswith("frame="):
            try:
                cur = int(line.split("=", 1)[1])
                cb(min(1.0, cur / total_frames) if total_frames else 0.0, f"frame {cur}/{total_frames}")
            except ValueError:
                pass
        elif line.startswith("progress="):
            value = line.split("=", 1)[1]
            if value == "end":
                cb(1.0, "done")


def _resize_for_output(frame, width: int, height: int):
    import cv2  # local import

    h, w = frame.shape[:2]
    if w == width and h == height:
        return frame
    return cv2.resize(frame, (width, height), interpolation=cv2.INTER_AREA)


class LoopRenderer:
    """Renders a :class:`LoopPlan` into a final video file."""

    def __init__(self, source_video: str | Path, plan: LoopPlan, settings: RenderSettings) -> None:
        self.source_video = Path(source_video)
        self.plan = plan
        self.settings = settings

    def render(
        self,
        output_path: str | Path,
        audio_buffer: AudioBuffer | None = None,
        transition_style: str = "crossfade",
        progress_cb: ProgressCb | None = None,
        cancel_check: Callable[[], bool] | None = None,
    ) -> Path:
        import numpy as np  # noqa: F401
        import soundfile as sf

        encoder = pick_encoder(self.settings.encoder)
        out_path = Path(output_path)
        out_path.parent.mkdir(parents=True, exist_ok=True)

        # Optionally write the audio buffer to a temp WAV next to the output
        # so FFmpeg can pull it as a second input.
        tmp_audio: Path | None = None
        if audio_buffer is not None and audio_buffer.samples.size > 0:
            tmp_audio = out_path.with_suffix(".audio.wav")
            target_seconds = self.plan.output_frames / self.plan.output_fps
            tiled = tile_to_duration(audio_buffer, target_seconds)
            sf.write(str(tmp_audio), tiled.samples, tiled.sample_rate)

        cmd = _build_command(self.settings, encoder, tmp_audio, out_path)
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
        if progress_cb:
            t = threading.Thread(
                target=_read_progress,
                args=(proc.stderr, progress_cb, self.plan.output_frames),
                daemon=True,
            )
            t.start()

        try:
            self._stream_frames(proc, transition_style, cancel_check)
        finally:
            try:
                if proc.stdin:
                    proc.stdin.close()
            except OSError:
                pass
            proc.wait()
            if tmp_audio is not None:
                try:
                    tmp_audio.unlink()
                except OSError:
                    pass

        if proc.returncode != 0:
            err = b""
            try:
                err = proc.stderr.read() if proc.stderr else b""
            except Exception:  # pragma: no cover
                pass
            raise RuntimeError(f"FFmpeg failed (rc={proc.returncode}): {err.decode('utf-8', 'ignore')[:300]}")

        if progress_cb:
            progress_cb(1.0, "complete")
        return out_path

    # ----- internal --------------------------------------------------------
    def _stream_frames(
        self,
        proc: subprocess.Popen,
        transition_style: str,
        cancel_check: Callable[[], bool] | None,
    ) -> None:
        width = self.settings.width
        height = self.settings.height

        with open_reader(self.source_video) as reader:
            cache: dict[int, object] = {}

            def read_frame(idx: int):
                if idx in cache:
                    return cache[idx]
                reader.seek(idx)
                f = reader.read()
                if f is None:
                    return None
                if len(cache) < 64:
                    cache[idx] = f
                return f

            for op in self.plan.operations:
                if cancel_check and cancel_check():
                    break
                primary = read_frame(op.primary)
                if primary is None:
                    continue
                if op.secondary is not None:
                    secondary = read_frame(op.secondary)
                    if secondary is not None:
                        blended = build_transition([primary], [secondary], style=transition_style)[0]
                        frame = blended
                    else:
                        frame = primary
                else:
                    frame = primary

                frame = _resize_for_output(frame, width, height)
                try:
                    proc.stdin.write(frame.tobytes())
                except BrokenPipeError:
                    break


def render_loop(
    source_video: str | Path,
    plan: LoopPlan,
    output_path: str | Path,
    settings: RenderSettings,
    audio_buffer: AudioBuffer | None = None,
    transition_style: str = "crossfade",
    progress_cb: ProgressCb | None = None,
    cancel_check: Callable[[], bool] | None = None,
) -> Path:
    return LoopRenderer(source_video, plan, settings).render(
        output_path=output_path,
        audio_buffer=audio_buffer,
        transition_style=transition_style,
        progress_cb=progress_cb,
        cancel_check=cancel_check,
    )
