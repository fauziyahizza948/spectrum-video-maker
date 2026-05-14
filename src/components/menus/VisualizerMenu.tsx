import { useMemo, useState } from "react";
import { useProjectStore } from "../../store/useProjectStore";
import { VISUALIZER_PRESETS } from "../../data/visualizers";
import type { VisualizerGenre } from "../../types";
import { Slider, ColorField, Toggle } from "../ui";

const GENRES: VisualizerGenre[] = [
  "Classic",
  "Modern",
  "EDM",
  "HipHop",
  "Rock",
  "Pop",
  "Jazz",
  "Lo-Fi",
  "Acoustic",
  "Cinematic",
  "Indonesia",
  "World",
  "Retro",
];

export function VisualizerMenu() {
  const visualizer = useProjectStore((s) => s.visualizer);
  const setVisualizer = useProjectStore((s) => s.setVisualizer);
  const enabled = useProjectStore((s) => s.visualizerEnabled);
  const setEnabled = useProjectStore((s) => s.setVisualizerEnabled);
  const [genre, setGenre] = useState<VisualizerGenre>("Modern");

  const presets = useMemo(
    () => VISUALIZER_PRESETS.filter((p) => p.genre === genre),
    [genre]
  );

  return (
    <div className="space-y-3">
      <Toggle label="Tampilkan Visualizer" value={enabled} onChange={setEnabled} />
      <div>
        <div className="section-title">Genre</div>
        <div className="flex gap-1 flex-wrap">
          {GENRES.map((g) => (
            <button
              key={g}
              onClick={() => setGenre(g)}
              className={`btn !py-1 !px-2 !text-[11px] ${
                genre === g ? "!border-accent !bg-panel-3 !text-white" : ""
              }`}
            >
              {g}
            </button>
          ))}
        </div>
      </div>
      <div>
        <div className="section-title">Preset Spectrum</div>
        <div className="grid grid-cols-2 gap-2">
          {presets.map((p) => (
            <button
              key={p.id}
              onClick={() => setVisualizer({ ...p.defaults })}
              className={`card text-left transition ${
                visualizer.type === p.type ? "!border-accent" : ""
              }`}
            >
              <div className="text-xs font-medium">{p.name}</div>
              <div className="text-[10px] text-muted">{p.type}</div>
            </button>
          ))}
          {presets.length === 0 && (
            <div className="card col-span-2 text-xs text-muted text-center py-3">
              Belum ada preset untuk genre ini.
            </div>
          )}
        </div>
      </div>
      <div className="card space-y-2.5">
        <div className="section-title !mb-1">Custom Settings</div>
        <ColorField
          label="Warna 1"
          value={visualizer.color1}
          onChange={(v) => setVisualizer({ color1: v })}
        />
        <ColorField
          label="Warna 2"
          value={visualizer.color2}
          onChange={(v) => setVisualizer({ color2: v })}
        />
        <Slider
          label="Jumlah Bar"
          value={visualizer.barCount}
          min={8}
          max={360}
          step={1}
          onChange={(v) => setVisualizer({ barCount: Math.round(v) })}
        />
        <Slider
          label="Sensitivity"
          value={visualizer.sensitivity}
          min={0.2}
          max={3}
          step={0.01}
          onChange={(v) => setVisualizer({ sensitivity: v })}
        />
        <Slider
          label="Line Width"
          value={visualizer.lineWidth}
          min={1}
          max={40}
          step={1}
          onChange={(v) => setVisualizer({ lineWidth: v })}
          suffix="px"
        />
        <Slider
          label="Glow"
          value={visualizer.glow}
          min={0}
          max={40}
          step={1}
          onChange={(v) => setVisualizer({ glow: v })}
        />
        <Slider
          label="Opacity"
          value={visualizer.opacity}
          min={0}
          max={1}
          step={0.01}
          onChange={(v) => setVisualizer({ opacity: v })}
        />
        <Slider
          label="Width (preview)"
          value={visualizer.width}
          min={0.1}
          max={1}
          step={0.01}
          onChange={(v) => setVisualizer({ width: v })}
        />
        <Slider
          label="Height (preview)"
          value={visualizer.height}
          min={0.05}
          max={1}
          step={0.01}
          onChange={(v) => setVisualizer({ height: v })}
        />
      </div>
    </div>
  );
}
