"""Curated export presets (TikTok / YouTube / Shorts / Reels / Cinematic …)."""
from __future__ import annotations

from dataclasses import dataclass


@dataclass
class ExportPreset:
    name: str
    label: str
    width: int
    height: int
    fps: int
    bitrate: str
    container: str = "mp4"
    audio_bitrate: str = "192k"
    description: str = ""


EXPORT_PRESETS: list[ExportPreset] = [
    ExportPreset("youtube_1080p", "YouTube 1080p", 1920, 1080, 30, "8M",
                 description="Landscape 16:9, balanced quality/size."),
    ExportPreset("youtube_4k", "YouTube 4K", 3840, 2160, 30, "35M",
                 description="Ultra HD landscape 16:9."),
    ExportPreset("youtube_8k", "YouTube 8K", 7680, 4320, 30, "120M",
                 description="Cinematic 8K for premium uploads."),
    ExportPreset("youtube_shorts", "YouTube Shorts", 1080, 1920, 30, "8M",
                 description="Vertical 9:16, ≤60s."),
    ExportPreset("tiktok", "TikTok", 1080, 1920, 30, "6M",
                 description="Vertical 9:16."),
    ExportPreset("reels", "Instagram Reels", 1080, 1920, 30, "6M",
                 description="Vertical 9:16."),
    ExportPreset("obs_streaming", "OBS Streaming", 1920, 1080, 60, "6M",
                 description="60 FPS for live streaming."),
    ExportPreset("wallpaper", "Wallpaper Loop", 1920, 1080, 30, "12M",
                 description="High-bitrate landscape loop for desktop wallpapers."),
    ExportPreset("anime_4k", "Anime 4K", 3840, 2160, 60, "40M",
                 description="High-FPS anime upscale."),
    ExportPreset("cinematic", "Cinematic 24fps", 2560, 1080, 24, "18M", "mov",
                 description="Anamorphic 24 FPS feel."),
    ExportPreset("gif_small", "GIF (small)", 480, 480, 15, "0",
                 container="gif", audio_bitrate="0", description="Lightweight GIF."),
    ExportPreset("webm_vp9", "WebM VP9", 1920, 1080, 30, "5M", "webm",
                 description="Open-format VP9."),
]


def preset_by_name(name: str) -> ExportPreset:
    for p in EXPORT_PRESETS:
        if p.name == name:
            return p
    return EXPORT_PRESETS[0]
