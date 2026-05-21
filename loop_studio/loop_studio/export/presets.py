"""Predefined export presets (TikTok, YouTube, Shorts, Reels, OBS, Wallpaper...)."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ExportPreset:
    name: str
    width: int
    height: int
    fps: int
    codec: str
    container: str
    bitrate_kbps: int
    crf: int = 18
    description: str = ""


EXPORT_PRESETS: dict[str, ExportPreset] = {
    "youtube_1080p": ExportPreset(
        "YouTube 1080p", 1920, 1080, 60, "h264", "mp4", 12000, 18, "YouTube standard 1080p60"
    ),
    "youtube_4k": ExportPreset(
        "YouTube 4K", 3840, 2160, 60, "h265", "mp4", 45000, 20, "YouTube 4K"
    ),
    "shorts": ExportPreset(
        "YouTube Shorts", 1080, 1920, 60, "h264", "mp4", 12000, 19, "Vertical 9:16"
    ),
    "tiktok": ExportPreset(
        "TikTok", 1080, 1920, 60, "h264", "mp4", 10000, 19, "Vertical 9:16 (TikTok)"
    ),
    "reels": ExportPreset(
        "Instagram Reels", 1080, 1920, 30, "h264", "mp4", 8000, 19, "Vertical 9:16 (Reels)"
    ),
    "obs_stream": ExportPreset(
        "OBS / Live Stream", 1920, 1080, 60, "h264", "mp4", 6000, 21, "Suited for OBS source"
    ),
    "wallpaper_1080p": ExportPreset(
        "Wallpaper 1080p", 1920, 1080, 30, "h264", "mp4", 8000, 19, "Live wallpaper"
    ),
    "wallpaper_4k": ExportPreset(
        "Wallpaper 4K", 3840, 2160, 30, "h265", "mp4", 30000, 20, "4K live wallpaper"
    ),
    "anime_1080p": ExportPreset(
        "Anime 1080p", 1920, 1080, 60, "h265", "mp4", 16000, 17, "Anime/2D high bitrate"
    ),
    "cinematic_4k": ExportPreset(
        "Cinematic 4K", 3840, 2160, 24, "h265", "mp4", 40000, 18, "24fps cinematic"
    ),
    "gif_720p": ExportPreset(
        "GIF 720p", 1280, 720, 24, "gif", "gif", 0, 0, "Animated GIF"
    ),
}


def get_preset(key: str) -> ExportPreset:
    if key in EXPORT_PRESETS:
        return EXPORT_PRESETS[key]
    return EXPORT_PRESETS["youtube_1080p"]
