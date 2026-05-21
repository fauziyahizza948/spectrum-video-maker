# AI Loop Studio

Professional, AI-assisted desktop application for crafting **seamless looping videos** — content creators, streamers, music visualizer makers, anime editors, ASMR / ambience producers, and live-wallpaper studios.

> Python · PyQt6 · FFmpeg · OpenCV · librosa · (optional) PyTorch / ONNX Runtime

---

## Why

Most loop tools either cut the video bluntly (audible/visible pop) or require deep manual editing in a NLE. AI Loop Studio combines:

- A **smart loop detector** that scores frame pairs by pixel similarity, edge alignment, and **optical-flow continuity** to choose the join that the eye can't see.
- **Equal-power audio crossfade** with anti-pop / anti-click so soundtracks loop forever without ticks.
- A **GPU-accelerated encoder** (NVENC / QSV / AMF / VideoToolbox, automatically chosen) that hands the heavy lifting to hardware.
- A **batch queue** + **24/7 RTMP streamer** so you can drop one source clip in and walk away.

## Features

| Area | Highlights |
|---|---|
| **Import** | MP4 / MKV / AVI / MOV / WebM / FLV / GIF — drag & drop, metadata probe |
| **Seamless Loop Engine** | Frame pixel + Canny edge + Farneback optical-flow consistency |
| **Transitions** | Crossfade, motion-blend (optical flow morph), dissolve, cinematic, dynamic morph |
| **Loop modes** | Smart, Normal, Reverse, Ping-Pong, Infinite, Cinematic, Slow, Wallpaper, Music, Ambient |
| **Audio engine** | Equal-power crossfade, BPM detection (librosa), peak/RMS normalisation, reverb / echo / shelf EQ / compressor / limiter / stereo widen |
| **Multi-track mixer** | Per-track gain, fade in/out, offset |
| **Music Visualizer** | Spectrum / Bar / Wave / Circle (more shaders coming) |
| **Export** | H.264 / H.265 / VP9 / GIF · 720p–8K · 24/30/60/120 fps · presets for YouTube, Shorts, TikTok, Reels, OBS, Wallpaper, Anime, Cinematic |
| **GPU** | Auto-detect & pick best encoder (NVENC > QSV > AMF > VideoToolbox > libx264) |
| **Batch** | Queue manager, background thread worker, progress reporting |
| **Live stream** | RTMP push to YouTube / Twitch / TikTok / Facebook + custom · 24-hour playlist loop, auto-reconnect |
| **AI** | Real-ESRGAN upscale, GFPGAN restoration, RIFE interpolation wrappers (download on demand) — graceful Lanczos / Farneback fallbacks |
| **Project files** | JSON `.loopproj`, atomic writes, auto-backup |
| **Hardware monitor** | CPU / RAM / GPU% / VRAM / temperature with warning thresholds |
| **Dependency checker** | Surfaces missing FFmpeg / codecs / Python libs at startup |
| **UI** | PyQt6 dark + glass + neon, responsive layout, dockable navigation |
| **Build** | PyInstaller helper to produce single-file `.exe` / binary |

## Quick start

```bash
# 1. Clone & install
python -m venv .venv && source .venv/bin/activate
pip install -r loop_studio/requirements.txt

# 2. Run from source
python loop_studio/main.py

# 3. (Optional) install AI dependencies for upscale / interpolation
pip install -r loop_studio/requirements-ai.txt
```

### Build an executable

```bash
pip install pyinstaller
python loop_studio/scripts/build_exe.py
# -> loop_studio/dist/AILoopStudio[.exe]
```

## Architecture

```
loop_studio/
├── main.py                     # Standalone launcher
├── pyproject.toml              # Build / install / lint config
├── requirements.txt            # Runtime deps
├── requirements-ai.txt         # Optional AI deps
├── scripts/                    # Build + install helpers
├── tests/                      # pytest test-suite
└── loop_studio/                # Application package
    ├── app.py                  # Qt entrypoint
    ├── core/                   # Logging, paths, settings, project, cache, hardware, errors
    ├── video/                  # FFmpeg wrapper, metadata, reader, transitions, loop engine
    ├── audio/                  # I/O, crossfade, BPM, normalise, effects, mixer
    ├── visualizer/             # Spectrum / bar / wave / circle renderers
    ├── ai/                     # Upscale / denoise / interp + model registry
    ├── export/                 # Presets, encoder pipeline, batch queue
    ├── stream/                 # RTMP live streamer
    ├── ui/                     # PyQt6 main window, theme, widgets, pages
    └── utils/                  # Misc helpers
```

The engines are **strictly UI-free** — every module under `core/`, `video/`, `audio/`, `ai/`, `export/`, `stream/` is reusable as a library and can be driven from a CLI or notebook.

## Roadmap

The following features are scaffolded with stubs and dependency hooks — drop in models or backends to enable them fully:

- Real-ESRGAN / Waifu2x / Anime4K / GFPGAN inference (currently using Lanczos/Farneback fallbacks)
- RIFE / DAIN frame interpolation (currently optical-flow morph)
- AI-generated transitions / particles / cinematic effects
- Cloud render & project sync (requires backend)
- License / subscription management (requires backend)
- OBS Studio plugin / virtual camera (requires native driver)
- Wallpaper Engine direct publish
- Copyright detection (requires third-party API)

## Development

```bash
# Lint + tests
pip install ruff pytest
ruff check loop_studio
pytest -q
```

## License

MIT — see top-level repo.
