import { useState } from "react";
import { Plus, Trash2, Sparkles, Loader2 } from "lucide-react";
import { useProjectStore } from "../../store/useProjectStore";
import { Slider, ColorField, Field, Toggle, FontPicker } from "../ui";
import { FONT_LIST } from "../../data/fonts";
import { generateLyrics, GROQ_MODELS } from "../../lib/groq";
import { useAudio } from "../../hooks/AudioEngineContext";
import type { LyricStyle, LyricAnimation } from "../../types";

export function LyricsMenu() {
  const lyrics = useProjectStore((s) => s.lyrics);
  const setLyrics = useProjectStore((s) => s.setLyrics);
  const tracks = useProjectStore((s) => s.tracks);
  const activeTrackId = useProjectStore((s) => s.activeTrackId);
  const audio = useAudio();

  const [prompt, setPrompt] = useState("");
  const [loading, setLoading] = useState(false);
  const [err, setErr] = useState<string | null>(null);

  const activeTrack = tracks.find((t) => t.id === activeTrackId);
  const duration = activeTrack?.duration || audio.duration || 60;

  const activeKey = lyrics.apiKeys.find((k) => k.id === lyrics.activeKeyId);

  const handleGenerate = async () => {
    setErr(null);
    if (!activeKey?.key) {
      setErr("Pilih atau tambah API key Groq terlebih dahulu.");
      return;
    }
    if (!prompt.trim()) {
      setErr("Tulis deskripsi/tema lirik dulu.");
      return;
    }
    setLoading(true);
    try {
      const { lines } = await generateLyrics({
        apiKey: activeKey.key,
        model: lyrics.model,
        prompt,
        durationSec: duration,
      });
      setLyrics({ lines });
    } catch (e: any) {
      setErr(e?.message ?? String(e));
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-3">
      <div>
        <div className="flex items-center justify-between mb-1">
          <div className="section-title !mb-0">Groq API Keys</div>
          <button
            className="btn btn-primary"
            onClick={() => {
              const k = {
                id: crypto.randomUUID(),
                label: `Key ${lyrics.apiKeys.length + 1}`,
                key: "",
              };
              setLyrics({
                apiKeys: [...lyrics.apiKeys, k],
                activeKeyId: lyrics.activeKeyId ?? k.id,
              });
            }}
          >
            <Plus size={12} /> Add
          </button>
        </div>
        <div className="space-y-1.5">
          {lyrics.apiKeys.map((k) => (
            <div
              key={k.id}
              className={`card !p-2 ${
                lyrics.activeKeyId === k.id ? "!border-accent" : ""
              }`}
            >
              <div className="flex items-center gap-2 mb-1.5">
                <input
                  type="radio"
                  checked={lyrics.activeKeyId === k.id}
                  onChange={() => setLyrics({ activeKeyId: k.id })}
                />
                <input
                  type="text"
                  value={k.label}
                  onChange={(e) =>
                    setLyrics({
                      apiKeys: lyrics.apiKeys.map((kk) =>
                        kk.id === k.id ? { ...kk, label: e.target.value } : kk
                      ),
                    })
                  }
                  className="flex-1"
                  placeholder="Label"
                />
                <button
                  onClick={() =>
                    setLyrics({
                      apiKeys: lyrics.apiKeys.filter((kk) => kk.id !== k.id),
                      activeKeyId:
                        lyrics.activeKeyId === k.id
                          ? lyrics.apiKeys.filter((kk) => kk.id !== k.id)[0]?.id ?? null
                          : lyrics.activeKeyId,
                    })
                  }
                  className="btn btn-danger !p-1.5"
                >
                  <Trash2 size={12} />
                </button>
              </div>
              <input
                type="password"
                value={k.key}
                onChange={(e) =>
                  setLyrics({
                    apiKeys: lyrics.apiKeys.map((kk) =>
                      kk.id === k.id ? { ...kk, key: e.target.value } : kk
                    ),
                  })
                }
                placeholder="gsk_xxxxx..."
                className="w-full"
              />
            </div>
          ))}
          {lyrics.apiKeys.length === 0 && (
            <div className="card text-center text-xs text-muted py-3">
              Tambah Groq API Key untuk generate lirik.
              <br />
              Dapatkan di{" "}
              <a
                href="https://console.groq.com/keys"
                target="_blank"
                rel="noreferrer"
                className="text-[color:#22d3ee] underline"
              >
                console.groq.com
              </a>
            </div>
          )}
        </div>
      </div>

      <Field label="Model Groq">
        <select
          value={lyrics.model}
          onChange={(e) => setLyrics({ model: e.target.value })}
          className="w-full"
        >
          {GROQ_MODELS.map((m) => (
            <option key={m.id} value={m.id}>
              {m.label}
            </option>
          ))}
        </select>
      </Field>

      <Field label="Tema / Deskripsi Lirik">
        <textarea
          rows={3}
          value={prompt}
          onChange={(e) => setPrompt(e.target.value)}
          placeholder="Contoh: lagu pop tentang rindu di malam hari, suasana romantis dan hangat"
          className="w-full"
        />
      </Field>
      <button
        className="btn btn-primary w-full !justify-center"
        onClick={handleGenerate}
        disabled={loading}
      >
        {loading ? (
          <Loader2 size={14} className="animate-spin" />
        ) : (
          <Sparkles size={14} />
        )}
        {loading ? "Membuat lirik..." : "Generate Lirik dengan Groq"}
      </button>
      {err && (
        <div className="card !border-red-700 !bg-[#2a1518] text-xs text-red-300">
          {err}
        </div>
      )}

      {lyrics.lines.length > 0 && (
        <details className="card !p-2">
          <summary className="text-xs font-medium cursor-pointer">
            Lirik ({lyrics.lines.length} baris)
          </summary>
          <div className="mt-2 space-y-1 max-h-64 overflow-y-auto">
            {lyrics.lines.map((l, i) => (
              <div key={i} className="text-[11px] grid grid-cols-[60px_1fr_24px] gap-1.5 items-center">
                <span className="text-muted tabular-nums">
                  {l.start.toFixed(1)}s
                </span>
                <input
                  type="text"
                  value={l.text}
                  onChange={(e) =>
                    setLyrics({
                      lines: lyrics.lines.map((x, idx) =>
                        idx === i ? { ...x, text: e.target.value } : x
                      ),
                    })
                  }
                  className="w-full"
                />
                <button
                  onClick={() =>
                    setLyrics({
                      lines: lyrics.lines.filter((_, idx) => idx !== i),
                    })
                  }
                  className="btn btn-danger !p-1"
                >
                  <Trash2 size={10} />
                </button>
              </div>
            ))}
          </div>
          <button
            className="btn w-full mt-2 !justify-center"
            onClick={() => setLyrics({ lines: [] })}
          >
            Hapus Semua Lirik
          </button>
        </details>
      )}

      <div className="section-title !mt-4">Styling</div>

      <FontPicker
        family={lyrics.fontFamily}
        size={lyrics.fontSize}
        weight={lyrics.fontWeight}
        italic={lyrics.italic}
        onFamily={(v) => setLyrics({ fontFamily: v })}
        onSize={(v) => setLyrics({ fontSize: v })}
        onWeight={(v) => setLyrics({ fontWeight: v })}
        onItalic={(v) => setLyrics({ italic: v })}
        fonts={FONT_LIST}
      />

      <Field label="Style Lirik">
        <select
          value={lyrics.style}
          onChange={(e) =>
            setLyrics({ style: e.target.value as LyricStyle })
          }
          className="w-full"
        >
          <option value="karaoke">Karaoke (highlight progresif)</option>
          <option value="highlight">Highlight</option>
          <option value="typewriter">Typewriter</option>
          <option value="fade">Fade Standar</option>
          <option value="scale">Scale</option>
          <option value="slide">Slide</option>
        </select>
      </Field>

      <Field label="Animasi Masuk">
        <select
          value={lyrics.animation}
          onChange={(e) =>
            setLyrics({ animation: e.target.value as LyricAnimation })
          }
          className="w-full"
        >
          <option value="none">Tidak ada</option>
          <option value="fade">Fade</option>
          <option value="slide-up">Slide Up</option>
          <option value="slide-left">Slide Left</option>
          <option value="zoom">Zoom</option>
          <option value="bounce">Bounce</option>
        </select>
      </Field>

      <Field label="Align">
        <div className="grid grid-cols-3 gap-1">
          {(["left", "center", "right"] as const).map((a) => (
            <button
              key={a}
              onClick={() => setLyrics({ align: a })}
              className={`btn !justify-center ${
                lyrics.align === a ? "!border-accent !bg-panel-3" : ""
              }`}
            >
              {a}
            </button>
          ))}
        </div>
      </Field>

      <ColorField
        label="Warna Teks"
        value={lyrics.color}
        onChange={(v) => setLyrics({ color: v })}
      />
      {(lyrics.style === "karaoke" || lyrics.style === "highlight") && (
        <ColorField
          label="Warna Highlight"
          value={lyrics.highlightColor}
          onChange={(v) => setLyrics({ highlightColor: v })}
        />
      )}
      <Slider
        label="Stroke Width"
        value={lyrics.strokeWidth}
        min={0}
        max={10}
        step={0.5}
        onChange={(v) => setLyrics({ strokeWidth: v })}
      />
      {lyrics.strokeWidth > 0 && (
        <ColorField
          label="Stroke Color"
          value={lyrics.strokeColor}
          onChange={(v) => setLyrics({ strokeColor: v })}
        />
      )}
      <Toggle
        label="Shadow"
        value={lyrics.shadow}
        onChange={(v) => setLyrics({ shadow: v })}
      />
      <Toggle
        label="Background Box"
        value={lyrics.background}
        onChange={(v) => setLyrics({ background: v })}
      />
    </div>
  );
}
