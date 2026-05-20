"""High-level seamless-loop planner + frame generator.

The planner answers two questions:

1. **Where should the loop start and end** inside the source clip such that the
   first frame matches the last frame as closely as possible? We sample a small
   set of thumbnails and use :mod:`frame_matching` to pick the best pair.
2. **How should the loop be stretched to the target duration?** We compute the
   number of full repetitions plus a possibly truncated last cycle, and emit
   crossfaded "stitch" frames at every cycle boundary.

The result is a :class:`LoopPlan` containing a stream of *(source_frame_index,
mix_with_index, alpha)* tuples which the export pipeline can decode in order.
"""
from __future__ import annotations

import math
from collections.abc import Iterator
from dataclasses import dataclass, field

from .loop_modes import LoopMode


@dataclass
class FrameOp:
    """A single output-frame instruction.

    * ``primary``: frame index into the source video.
    * ``secondary``: optional frame index to blend with.
    * ``alpha``: 0.0 -> use ``primary``; 1.0 -> use ``secondary``.
    * ``reverse``: if ``True``, the *secondary* frame should be read in reverse
      direction (used by ping-pong loops).
    """

    primary: int
    secondary: int | None = None
    alpha: float = 0.0
    reverse: bool = False


@dataclass
class LoopPlan:
    source_fps: float
    output_fps: float
    output_frames: int
    loop_in: int
    loop_out: int
    transition_frames: int
    mode: LoopMode
    operations: list[FrameOp] = field(default_factory=list)

    @property
    def duration_seconds(self) -> float:
        return self.output_frames / self.output_fps if self.output_fps else 0.0


@dataclass
class LoopOptions:
    target_duration: float = 30.0
    output_fps: float | None = None  # default: match source
    crossfade_seconds: float = 0.5
    mode: LoopMode = LoopMode.SEAMLESS
    transition_style: str = "crossfade"
    sample_count: int = 24  # number of thumbnails to sample when scoring loop points
    min_gap_seconds: float = 1.5  # minimum loop length when searching for boundaries


class SeamlessLoopEngine:
    """Plans seamless loops from a single source clip."""

    def plan(
        self,
        source_fps: float,
        source_frame_count: int,
        thumbnails: list,
        options: LoopOptions,
    ) -> LoopPlan:
        from .frame_matching import best_loop_pair, downsample, pixel_similarity  # local import

        output_fps = options.output_fps or source_fps or 30.0
        output_frames = max(1, int(round(options.target_duration * output_fps)))
        transition_frames = max(0, int(round(options.crossfade_seconds * output_fps)))

        loop_in = 0
        loop_out = max(0, source_frame_count - 1)

        if options.mode in {LoopMode.SEAMLESS, LoopMode.CINEMATIC, LoopMode.AI, LoopMode.WALLPAPER}:
            # AI/seamless modes: prefer the best matching pair from the sampled thumbnails.
            if len(thumbnails) >= 2:
                thumbs = [downsample(f) for f in thumbnails]
                min_gap = max(1, int(options.min_gap_seconds * source_fps / max(1, len(thumbnails))))
                candidates = best_loop_pair(thumbs, min_gap_frames=min_gap, top_k=5)
                if candidates:
                    best = candidates[0]
                    span = source_frame_count
                    n = len(thumbnails) - 1
                    if n > 0:
                        loop_in = int(best.start_index * span / n)
                        loop_out = int(best.end_index * span / n)
                    # Ensure ordering even on degenerate small samples.
                    if loop_out <= loop_in + 2:
                        loop_in, loop_out = 0, max(2, source_frame_count - 1)
                # touch helper for side-effect-free import
                _ = pixel_similarity
        elif options.mode == LoopMode.REVERSE:
            loop_in = 0
            loop_out = max(0, source_frame_count - 1)
        elif options.mode == LoopMode.PING_PONG:
            loop_in = 0
            loop_out = max(0, source_frame_count - 1)
        # Other modes use the entire clip.

        ops = list(self._generate_ops(loop_in, loop_out, output_frames, transition_frames, options.mode))

        return LoopPlan(
            source_fps=source_fps,
            output_fps=output_fps,
            output_frames=output_frames,
            loop_in=loop_in,
            loop_out=loop_out,
            transition_frames=transition_frames,
            mode=options.mode,
            operations=ops,
        )

    # ----- op generators ---------------------------------------------------
    def _generate_ops(
        self,
        loop_in: int,
        loop_out: int,
        output_frames: int,
        transition_frames: int,
        mode: LoopMode,
    ) -> Iterator[FrameOp]:
        cycle_len = max(1, loop_out - loop_in + 1)

        if mode == LoopMode.REVERSE:
            yield from self._reverse(loop_in, loop_out, output_frames)
            return
        if mode == LoopMode.PING_PONG:
            yield from self._ping_pong(loop_in, loop_out, output_frames)
            return

        # Default: normal/seamless with crossfade stitch at cycle boundary.
        for i in range(output_frames):
            cycle_pos = i % cycle_len
            primary = loop_in + cycle_pos

            # Inside the trailing crossfade window of each cycle, blend with the
            # *first* frame of the next cycle.
            if transition_frames > 0 and cycle_pos >= cycle_len - transition_frames:
                offset = cycle_pos - (cycle_len - transition_frames)
                alpha = (offset + 1) / (transition_frames + 1)
                secondary = loop_in + offset
                yield FrameOp(primary=primary, secondary=secondary, alpha=alpha)
            else:
                yield FrameOp(primary=primary)

    def _reverse(self, loop_in: int, loop_out: int, output_frames: int) -> Iterator[FrameOp]:
        cycle_len = max(1, loop_out - loop_in + 1)
        for i in range(output_frames):
            cycle_pos = i % cycle_len
            yield FrameOp(primary=loop_out - cycle_pos)

    def _ping_pong(self, loop_in: int, loop_out: int, output_frames: int) -> Iterator[FrameOp]:
        cycle_len = max(1, loop_out - loop_in + 1)
        period = max(1, cycle_len * 2 - 2)
        for i in range(output_frames):
            t = i % period
            if t < cycle_len:
                yield FrameOp(primary=loop_in + t)
            else:
                back = period - t
                yield FrameOp(primary=loop_in + back, reverse=True)


def estimate_repetitions(target_seconds: float, clip_seconds: float) -> int:
    """How many full repetitions of a clip fit into ``target_seconds``."""
    if clip_seconds <= 0:
        return 0
    return int(math.ceil(target_seconds / clip_seconds))
