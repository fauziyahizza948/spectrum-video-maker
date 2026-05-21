import { useRef } from "react";
import { Plus, Music, Trash2 } from "lucide-react";
import { useProjectStore } from "../../store/useProjectStore";
import type { AspectRatio } from "../../types";

const ASPECT_RATIOS: { label: string; value: AspectRatio; desc: string }[] = [
  { label: "16:9", value: "16:9", desc: "Landscape · YouTube" },
  { label: "9:16", value: "9:16", desc: "Portrait · Reels/TikTok" },
  { label: "1:1", value: "1:1", desc: "Square · IG Post" },
  { label: "4:5", value: "4:5", desc: "IG Vertical" },
  { label: "21:9", value: "21:9", desc: "Cinematic" },
  { label: "4:3", value: "4:3", desc: "Classic" },
];

export function AudioMenu() {
  const tracks = useProjectStore((s) => s.tracks);
  const addTrack = useProjectStore((s) => s.addTrack);
  const removeTrack = useProjectStore((s) => s.removeTrack);
  const activeTrackId = useProjectStore((s) => s.activeTrackId);
  const setActiveTrack = useProjectStore((s) => s.setActiveTrack);
  const aspectRatio = useProjectStore((s) => s.aspectRatio);
  const setAspectRatio = useProjectStore((s) => s.setAspectRatio);
  const inputRef = useRef<HTMLInputElement | null>(null);

  const handleFiles = async (files: FileList | null) => {
    if (!files) return;
    for (const f of Array.from(files)) {
      const url = URL.createObjectURL(f);
      const audio = new Audio(url);
      await new Promise<void>((res) => {
        audio.addEventListener("loadedmetadata", () => res(), { once: true });
        audio.addEventListener("error", () => res(), { once: true });
      });
      addTrack({
        id: crypto.randomUUID(),
        name: f.name.replace(/\.[^.]+$/, ""),
        url,
        file: f,
        duration: audio.duration || 0,
      });
    }
  };

  return (
    <div className="space-y-4">
      <div>
        <div className="section-title">Aspect Ratio</div>
        <div className="grid grid-cols-2 gap-2">
          {ASPECT_RATIOS.map((a) => (
            <button
              key={a.value}
              onClick={() => setAspectRatio(a.value)}
              className={`card text-left transition-colors ${
                aspectRatio === a.value
                  ? "!border-accent !bg-panel-3"
                  : ""
              }`}
            >
              <div className="text-sm font-semibold">{a.label}</div>
              <div className="text-[10px] text-muted">{a.desc}</div>
            </button>
          ))}
        </div>
      </div>

      <div>
        <div className="flex items-center justify-between mb-2">
          <div className="section-title !mb-0">Audio / Musik</div>
          <button className="btn btn-primary" onClick={() => inputRef.current?.click()}>
            <Plus size={14} /> Add
          </button>
        </div>
        <input
          ref={inputRef}
          type="file"
          accept="audio/*"
          multiple
          hidden
          onChange={(e) => handleFiles(e.target.files)}
        />
        {tracks.length === 0 && (
          <div className="card text-center text-xs text-muted py-6">
            <Music size={20} className="mx-auto mb-2 opacity-50" />
            Klik <b>+ Add</b> untuk menambah audio.
            <br />Bisa pilih lebih dari 1 file.
          </div>
        )}
        <div className="space-y-1.5">
          {tracks.map((t) => (
            <div
              key={t.id}
              className={`card !p-2 flex items-center gap-2 ${
                activeTrackId === t.id ? "!border-accent" : ""
              }`}
            >
              <button
                className="flex-1 text-left"
                onClick={() => setActiveTrack(t.id)}
              >
                <div className="text-xs font-medium truncate">{t.name}</div>
                <div className="text-[10px] text-muted">
                  {Math.floor(t.duration / 60)}:
                  {Math.floor(t.duration % 60).toString().padStart(2, "0")}
                </div>
              </button>
              <button
                className="btn btn-danger !p-1.5"
                onClick={() => removeTrack(t.id)}
                aria-label="Hapus"
              >
                <Trash2 size={12} />
              </button>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
