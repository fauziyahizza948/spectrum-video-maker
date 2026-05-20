# Video Loop Studio (desktop)

Professional desktop application untuk membuat **video looping seamless ultra
halus** dengan AI-assisted frame matching, audio crossfade, music visualizer
GPU accelerated, dan FFmpeg/NVENC export.

Aplikasi ini hidup di subfolder `desktop/` di repo `spectrum-video-maker`. Web
app spectrum-video-maker yang lama tetap berjalan di root repo dan tidak
terpengaruh.

---

## Status fitur (v0.1 — fondasi yang sudah dibangun)

### Sudah jalan
- **Seamless Loop Engine** — frame matching (pixel similarity), optical-flow
  motion blending, transisi crossfade/cinematic/motion-warp, ping-pong &
  reverse loop, durasi target custom (5 s – 24 jam).
- **Audio Engine** — import MP3/WAV/FLAC/OGG/AAC/M4A (soundfile + pydub),
  fade in/out, equal-power loop crossfade, normalisasi, soft limiter,
  reverb sederhana, beat / BPM detection (librosa, dengan fallback envelope
  picker).
- **Music Visualizer** — spectrum mirror, bar, circle, wave (NumPy renderer ke
  RGBA), FFT/log-spaced binning, sensitivity & accent color.
- **Export Engine** — FFmpeg pipe (raw BGR24), GPU encoder auto-detect dengan
  *dry-run* probing (NVENC / QSV / AMF / VideoToolbox / VAAPI), 12 preset
  (YouTube 1080p/4K/8K, Shorts, TikTok, Reels, OBS, Wallpaper, Anime 4K,
  Cinematic 24p, GIF, WebM VP9), progress callback parser.
- **Project file format** — `.vlsproj` (JSON), save/load + auto-backup.
- **Batch render queue** — multi-thread `QueueManager` dengan progress reporter
  dan cancel.
- **Hardware monitor** — CPU/RAM via psutil, GPU/VRAM/temp via pynvml (opsional).
- **Dependency checker** — laporan ffmpeg/ffprobe + library Python di startup.
- **Dark/glassmorphism UI** PyQt6 dengan 7 halaman (Dashboard, Video Editor,
  Audio Editor, Visualizer, Export, Queue, Settings).
- **PyInstaller** build script untuk bikin executable single-file.

### Belum (rencana PR lanjutan)
- AI upscaling backends (Real-ESRGAN / Waifu2x / Anime4K / GFPGAN) — slot
  registry sudah disiapkan di `engine/ai/registry.py`, tinggal di-plug-in.
- RIFE / DAIN frame interpolation, AI denoise / sharpen.
- RTMP live streaming, OBS virtual cam, YouTube/Twitch/TikTok integrations.
- Cloud render, license/subscription, online template marketplace.
- AI auto-shorts cutter, AI beat sync, AI extend video/music.

---

## Menjalankan dari source

```bash
cd desktop
python -m venv .venv
source .venv/bin/activate            # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python run.py
```

`ffmpeg` dan `ffprobe` harus tersedia di `PATH`. Di Ubuntu:

```bash
sudo apt install -y ffmpeg
```

Di Windows / macOS: install dari https://ffmpeg.org/download.html dan pastikan
ada di PATH.

### Setup variant (opsional)

```bash
pip install -r requirements.txt
pip install -e ".[audio,ai,dev]"     # editable + librosa/pydub + onnxruntime + pytest/ruff
```

## Build executable

```bash
pip install pyinstaller
python scripts/build_exe.py
# Output: dist/VideoLoopStudio (atau VideoLoopStudio.exe di Windows)
```

## Test

```bash
pip install pytest
PYTHONPATH=src pytest -q
```

Test mencakup planner loop, audio crossfade, visualizer rendering, queue
manager, dan project save/load.

---

## Arsitektur

```
desktop/
  run.py                            # entry point (tanpa install)
  pyproject.toml                    # packaging
  requirements.txt
  scripts/
    build_exe.py                    # PyInstaller helper
  src/video_loop_studio/
    app.py                          # bootstrap QApplication
    core/
      config.py                     # JSON settings, recent projects
      dependencies.py               # ffmpeg / cv2 / librosa detection
      hardware.py                   # CPU/RAM/GPU monitor
      logger.py                     # rotating log handler
      project.py                    # .vlsproj save/load
      queue.py                      # threaded render queue
    engine/
      ai/registry.py                # plug-in points for AI backends
      audio/                        # reader, crossfade, fades, effects, beat
      export/                       # FFmpeg pipe, GPU encoder probe, presets
      loop/                         # frame matching, motion blend, planner
      video/                        # ffprobe metadata, OpenCV frame reader
      visualizer/spectrum.py        # spectrum/bar/circle/wave renderers
    ui/
      theme.py                      # dark glassmorphism stylesheet
      main_window.py                # side nav + stacked pages
      pages/                        # Dashboard / Video / Audio / Visualizer /
                                    # Export / Queue / Settings
      widgets/                      # Card / DropZone / VideoPreview / Waveform
    utils/
      cache.py paths.py             # cross-platform app dirs + cache
  tests/
    test_seamless_loop.py
    test_audio.py
    test_visualizer.py
    test_project.py
    test_queue.py
    test_imports.py
```

## Workflow

1. **Video Editor** — drop klip (MP4/MKV/MOV/WEBM/AVI/GIF), pilih loop mode,
   set durasi target, klik **Generate seamless plan**. Worker thread sampling
   thumbnail dari klip, mencari pasangan frame terbaik via pixel similarity,
   dan membuat `LoopPlan` (daftar `FrameOp` dengan primary/secondary/alpha).
2. **Audio Editor** — drop audio, atur fade, crossfade loop, normalisasi.
   Optional: deteksi BPM untuk sinkronisasi visualizer.
3. **Visualizer** — pilih style + accent color, preview live.
4. **Export** — pilih preset (TikTok / YouTube / Shorts / Wallpaper / dll),
   pilih encoder (auto akan pilih hardware kalau ada), pilih output file,
   submit ke queue.
5. **Queue** — pantau progress per job, cancel kalau perlu.

---

## Lisensi

MIT (sama dengan repo induk).
