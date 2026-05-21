import { useRef } from "react";
import { Plus, Trash2, Image as ImageIcon } from "lucide-react";
import { useProjectStore } from "../../store/useProjectStore";
import { Slider } from "../ui";

export function BackgroundMenu() {
  const bg = useProjectStore((s) => s.background);
  const setBg = useProjectStore((s) => s.setBackground);
  const inputRef = useRef<HTMLInputElement | null>(null);

  const handleFiles = async (files: FileList | null) => {
    if (!files) return;
    const additions = [] as typeof bg.media;
    for (const f of Array.from(files)) {
      const url = URL.createObjectURL(f);
      const isVideo = f.type.startsWith("video/");
      additions.push({
        id: crypto.randomUUID(),
        name: f.name,
        src: url,
        type: isVideo ? "video" : "image",
        durationOnScreen: isVideo ? 8 : 4,
      });
    }
    setBg({ media: [...bg.media, ...additions] });
  };

  return (
    <div className="space-y-3">
      <div className="flex items-center justify-between">
        <div className="section-title !mb-0">Background</div>
        <button className="btn btn-primary" onClick={() => inputRef.current?.click()}>
          <Plus size={14} /> Add
        </button>
      </div>
      <input
        ref={inputRef}
        type="file"
        accept="image/*,video/*"
        multiple
        hidden
        onChange={(e) => handleFiles(e.target.files)}
      />
      <p className="text-[11px] text-muted">
        Upload banyak gambar/video. Saat berpindah, transisi mengikuti durasi
        bawah dengan crossfade halus.
      </p>
      {bg.media.length === 0 && (
        <div className="card text-center text-xs text-muted py-6">
          <ImageIcon size={20} className="mx-auto mb-2 opacity-50" />
          Belum ada media. Klik <b>+ Add</b> untuk upload.
        </div>
      )}
      <div className="space-y-1.5">
        {bg.media.map((m, idx) => (
          <div key={m.id} className="card !p-2 flex items-center gap-2">
            {m.type === "image" ? (
              <img
                src={m.src}
                alt=""
                style={{
                  width: 36,
                  height: 36,
                  objectFit: "cover",
                  borderRadius: 4,
                }}
              />
            ) : (
              <div
                style={{
                  width: 36,
                  height: 36,
                  borderRadius: 4,
                  background: "#0a0c10",
                  fontSize: 10,
                  display: "grid",
                  placeItems: "center",
                  color: "#22d3ee",
                }}
              >
                VIDEO
              </div>
            )}
            <div className="flex-1 min-w-0">
              <div className="text-xs truncate font-medium">{m.name}</div>
              <div className="text-[10px] text-muted">
                {m.type} · slot {idx + 1}
              </div>
              <div className="mt-1">
                <Slider
                  label="Durasi tampil (s)"
                  value={m.durationOnScreen}
                  min={1}
                  max={30}
                  step={0.5}
                  onChange={(v) =>
                    setBg({
                      media: bg.media.map((x, i) =>
                        i === idx ? { ...x, durationOnScreen: v } : x
                      ),
                    })
                  }
                />
              </div>
            </div>
            <button
              className="btn btn-danger !p-1.5"
              onClick={() =>
                setBg({ media: bg.media.filter((_, i) => i !== idx) })
              }
            >
              <Trash2 size={12} />
            </button>
          </div>
        ))}
      </div>
      <div className="card space-y-2.5">
        <Slider
          label="Blur"
          value={bg.blur}
          min={0}
          max={40}
          step={1}
          onChange={(v) => setBg({ blur: v })}
          suffix="px"
        />
        <Slider
          label="Durasi Transisi"
          value={bg.transitionDurationSec}
          min={0.1}
          max={4}
          step={0.1}
          onChange={(v) => setBg({ transitionDurationSec: v })}
          suffix="s"
        />
        <Slider
          label="Brightness"
          value={bg.brightness}
          min={0.2}
          max={1.6}
          step={0.01}
          onChange={(v) => setBg({ brightness: v })}
        />
        <Slider
          label="Saturation"
          value={bg.saturation}
          min={0}
          max={2}
          step={0.01}
          onChange={(v) => setBg({ saturation: v })}
        />
      </div>
    </div>
  );
}
