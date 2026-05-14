import {
  Music,
  Image as ImageIcon,
  AudioLines,
  Mountain,
  Sparkles,
  Type,
  Mic2,
  Download,
} from "lucide-react";
import type { ReactNode } from "react";
import { useProjectStore } from "../store/useProjectStore";
import type { MenuKey } from "../types";
import { AudioMenu } from "./menus/AudioMenu";
import { ImageMenu } from "./menus/ImageMenu";
import { VisualizerMenu } from "./menus/VisualizerMenu";
import { BackgroundMenu } from "./menus/BackgroundMenu";
import { EffectsMenu } from "./menus/EffectsMenu";
import { TextMenu } from "./menus/TextMenu";
import { LyricsMenu } from "./menus/LyricsMenu";
import { ExportMenu } from "./menus/ExportMenu";

interface MenuDef {
  key: MenuKey;
  icon: ReactNode;
  label: string;
}

const MENUS: MenuDef[] = [
  { key: "audio", icon: <Music size={20} />, label: "Audio" },
  { key: "image", icon: <ImageIcon size={20} />, label: "Image" },
  { key: "visualizer", icon: <AudioLines size={20} />, label: "Visualizer" },
  { key: "background", icon: <Mountain size={20} />, label: "Background" },
  { key: "effects", icon: <Sparkles size={20} />, label: "Effects" },
  { key: "text", icon: <Type size={20} />, label: "Text" },
  { key: "lyrics", icon: <Mic2 size={20} />, label: "Lyrics" },
  { key: "export", icon: <Download size={20} />, label: "Export" },
];

const MENU_LABELS: Record<MenuKey, string> = {
  audio: "Audio / Musik",
  image: "Image / Logo",
  visualizer: "Spectrum Visualizer",
  background: "Background",
  effects: "Effects",
  text: "Text",
  lyrics: "Lyrics (Groq AI)",
  export: "Export Video",
};

export function RightPanel() {
  const activeMenu = useProjectStore((s) => s.activeMenu);
  const setActiveMenu = useProjectStore((s) => s.setActiveMenu);

  return (
    <div className="flex h-full">
      {activeMenu && (
        <div className="w-[320px] bg-panel border-l border-border flex flex-col">
          <div className="px-4 py-3 border-b border-border flex items-center justify-between">
            <div className="text-sm font-semibold">{MENU_LABELS[activeMenu]}</div>
            <button
              className="text-[11px] text-muted hover:text-white"
              onClick={() => setActiveMenu(null)}
            >
              tutup
            </button>
          </div>
          <div className="overflow-y-auto p-4 flex-1">
            {activeMenu === "audio" && <AudioMenu />}
            {activeMenu === "image" && <ImageMenu />}
            {activeMenu === "visualizer" && <VisualizerMenu />}
            {activeMenu === "background" && <BackgroundMenu />}
            {activeMenu === "effects" && <EffectsMenu />}
            {activeMenu === "text" && <TextMenu />}
            {activeMenu === "lyrics" && <LyricsMenu />}
            {activeMenu === "export" && <ExportMenu />}
          </div>
        </div>
      )}
      <div className="w-14 bg-panel-2 border-l border-border flex flex-col items-center py-3 gap-1">
        {MENUS.map((m) => (
          <button
            key={m.key}
            onClick={() =>
              setActiveMenu(activeMenu === m.key ? null : m.key)
            }
            className="group relative"
            style={{
              width: 44,
              height: 44,
              borderRadius: 10,
              display: "grid",
              placeItems: "center",
              color: activeMenu === m.key ? "#fff" : "#8a93a6",
              background:
                activeMenu === m.key ? "#1f232c" : "transparent",
              border:
                activeMenu === m.key
                  ? "1px solid #7c5cff"
                  : "1px solid transparent",
              transition: "all 0.15s",
            }}
          >
            {m.icon}
            <span
              className="absolute right-full mr-2 px-2 py-1 text-[11px] bg-panel-3 border border-border rounded whitespace-nowrap pointer-events-none opacity-0 group-hover:opacity-100 transition"
              style={{ top: "50%", transform: "translateY(-50%)" }}
            >
              {m.label}
            </span>
          </button>
        ))}
      </div>
    </div>
  );
}
