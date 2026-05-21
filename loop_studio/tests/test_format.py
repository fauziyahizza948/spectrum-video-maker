from __future__ import annotations

from loop_studio.utils.format import format_bitrate, format_duration, format_size


def test_format_size() -> None:
    assert "MB" in format_size(2 * 1024**2)


def test_format_duration_short() -> None:
    assert format_duration(75) == "01:15"


def test_format_duration_long() -> None:
    assert format_duration(3700) == "01:01:40"


def test_format_bitrate() -> None:
    assert format_bitrate(800) == "800 kbps"
    assert format_bitrate(8000) == "8.0 Mbps"
