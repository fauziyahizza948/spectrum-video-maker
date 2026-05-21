"""RTMP live streamer with auto-reconnect and playlist looping.

Implementation note: instead of re-implementing an RTMP client, we shell out
to FFmpeg and stream a looping concat of one or more input files. FFmpeg's
``-re`` flag rate-limits to real-time and ``-stream_loop -1`` produces an
infinite source which is exactly what 24/7 streamers need.
"""

from __future__ import annotations

import subprocess
import threading
import time
from collections.abc import Callable
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path

from ..core.errors import StreamError
from ..core.logger import get_logger
from ..video.ffmpeg_wrapper import encoders, require_ffmpeg

log = get_logger(__name__)


STREAM_ENDPOINTS = {
    "youtube": "rtmp://a.rtmp.youtube.com/live2/{key}",
    "twitch": "rtmp://live.twitch.tv/app/{key}",
    "facebook": "rtmps://live-api-s.facebook.com:443/rtmp/{key}",
    "tiktok": "rtmp://push.tiktok.com/live/{key}",
    "custom": "{key}",
}


class StreamState(str, Enum):
    IDLE = "idle"
    CONNECTING = "connecting"
    LIVE = "live"
    RECONNECTING = "reconnecting"
    STOPPED = "stopped"
    FAILED = "failed"


@dataclass
class RTMPDestination:
    platform: str
    stream_key: str
    custom_url: str | None = None
    bitrate_kbps: int = 4500
    width: int = 1920
    height: int = 1080
    fps: int = 30
    codec: str = "h264"

    @property
    def url(self) -> str:
        if self.platform == "custom" and self.custom_url:
            return self.custom_url
        template = STREAM_ENDPOINTS.get(self.platform, STREAM_ENDPOINTS["custom"])
        return template.format(key=self.stream_key)


@dataclass
class RTMPStreamer:
    """Loop a playlist of MP4 files to an RTMP destination."""

    inputs: list[Path]
    destination: RTMPDestination
    reconnect: bool = True
    max_retries: int = 8
    backoff_seconds: float = 3.0
    on_state: Callable[[StreamState, str], None] | None = None
    state: StreamState = StreamState.IDLE

    _proc: subprocess.Popen | None = field(default=None, init=False, repr=False)
    _thread: threading.Thread | None = field(default=None, init=False, repr=False)
    _stop: threading.Event = field(default_factory=threading.Event, init=False, repr=False)

    def start(self) -> None:
        if self._thread and self._thread.is_alive():
            return
        if not self.inputs:
            raise StreamError("No input files specified for stream")
        self._stop.clear()
        self._thread = threading.Thread(target=self._run, name="RTMPStreamer", daemon=True)
        self._thread.start()

    def stop(self) -> None:
        self._stop.set()
        if self._proc and self._proc.poll() is None:
            try:
                self._proc.terminate()
                self._proc.wait(timeout=5)
            except Exception:
                self._proc.kill()
        self._set_state(StreamState.STOPPED, "Stopped by user")

    def _set_state(self, state: StreamState, message: str) -> None:
        self.state = state
        log.info("Stream %s: %s", state.value, message)
        if self.on_state:
            try:
                self.on_state(state, message)
            except Exception:  # pragma: no cover
                log.exception("on_state callback failed")

    def _build_command(self) -> list[str]:
        ff = require_ffmpeg()
        cap = encoders()
        enc = cap.best_encoder(self.destination.codec, prefer="auto")

        cmd: list[str] = [
            ff,
            "-hide_banner",
            "-loglevel",
            "warning",
            "-re",
        ]
        if len(self.inputs) == 1:
            cmd += ["-stream_loop", "-1", "-i", str(self.inputs[0])]
        else:
            concat_list = self._write_concat_list()
            cmd += [
                "-f",
                "concat",
                "-safe",
                "0",
                "-stream_loop",
                "-1",
                "-i",
                str(concat_list),
            ]

        cmd += [
            "-c:v",
            enc,
            "-pix_fmt",
            "yuv420p",
            "-b:v",
            f"{self.destination.bitrate_kbps}k",
            "-maxrate",
            f"{int(self.destination.bitrate_kbps * 1.1)}k",
            "-bufsize",
            f"{self.destination.bitrate_kbps * 2}k",
            "-g",
            str(self.destination.fps * 2),
            "-s",
            f"{self.destination.width}x{self.destination.height}",
            "-r",
            str(self.destination.fps),
            "-c:a",
            "aac",
            "-b:a",
            "160k",
            "-f",
            "flv",
            self.destination.url,
        ]
        return cmd

    def _write_concat_list(self) -> Path:
        from ..core.paths import cache_dir

        path = cache_dir() / "stream_concat.txt"
        path.write_text("\n".join(f"file '{p}'" for p in self.inputs), encoding="utf-8")
        return path

    def _run(self) -> None:
        attempt = 0
        while not self._stop.is_set():
            attempt += 1
            self._set_state(StreamState.CONNECTING, f"Attempt {attempt}")
            cmd = self._build_command()
            try:
                self._proc = subprocess.Popen(cmd, stderr=subprocess.PIPE, stdout=subprocess.DEVNULL)
            except (OSError, ValueError) as exc:
                self._set_state(StreamState.FAILED, f"Spawn failed: {exc}")
                return
            self._set_state(StreamState.LIVE, "Streaming live")
            rc = self._proc.wait()
            if self._stop.is_set():
                return
            stderr = ""
            if self._proc.stderr is not None:
                try:
                    stderr = self._proc.stderr.read().decode("utf-8", "replace")[-800:]
                except Exception:
                    stderr = ""
            if rc == 0:
                self._set_state(StreamState.STOPPED, "Stream ended normally")
                return
            if not self.reconnect or attempt >= self.max_retries:
                self._set_state(StreamState.FAILED, f"FFmpeg exited {rc}. {stderr}")
                return
            wait = self.backoff_seconds * min(8, attempt)
            self._set_state(StreamState.RECONNECTING, f"Reconnecting in {wait:.1f}s ({stderr[-200:]})")
            time.sleep(wait)
