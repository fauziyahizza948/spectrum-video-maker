import { useMemo, useState } from "react";
import { Plus, Trash2, Sparkles } from "lucide-react";
import { useProjectStore } from "../../store/useProjectStore";
import { EFFECT_PRESETS, EFFECT_GENRES } from "../../data/effects";
import { Slider, ColorField, Toggle } from "../ui";
import type { EffectGenre } from "../../types";

export function EffectsMenu() {
  const effects = useProjectStore((s) => s.effects);
  const addEffect = useProjectStore((s) => s.addEffect);
  const removeEffect = useProjectStore((s) => s.removeEffect);
  const updateEffect = useProjectStore((s) => s.updateEffect);
  const [genre, setGenre] = useState<EffectGenre>("Cuaca");

  const presets = useMemo(
    () => EFFECT_PRESETS.filter((p) => p.genre === genre),
    [genre]
  );

  return (
    <div className="space-y-3">
      <div>
        <div className="section-title">Group / Genre</div>
        <div className="flex gap-1 flex-wrap">
          {EFFECT_GENRES.map((g) => (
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
        <div className="section-title">Preset Efek</div>
        <div className="grid grid-cols-2 gap-2">
          {presets.map((p) => (
            <button
              key={p.type}
              onClick={() =>
                addEffect({
                  id: crypto.randomUUID(),
                  type: p.type,
                  name: p.name,
                  genre: p.genre,
                  intensity: p.defaults.intensity,
                  speed: p.defaults.speed,
                  color: p.defaults.color,
                  opacity: p.defaults.opacity,
                  visible: true,
                })
              }
              className="card text-left transition hover:!border-accent"
            >
              <div className="text-xs font-medium flex items-center gap-1">
                <Plus size={10} /> {p.name}
              </div>
              <div className="text-[10px] text-muted">{p.type}</div>
            </button>
          ))}
        </div>
      </div>
      <div>
        <div className="section-title">Efek Aktif ({effects.length})</div>
        {effects.length === 0 && (
          <div className="card text-center text-xs text-muted py-4">
            <Sparkles size={18} className="mx-auto mb-1 opacity-50" />
            Klik preset di atas untuk menambah efek.
          </div>
        )}
        <div className="space-y-2">
          {effects.map((e) => (
            <details key={e.id} className="card !p-2" open>
              <summary className="flex items-center gap-2 cursor-pointer">
                <div className="flex-1 truncate text-xs font-medium">
                  {e.name} <span className="text-muted">· {e.genre}</span>
                </div>
                <button
                  onClick={(ev) => {
                    ev.preventDefault();
                    removeEffect(e.id);
                  }}
                  className="btn btn-danger !p-1.5"
                >
                  <Trash2 size={12} />
                </button>
              </summary>
              <div className="space-y-2 mt-2">
                <Toggle
                  label="Tampilkan"
                  value={e.visible}
                  onChange={(v) => updateEffect(e.id, { visible: v })}
                />
                <Slider
                  label="Intensity"
                  value={e.intensity}
                  min={0}
                  max={1.5}
                  step={0.01}
                  onChange={(v) => updateEffect(e.id, { intensity: v })}
                />
                <Slider
                  label="Speed"
                  value={e.speed}
                  min={0.1}
                  max={3}
                  step={0.01}
                  onChange={(v) => updateEffect(e.id, { speed: v })}
                />
                <Slider
                  label="Opacity"
                  value={e.opacity}
                  min={0}
                  max={1}
                  step={0.01}
                  onChange={(v) => updateEffect(e.id, { opacity: v })}
                />
                <ColorField
                  label="Warna"
                  value={e.color}
                  onChange={(v) => updateEffect(e.id, { color: v })}
                />
              </div>
            </details>
          ))}
        </div>
      </div>
    </div>
  );
}
