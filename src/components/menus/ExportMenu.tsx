import { useState } from "react";
import { Download, Loader2 } from "lucide-react";
import { useProjectStore } from "../../store/useProjectStore";
import { Field } from "../ui";
import { useAudio } from "../../hooks/AudioEngineContext";
import {
  downloadBlob,
  pickSupportedMimeType,
  recordCanvas,
} from "../../lib/export";

const RESOLUTIONS: { label: string; w: number; h: number }[] = [
  { label: "1080p (1920×1080)", w: 1920, h: 1080 },
  { label: "720p (1280×720)", w: 1280, h: 720 },
  { label: "Portrait 1080×1920", w: 1080, h: 1920 },
  { label: "Square 1080×1080", w: 1080, h: 1080 },
  { label: "4K UHD (3840×2160)", w: 3840, h: 2160 },
  { label: "Custom", w: 0, h: 0 },
];

export function ExportMenu() {
  const cfg = useProjectStore((s) => s.exportCfg);
  const setCfg = useProjectStore((s) => s.setExportCfg);
  const audio = useAudio();
  const [recording, setRecording] = useState(false);
  const [progress, setProgress] = useState(0);
  const [msg, setMsg] = useState<string | null>(null);

  const currentRes =
    RESOLUTIONS.find((r) => r.w === cfg.width && r.h === cfg.height)?.label ??
    "Custom";

  const exportVideo = async () => {
    setMsg(null);
    const canvas = document.querySelector(
      "canvas"
    ) as HTMLCanvasElement | null;
    if (!canvas) {
      setMsg("Canvas tidak ditemukan.");
      return;
    }
    if (!audio.audio || !audio.destination) {
      setMsg("Audio belum di-load. Tambah audio dulu lalu klik play 1x untuk inisialisasi.");
      return;
    }
    const duration = audio.duration;
    if (!isFinite(duration) || duration <= 0) {
      setMsg("Durasi audio tidak diketahui.");
      return;
    }
    const mime = pickSupportedMimeType(cfg.format);
    if (!mime) {
      setMsg("Format tidak didukung browser.");
      return;
    }

    setRecording(true);
    setProgress(0);

    // restart audio from 0
    audio.seek(0);
    audio.play();

    const ctrl = recordCanvas({
      canvas,
      audioStream: audio.destination.stream,
      fps: cfg.fps,
      bitsPerSecond: cfg.bitrateMbps * 1_000_000,
      mimeType: mime,
      filename: cfg.filename,
      durationMs: duration * 1000 + 200,
      onProgress: setProgress,
    });
    try {
      const blob = await ctrl.promise;
      const ext = mime.includes("mp4") ? "mp4" : "webm";
      downloadBlob(blob, `${cfg.filename}.${ext}`);
      setMsg("Export selesai. Cek file yang ter-download.");
    } catch (e: any) {
      setMsg("Export gagal: " + (e?.message ?? String(e)));
    } finally {
      setRecording(false);
      audio.pause();
    }
  };

  return (
    <div className="space-y-3">
      <Field label="Filename">
        <input
          type="text"
          value={cfg.filename}
          onChange={(e) => setCfg({ filename: e.target.value })}
          className="w-full"
        />
      </Field>
      <Field label="Resolusi">
        <select
          value={currentRes}
          onChange={(e) => {
            const r = RESOLUTIONS.find((x) => x.label === e.target.value);
            if (r && r.w > 0) setCfg({ width: r.w, height: r.h });
          }}
          className="w-full"
        >
          {RESOLUTIONS.map((r) => (
            <option key={r.label} value={r.label}>
              {r.label}
            </option>
          ))}
        </select>
      </Field>
      <div className="grid grid-cols-2 gap-2">
        <Field label="Width">
          <input
            type="number"
            value={cfg.width}
            onChange={(e) =>
              setCfg({ width: Math.max(64, parseInt(e.target.value) || 0) })
            }
            className="w-full"
          />
        </Field>
        <Field label="Height">
          <input
            type="number"
            value={cfg.height}
            onChange={(e) =>
              setCfg({ height: Math.max(64, parseInt(e.target.value) || 0) })
            }
            className="w-full"
          />
        </Field>
      </div>
      <div className="grid grid-cols-2 gap-2">
        <Field label="FPS">
          <select
            value={cfg.fps}
            onChange={(e) => setCfg({ fps: parseInt(e.target.value) as 24 | 30 | 60 })}
            className="w-full"
          >
            <option value={24}>24</option>
            <option value={30}>30</option>
            <option value={60}>60</option>
          </select>
        </Field>
        <Field label="Bitrate (Mbps)">
          <input
            type="number"
            value={cfg.bitrateMbps}
            min={1}
            max={60}
            onChange={(e) =>
              setCfg({ bitrateMbps: Math.max(1, parseInt(e.target.value) || 1) })
            }
            className="w-full"
          />
        </Field>
      </div>
      <Field label="Format">
        <div className="grid grid-cols-2 gap-2">
          {(["webm", "mp4"] as const).map((f) => (
            <button
              key={f}
              onClick={() => setCfg({ format: f })}
              className={`btn !justify-center ${
                cfg.format === f ? "!border-accent !bg-panel-3" : ""
              }`}
            >
              {f.toUpperCase()}
            </button>
          ))}
        </div>
      </Field>
      <p className="text-[11px] text-muted">
        Export pakai MediaRecorder API: video direkam real-time dari canvas
        dengan audio. Jangan ubah tab/fokus saat proses berjalan supaya frame
        tidak skip.
      </p>
      <button
        disabled={recording}
        onClick={exportVideo}
        className="btn btn-primary w-full !justify-center"
      >
        {recording ? (
          <>
            <Loader2 size={14} className="animate-spin" />
            Merekam... {Math.round(progress * 100)}%
          </>
        ) : (
          <>
            <Download size={14} /> Export Video
          </>
        )}
      </button>
      {msg && (
        <div className="card text-xs text-muted text-center">{msg}</div>
      )}
    </div>
  );
}
