import type { EffectGenre, EffectType } from "../types";

export interface EffectPreset {
  type: EffectType;
  name: string;
  genre: EffectGenre;
  defaults: {
    intensity: number;
    speed: number;
    color: string;
    opacity: number;
  };
}

export const EFFECT_PRESETS: EffectPreset[] = [
  // Cuaca
  {
    type: "rain",
    name: "Hujan",
    genre: "Cuaca",
    defaults: { intensity: 0.5, speed: 1, color: "#9bd6ff", opacity: 0.7 },
  },
  {
    type: "heavy-rain",
    name: "Hujan Lebat",
    genre: "Cuaca",
    defaults: { intensity: 0.9, speed: 1.6, color: "#a0d8ff", opacity: 0.85 },
  },
  {
    type: "snow",
    name: "Salju",
    genre: "Cuaca",
    defaults: { intensity: 0.5, speed: 0.6, color: "#ffffff", opacity: 0.9 },
  },
  {
    type: "heavy-snow",
    name: "Salju Tebal",
    genre: "Cuaca",
    defaults: { intensity: 0.9, speed: 0.8, color: "#ffffff", opacity: 0.95 },
  },
  {
    type: "fog",
    name: "Kabut",
    genre: "Cuaca",
    defaults: { intensity: 0.5, speed: 0.4, color: "#e5e7eb", opacity: 0.35 },
  },
  {
    type: "lightning",
    name: "Petir",
    genre: "Cuaca",
    defaults: { intensity: 0.5, speed: 1, color: "#ffffff", opacity: 1 },
  },
  // Alam
  {
    type: "leaves",
    name: "Daun Gugur",
    genre: "Alam",
    defaults: { intensity: 0.5, speed: 0.8, color: "#f59e0b", opacity: 0.85 },
  },
  {
    type: "petals",
    name: "Kelopak Bunga",
    genre: "Alam",
    defaults: { intensity: 0.5, speed: 0.8, color: "#f9a8d4", opacity: 0.9 },
  },
  {
    type: "bubbles",
    name: "Gelembung",
    genre: "Alam",
    defaults: { intensity: 0.5, speed: 0.6, color: "#bae6fd", opacity: 0.6 },
  },
  // Cahaya
  {
    type: "fireflies",
    name: "Kunang-kunang",
    genre: "Cahaya",
    defaults: { intensity: 0.5, speed: 0.5, color: "#fde047", opacity: 0.9 },
  },
  {
    type: "sparkles",
    name: "Sparkle",
    genre: "Cahaya",
    defaults: { intensity: 0.5, speed: 1, color: "#ffffff", opacity: 0.95 },
  },
  {
    type: "lensflare",
    name: "Lens Flare",
    genre: "Cahaya",
    defaults: { intensity: 0.4, speed: 0.5, color: "#fde68a", opacity: 0.7 },
  },
  {
    type: "lightbeams",
    name: "Cahaya Berkas",
    genre: "Cahaya",
    defaults: { intensity: 0.5, speed: 0.3, color: "#fef3c7", opacity: 0.35 },
  },
  // Partikel
  {
    type: "dust",
    name: "Debu",
    genre: "Partikel",
    defaults: { intensity: 0.5, speed: 0.4, color: "#d6d3d1", opacity: 0.4 },
  },
  {
    type: "smoke",
    name: "Asap",
    genre: "Partikel",
    defaults: { intensity: 0.5, speed: 0.5, color: "#9ca3af", opacity: 0.5 },
  },
  // Magis
  {
    type: "stars",
    name: "Bintang",
    genre: "Magis",
    defaults: { intensity: 0.5, speed: 0.3, color: "#fef9c3", opacity: 0.95 },
  },
  // Romantis
  {
    type: "hearts",
    name: "Hati",
    genre: "Romantis",
    defaults: { intensity: 0.5, speed: 0.8, color: "#fb7185", opacity: 0.95 },
  },
  // Pesta
  {
    type: "confetti",
    name: "Konfeti",
    genre: "Pesta",
    defaults: { intensity: 0.6, speed: 1, color: "#f472b6", opacity: 1 },
  },
  // Sinematik
  {
    type: "fire",
    name: "Api",
    genre: "Sinematik",
    defaults: { intensity: 0.5, speed: 1, color: "#f59e0b", opacity: 0.9 },
  },
  {
    type: "embers",
    name: "Bara",
    genre: "Sinematik",
    defaults: { intensity: 0.5, speed: 0.7, color: "#ef4444", opacity: 0.95 },
  },
];

export const EFFECT_GENRES: EffectGenre[] = [
  "Cuaca",
  "Alam",
  "Cahaya",
  "Partikel",
  "Magis",
  "Romantis",
  "Pesta",
  "Sinematik",
];
