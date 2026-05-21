import { create } from "zustand";
import type {
  AspectRatio,
  AudioTrack,
  BackgroundSettings,
  EffectInstance,
  ExportConfig,
  ImageLayer,
  LyricsConfig,
  MenuKey,
  TextLayer,
  VisualizerSettings,
  LayerRef,
} from "../types";

interface ProjectState {
  // Layout
  activeMenu: MenuKey | null;
  setActiveMenu: (menu: MenuKey | null) => void;
  selectedLayerId: string | null;
  setSelectedLayerId: (id: string | null) => void;

  // Project meta
  aspectRatio: AspectRatio;
  setAspectRatio: (ar: AspectRatio) => void;

  // Audio
  tracks: AudioTrack[];
  activeTrackId: string | null;
  addTrack: (track: AudioTrack) => void;
  removeTrack: (id: string) => void;
  setActiveTrack: (id: string | null) => void;

  // Visualizer (single global visualizer)
  visualizer: VisualizerSettings;
  setVisualizer: (s: Partial<VisualizerSettings>) => void;
  visualizerEnabled: boolean;
  setVisualizerEnabled: (b: boolean) => void;

  // Images
  images: ImageLayer[];
  addImage: (img: ImageLayer) => void;
  updateImage: (id: string, patch: Partial<ImageLayer>) => void;
  removeImage: (id: string) => void;

  // Background
  background: BackgroundSettings;
  setBackground: (s: Partial<BackgroundSettings>) => void;

  // Effects
  effects: EffectInstance[];
  addEffect: (e: EffectInstance) => void;
  updateEffect: (id: string, patch: Partial<EffectInstance>) => void;
  removeEffect: (id: string) => void;

  // Texts
  texts: TextLayer[];
  addText: (t: TextLayer) => void;
  updateText: (id: string, patch: Partial<TextLayer>) => void;
  removeText: (id: string) => void;

  // Lyrics
  lyrics: LyricsConfig;
  setLyrics: (s: Partial<LyricsConfig>) => void;

  // Export
  exportCfg: ExportConfig;
  setExportCfg: (s: Partial<ExportConfig>) => void;

  // Layers order (display in left panel)
  layerOrder: LayerRef[];
  reorderLayer: (id: string, dir: -1 | 1) => void;
  rebuildLayers: () => void;
}

const defaultVisualizer: VisualizerSettings = {
  type: "bars",
  color1: "#7c5cff",
  color2: "#22d3ee",
  barCount: 64,
  smoothing: 0.8,
  sensitivity: 1,
  lineWidth: 4,
  rotation: 0,
  innerRadius: 0,
  glow: 8,
  mirror: false,
  x: 0,
  y: 0.6,
  width: 1,
  height: 0.35,
  opacity: 1,
};

const defaultBackground: BackgroundSettings = {
  media: [],
  blur: 0,
  transitionDurationSec: 1.2,
  brightness: 1,
  saturation: 1,
};

const defaultLyrics: LyricsConfig = {
  apiKeys: [],
  activeKeyId: null,
  model: "llama-3.3-70b-versatile",
  lines: [],
  fontFamily: "Poppins",
  fontSize: 48,
  fontWeight: 700,
  italic: false,
  color: "#ffffff",
  highlightColor: "#22d3ee",
  strokeColor: "#000000",
  strokeWidth: 2,
  style: "karaoke",
  animation: "fade",
  x: 0.5,
  y: 0.82,
  align: "center",
  background: false,
  backgroundColor: "rgba(0,0,0,0.5)",
  shadow: true,
};

const defaultExport: ExportConfig = {
  width: 1920,
  height: 1080,
  fps: 30,
  bitrateMbps: 12,
  format: "webm",
  filename: "spectrum-video",
};

export const useProjectStore = create<ProjectState>((set, get) => ({
  activeMenu: "audio",
  setActiveMenu: (menu) => set({ activeMenu: menu }),
  selectedLayerId: null,
  setSelectedLayerId: (id) => set({ selectedLayerId: id }),

  aspectRatio: "16:9",
  setAspectRatio: (ar) => set({ aspectRatio: ar }),

  tracks: [],
  activeTrackId: null,
  addTrack: (track) =>
    set((s) => ({
      tracks: [...s.tracks, track],
      activeTrackId: s.activeTrackId ?? track.id,
    })),
  removeTrack: (id) =>
    set((s) => {
      const tracks = s.tracks.filter((t) => t.id !== id);
      const activeTrackId =
        s.activeTrackId === id ? tracks[0]?.id ?? null : s.activeTrackId;
      return { tracks, activeTrackId };
    }),
  setActiveTrack: (id) => set({ activeTrackId: id }),

  visualizer: defaultVisualizer,
  setVisualizer: (s) =>
    set((st) => ({ visualizer: { ...st.visualizer, ...s } })),
  visualizerEnabled: true,
  setVisualizerEnabled: (b) => set({ visualizerEnabled: b }),

  images: [],
  addImage: (img) => {
    set((s) => ({ images: [...s.images, img] }));
    get().rebuildLayers();
  },
  updateImage: (id, patch) =>
    set((s) => ({
      images: s.images.map((i) => (i.id === id ? { ...i, ...patch } : i)),
    })),
  removeImage: (id) => {
    set((s) => ({ images: s.images.filter((i) => i.id !== id) }));
    get().rebuildLayers();
  },

  background: defaultBackground,
  setBackground: (s) =>
    set((st) => ({ background: { ...st.background, ...s } })),

  effects: [],
  addEffect: (e) => {
    set((s) => ({ effects: [...s.effects, e] }));
    get().rebuildLayers();
  },
  updateEffect: (id, patch) =>
    set((s) => ({
      effects: s.effects.map((e) => (e.id === id ? { ...e, ...patch } : e)),
    })),
  removeEffect: (id) => {
    set((s) => ({ effects: s.effects.filter((e) => e.id !== id) }));
    get().rebuildLayers();
  },

  texts: [],
  addText: (t) => {
    set((s) => ({ texts: [...s.texts, t] }));
    get().rebuildLayers();
  },
  updateText: (id, patch) =>
    set((s) => ({
      texts: s.texts.map((t) => (t.id === id ? { ...t, ...patch } : t)),
    })),
  removeText: (id) => {
    set((s) => ({ texts: s.texts.filter((t) => t.id !== id) }));
    get().rebuildLayers();
  },

  lyrics: defaultLyrics,
  setLyrics: (s) => set((st) => ({ lyrics: { ...st.lyrics, ...s } })),

  exportCfg: defaultExport,
  setExportCfg: (s) =>
    set((st) => ({ exportCfg: { ...st.exportCfg, ...s } })),

  layerOrder: [
    { id: "__background", kind: "background", name: "Background" },
    { id: "__visualizer", kind: "visualizer", name: "Visualizer" },
    { id: "__lyrics", kind: "lyrics", name: "Lyrics" },
  ],
  reorderLayer: (id, dir) =>
    set((s) => {
      const idx = s.layerOrder.findIndex((l) => l.id === id);
      if (idx < 0) return {};
      const ni = idx + dir;
      if (ni < 0 || ni >= s.layerOrder.length) return {};
      const order = [...s.layerOrder];
      const [item] = order.splice(idx, 1);
      order.splice(ni, 0, item);
      return { layerOrder: order };
    }),
  rebuildLayers: () => {
    const s = get();
    const next: LayerRef[] = [
      { id: "__background", kind: "background", name: "Background" },
      ...s.effects.map((e) => ({
        id: e.id,
        kind: "effect" as const,
        name: e.name,
      })),
      { id: "__visualizer", kind: "visualizer", name: "Visualizer" },
      ...s.images.map((i) => ({
        id: i.id,
        kind: "image" as const,
        name: i.name,
      })),
      ...s.texts.map((t) => ({
        id: t.id,
        kind: "text" as const,
        name: t.text.slice(0, 20) || "Text",
      })),
      { id: "__lyrics", kind: "lyrics", name: "Lyrics" },
    ];
    // preserve previous custom ordering for ids that still exist
    const oldMap = new Map(s.layerOrder.map((l, i) => [l.id, i]));
    next.sort((a, b) => {
      const ai = oldMap.get(a.id);
      const bi = oldMap.get(b.id);
      if (ai !== undefined && bi !== undefined) return ai - bi;
      if (ai !== undefined) return -1;
      if (bi !== undefined) return 1;
      return 0;
    });
    set({ layerOrder: next });
  },
}));
