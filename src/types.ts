export type AspectRatio =
  | "16:9"
  | "9:16"
  | "1:1"
  | "4:5"
  | "21:9"
  | "4:3";

export interface AudioTrack {
  id: string;
  name: string;
  url: string;
  file?: File;
  duration: number;
}

export type ShapeMode = "rect" | "circle" | "rounded";
export type RotationDirection = "none" | "left" | "right";

export interface ImageLayer {
  id: string;
  name: string;
  src: string;
  x: number;
  y: number;
  width: number;
  height: number;
  opacity: number;
  rotation: number;
  shapeMode: ShapeMode;
  cornerRadius: number;
  rotationDirection: RotationDirection;
  rotationSpeed: number;
  beatZoom: boolean;
  beatZoomAmount: number;
  beatSensitivity: number;
  borderWidth: number;
  borderColor: string;
  visible: boolean;
  locked: boolean;
}

export type VisualizerType =
  | "bars"
  | "circular-bars"
  | "wave"
  | "circular-wave"
  | "mirror-bars"
  | "dots"
  | "radial-dots"
  | "line"
  | "fill-wave"
  | "ring"
  | "particles-radial"
  | "spiral"
  | "petals"
  | "tunnel"
  | "split-bars"
  | "polygon"
  | "starburst"
  | "ribbon";

export type VisualizerGenre =
  | "Classic"
  | "Modern"
  | "EDM"
  | "HipHop"
  | "Rock"
  | "Pop"
  | "Jazz"
  | "Lo-Fi"
  | "Acoustic"
  | "Cinematic"
  | "Indonesia"
  | "World"
  | "Retro";

export interface VisualizerPreset {
  id: string;
  name: string;
  genre: VisualizerGenre;
  type: VisualizerType;
  defaults: VisualizerSettings;
}

export interface VisualizerSettings {
  type: VisualizerType;
  color1: string;
  color2: string;
  barCount: number;
  smoothing: number;
  sensitivity: number;
  lineWidth: number;
  rotation: number;
  innerRadius: number;
  glow: number;
  mirror: boolean;
  x: number;
  y: number;
  width: number;
  height: number;
  opacity: number;
}

export interface BackgroundMedia {
  id: string;
  name: string;
  src: string;
  type: "image" | "video";
  durationOnScreen: number;
}

export type EffectGenre =
  | "Cuaca"
  | "Alam"
  | "Cahaya"
  | "Partikel"
  | "Magis"
  | "Romantis"
  | "Pesta"
  | "Sinematik";

export type EffectType =
  | "rain"
  | "heavy-rain"
  | "snow"
  | "heavy-snow"
  | "smoke"
  | "fog"
  | "fireflies"
  | "bubbles"
  | "leaves"
  | "petals"
  | "stars"
  | "sparkles"
  | "confetti"
  | "fire"
  | "embers"
  | "hearts"
  | "lightning"
  | "lensflare"
  | "dust"
  | "lightbeams";

export interface EffectInstance {
  id: string;
  type: EffectType;
  name: string;
  genre: EffectGenre;
  intensity: number;
  speed: number;
  color: string;
  opacity: number;
  visible: boolean;
}

export interface TextLayer {
  id: string;
  text: string;
  x: number;
  y: number;
  fontFamily: string;
  fontSize: number;
  fontWeight: number;
  italic: boolean;
  color: string;
  strokeColor: string;
  strokeWidth: number;
  align: "left" | "center" | "right";
  shadow: boolean;
  shadowColor: string;
  shadowBlur: number;
  opacity: number;
  visible: boolean;
}

export type LyricStyle =
  | "karaoke"
  | "highlight"
  | "typewriter"
  | "fade"
  | "scale"
  | "slide";

export type LyricAnimation =
  | "none"
  | "fade"
  | "slide-up"
  | "slide-left"
  | "zoom"
  | "bounce"
  | "rotate";

export interface LyricLine {
  start: number;
  end: number;
  text: string;
}

export interface GroqApiKey {
  id: string;
  label: string;
  key: string;
}

export interface LyricsConfig {
  apiKeys: GroqApiKey[];
  activeKeyId: string | null;
  model: string;
  lines: LyricLine[];
  fontFamily: string;
  fontSize: number;
  fontWeight: number;
  italic: boolean;
  color: string;
  highlightColor: string;
  strokeColor: string;
  strokeWidth: number;
  style: LyricStyle;
  animation: LyricAnimation;
  x: number;
  y: number;
  align: "left" | "center" | "right";
  background: boolean;
  backgroundColor: string;
  shadow: boolean;
}

export interface BackgroundSettings {
  media: BackgroundMedia[];
  blur: number;
  transitionDurationSec: number;
  brightness: number;
  saturation: number;
}

export interface ExportConfig {
  width: number;
  height: number;
  fps: 24 | 30 | 60;
  bitrateMbps: number;
  format: "webm" | "mp4";
  filename: string;
}

export type MenuKey =
  | "audio"
  | "image"
  | "visualizer"
  | "background"
  | "effects"
  | "text"
  | "lyrics"
  | "export";

export type LayerKind =
  | "background"
  | "visualizer"
  | "image"
  | "effect"
  | "text"
  | "lyrics";

export interface LayerRef {
  id: string;
  kind: LayerKind;
  name: string;
}
