"""Music visualizer renderers (spectrum / bar / wave / circle)."""

from .bar import BarVisualizer
from .base import Visualizer
from .circle import CircleVisualizer
from .spectrum import SpectrumVisualizer
from .wave import WaveVisualizer

__all__ = [
    "BarVisualizer",
    "CircleVisualizer",
    "SpectrumVisualizer",
    "Visualizer",
    "WaveVisualizer",
    "get",
]


def get(kind: str) -> type[Visualizer]:
    kind = (kind or "").lower()
    mapping = {
        "spectrum": SpectrumVisualizer,
        "bar": BarVisualizer,
        "wave": WaveVisualizer,
        "circle": CircleVisualizer,
    }
    return mapping.get(kind, SpectrumVisualizer)
