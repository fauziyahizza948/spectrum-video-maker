"""Multi-track mixer with per-track gain and offset."""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

from .io import AudioClip


@dataclass
class MixerTrack:
    clip: AudioClip
    gain: float = 1.0
    offset_s: float = 0.0
    muted: bool = False


@dataclass
class Mixer:
    sample_rate: int = 48000
    channels: int = 2
    tracks: list[MixerTrack] = field(default_factory=list)

    def add(self, clip: AudioClip, gain: float = 1.0, offset_s: float = 0.0) -> None:
        self.tracks.append(MixerTrack(clip=clip, gain=gain, offset_s=offset_s))

    def render(self, duration: float | None = None) -> AudioClip:
        if not self.tracks:
            return AudioClip(
                samples=np.zeros((int((duration or 0) * self.sample_rate), self.channels), dtype=np.float32),
                sample_rate=self.sample_rate,
            )
        if duration is None:
            duration = max(t.clip.duration + max(0.0, t.offset_s) for t in self.tracks)
        total_frames = round(duration * self.sample_rate)
        out = np.zeros((total_frames, self.channels), dtype=np.float32)

        for t in self.tracks:
            if t.muted:
                continue
            s = t.clip.samples
            if s.ndim == 1:
                s = s[:, None]
            if s.shape[1] != self.channels:
                if s.shape[1] == 1:
                    s = np.repeat(s, self.channels, axis=1)
                else:
                    s = s[:, : self.channels]
            offset_frames = round(t.offset_s * self.sample_rate)
            if offset_frames >= total_frames:
                continue
            length = min(s.shape[0], total_frames - max(offset_frames, 0))
            if length <= 0:
                continue
            start = max(offset_frames, 0)
            src_start = -offset_frames if offset_frames < 0 else 0
            out[start : start + length] += s[src_start : src_start + length] * float(t.gain)

        np.clip(out, -1.0, 1.0, out=out)
        return AudioClip(samples=out, sample_rate=self.sample_rate)
