# Spectrum Video Maker

Aplikasi web untuk membuat video musik dengan **spectrum visualizer**, **animasi lirik**, **efek partikel**, dan **multi-layer compositing** — semua berjalan langsung di browser.

![Tech](https://img.shields.io/badge/React-19-61dafb) ![Tech](https://img.shields.io/badge/TypeScript-5-3178c6) ![Tech](https://img.shields.io/badge/Vite-8-646cff) ![Tech](https://img.shields.io/badge/Tailwind-3-38bdf8)

## Fitur

### 3-panel layout

- **Panel kiri** — Layer manager (drag urutan rendering).
- **Panel tengah** — Preview canvas, semua elemen (gambar, teks, lirik, visualizer) dapat di-drag untuk reposition. Output canvas presisi mengikuti aspect ratio.
- **Panel kanan** — Icon menu yang membuka panel settingan kontekstual.

### Menu

| Menu | Isi |
|------|-----|
| **Audio** | Aspect ratio + upload multi-audio (drag & drop file) |
| **Image** | Tambah multi-image dengan shape (square/rounded/circle), rotasi diam/kiri/kanan + kecepatan, transparan, beat-zoom (zoom sesuai bass), border |
| **Visualizer** | 25+ preset spectrum dikelompokkan per genre (Classic, Modern, EDM, HipHop, Rock, Pop, Jazz, Lo-Fi, Acoustic, Cinematic, Indonesia, World, Retro) |
| **Background** | Upload multi gambar/video, crossfade transition halus, blur, brightness, saturation |
| **Effects** | 20+ efek partikel per genre (Cuaca, Alam, Cahaya, Partikel, Magis, Romantis, Pesta, Sinematik) — hujan, salju, asap, kunang-kunang, dll |
| **Text** | Multi text layer, 18+ font, weight, italic, stroke, shadow |
| **Lyrics** | Groq AI integration (multi API key), pilih model (default: `llama-3.3-70b-versatile`), generate lirik dengan timing dari prompt. 6 style + 6 animasi |
| **Export** | Resolusi (720p / 1080p / 4K / portrait / custom), FPS (24/30/60), bitrate, format WebM/MP4 |

### Engine

- **Web Audio API** + **AnalyserNode** untuk real-time FFT.
- **Canvas 2D** untuk semua rendering (bars, circular bars, wave, ring, spiral, tunnel, petals, dll).
- **MediaRecorder API** untuk export video dengan audio yang ter-sync.
- **Zustand** untuk state management.

## Cara pakai

```bash
npm install
npm run dev
```

Buka [http://localhost:5173](http://localhost:5173).

### Workflow

1. **Audio** → tambah audio file (bisa lebih dari 1), pilih aspect ratio.
2. **Background** → upload gambar/video untuk background. Multi-upload otomatis crossfade.
3. **Visualizer** → pilih genre lalu pilih preset spectrum. Tweak warna/sensitivity.
4. **Image** → tambah logo/foto, setting per gambar (shape, rotasi, beat zoom).
5. **Effects** → pilih genre efek, klik preset untuk menambahkannya.
6. **Text** → tambah teks judul/credit dengan font kustom.
7. **Lyrics** → masukkan Groq API key (dapat di [console.groq.com](https://console.groq.com/keys)), tulis tema lirik, klik **Generate**. Hasil otomatis muncul di preview.
8. **Export** → set resolusi & format, klik Export. Video direkam real-time, otomatis ter-download.

### Drag & resize

- Klik elemen di preview untuk seleksi → muncul dashed border.
- Drag untuk pindah posisi.
- Untuk gambar, tarik handle pojok kanan-bawah untuk resize.
- Drag handle visualizer mengatur posisi/ukuran area spectrum.

## Build

```bash
npm run build       # Production build
npm run lint        # ESLint
npm run preview     # Preview production build
```

## Lisensi

MIT
