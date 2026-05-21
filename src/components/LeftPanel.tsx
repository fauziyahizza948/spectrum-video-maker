import {
  Image as ImageIcon,
  AudioLines,
  Mountain,
  Sparkles,
  Type,
  Mic2,
  ChevronUp,
  ChevronDown,
  Layers,
} from "lucide-react";
import { useProjectStore } from "../store/useProjectStore";
import type { LayerKind } from "../types";
import type { ReactNode } from "react";

const ICONS: Record<LayerKind, ReactNode> = {
  background: <Mountain size={14} />,
  visualizer: <AudioLines size={14} />,
  image: <ImageIcon size={14} />,
  effect: <Sparkles size={14} />,
  text: <Type size={14} />,
  lyrics: <Mic2 size={14} />,
};

export function LeftPanel() {
  const layerOrder = useProjectStore((s) => s.layerOrder);
  const reorder = useProjectStore((s) => s.reorderLayer);
  const selected = useProjectStore((s) => s.selectedLayerId);
  const setSelected = useProjectStore((s) => s.setSelectedLayerId);

  return (
    <div className="w-[220px] bg-panel border-r border-border flex flex-col">
      <div className="px-4 py-3 border-b border-border flex items-center gap-2">
        <Layers size={16} />
        <div className="text-sm font-semibold">Layers</div>
      </div>
      <div className="flex-1 overflow-y-auto p-2">
        {layerOrder.length === 0 && (
          <div className="text-xs text-muted text-center py-4">
            Belum ada layer.
          </div>
        )}
        <div className="space-y-1">
          {layerOrder.map((l, i) => (
            <div
              key={l.id}
              onClick={() => setSelected(l.id)}
              className={`flex items-center gap-1.5 p-1.5 rounded cursor-pointer transition ${
                selected === l.id
                  ? "bg-panel-3 border border-accent"
                  : "border border-transparent hover:bg-panel-2"
              }`}
            >
              <span className="text-muted">{ICONS[l.kind]}</span>
              <div className="flex-1 min-w-0">
                <div className="text-[12px] truncate">{l.name}</div>
                <div className="text-[10px] text-muted">{l.kind}</div>
              </div>
              <div className="flex flex-col">
                <button
                  className="p-0.5 hover:text-white text-muted disabled:opacity-30"
                  onClick={(e) => {
                    e.stopPropagation();
                    reorder(l.id, -1);
                  }}
                  disabled={i === 0}
                >
                  <ChevronUp size={12} />
                </button>
                <button
                  className="p-0.5 hover:text-white text-muted disabled:opacity-30"
                  onClick={(e) => {
                    e.stopPropagation();
                    reorder(l.id, 1);
                  }}
                  disabled={i === layerOrder.length - 1}
                >
                  <ChevronDown size={12} />
                </button>
              </div>
            </div>
          ))}
        </div>
      </div>
      <div className="px-3 py-2 border-t border-border text-[10px] text-muted">
        Drag pada preview untuk memindah · klik untuk pilih
      </div>
    </div>
  );
}
