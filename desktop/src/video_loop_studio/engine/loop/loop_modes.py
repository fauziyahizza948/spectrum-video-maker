"""Enumerations of supported loop strategies."""
from __future__ import annotations

import enum


class LoopMode(str, enum.Enum):
    NORMAL = "normal"
    SEAMLESS = "seamless"
    REVERSE = "reverse"
    PING_PONG = "ping_pong"
    INFINITE = "infinite"
    CINEMATIC = "cinematic"
    AI = "ai"
    SLOW_MOTION = "slow_motion"
    WALLPAPER = "wallpaper"
    MUSIC = "music"
    AMBIENT = "ambient"

    @classmethod
    def list(cls) -> list[str]:
        return [m.value for m in cls]


class TransitionStyle(str, enum.Enum):
    CROSSFADE = "crossfade"
    MOTION_BLEND = "motion_blend"
    DYNAMIC_DISSOLVE = "dynamic_dissolve"
    CINEMATIC = "cinematic"
    SMOOTH_MORPH = "smooth_morph"

    @classmethod
    def list(cls) -> list[str]:
        return [t.value for t in cls]
