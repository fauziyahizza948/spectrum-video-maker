import type {
  BackgroundSettings,
  EffectInstance,
  ImageLayer,
  LyricsConfig,
  TextLayer,
  VisualizerSettings,
  LayerRef,
} from "../types";
import { drawVisualizer } from "./visualizers/draw";
import { drawEffect } from "./effects/particles";

export interface BackgroundImage {
  el: HTMLImageElement | HTMLVideoElement;
  id: string;
}

export interface ImageLayerCache {
  id: string;
  img: HTMLImageElement;
}

export interface RenderState {
  freq: Uint8Array;
  time: Uint8Array;
  audioTime: number;
  audioPlaying: boolean;
  background: BackgroundSettings;
  bgIndex: number;
  bgT: number;
  visualizer: VisualizerSettings;
  visualizerEnabled: boolean;
  images: ImageLayer[];
  imageEls: Map<string, HTMLImageElement>;
  bgEls: Map<string, HTMLImageElement | HTMLVideoElement>;
  effects: EffectInstance[];
  texts: TextLayer[];
  lyrics: LyricsConfig;
  layerOrder: LayerRef[];
}

let lastTime = performance.now() / 1000;

export function resetRenderTime() {
  lastTime = performance.now() / 1000;
}

export function renderFrame(
  ctx: CanvasRenderingContext2D,
  width: number,
  height: number,
  state: RenderState
) {
  const now = performance.now() / 1000;
  const dt = Math.min(0.1, now - lastTime);
  lastTime = now;

  ctx.clearRect(0, 0, width, height);
  ctx.fillStyle = "#000";
  ctx.fillRect(0, 0, width, height);

  // bass estimate (low-end average)
  let bass = 0;
  if (state.freq.length > 0) {
    const n = Math.min(8, state.freq.length);
    let sum = 0;
    for (let i = 0; i < n; i++) sum += state.freq[i];
    bass = sum / (n * 255);
  }

  // Build kind->object map
  const imageMap = new Map(state.images.map((i) => [i.id, i]));
  const effectMap = new Map(state.effects.map((e) => [e.id, e]));
  const textMap = new Map(state.texts.map((t) => [t.id, t]));

  for (const layer of state.layerOrder) {
    switch (layer.kind) {
      case "background":
        drawBackground(ctx, width, height, state);
        break;
      case "visualizer":
        if (state.visualizerEnabled) {
          const v = state.visualizer;
          drawVisualizer(
            { ctx, width, height, freq: state.freq, time: state.time, audioTime: state.audioTime },
            v,
            {
              x: v.x * width,
              y: v.y * height,
              w: v.width * width,
              h: v.height * height,
            }
          );
        }
        break;
      case "image": {
        const img = imageMap.get(layer.id);
        if (img && img.visible) drawImageLayer(ctx, img, state, bass, now);
        break;
      }
      case "effect": {
        const e = effectMap.get(layer.id);
        if (e) drawEffect(ctx, e, width, height, dt, bass);
        break;
      }
      case "text": {
        const t = textMap.get(layer.id);
        if (t && t.visible) drawText(ctx, t, width, height);
        break;
      }
      case "lyrics":
        drawLyrics(ctx, state.lyrics, state.audioTime, width, height);
        break;
    }
  }
}

function drawBackground(
  ctx: CanvasRenderingContext2D,
  w: number,
  h: number,
  state: RenderState
) {
  const media = state.background.media;
  if (media.length === 0) return;
  const cur = media[state.bgIndex % media.length];
  const nxt = media[(state.bgIndex + 1) % media.length];
  const curEl = state.bgEls.get(cur.id);
  const nxtEl = state.bgEls.get(nxt.id);

  ctx.save();
  const filter: string[] = [];
  if (state.background.blur > 0) filter.push(`blur(${state.background.blur}px)`);
  if (state.background.brightness !== 1)
    filter.push(`brightness(${state.background.brightness})`);
  if (state.background.saturation !== 1)
    filter.push(`saturate(${state.background.saturation})`);
  ctx.filter = filter.join(" ") || "none";

  if (curEl) drawCover(ctx, curEl, w, h);
  if (state.bgT > 0 && nxtEl && media.length > 1) {
    ctx.globalAlpha = state.bgT;
    drawCover(ctx, nxtEl, w, h);
    ctx.globalAlpha = 1;
  }
  ctx.restore();
}

function drawCover(
  ctx: CanvasRenderingContext2D,
  el: HTMLImageElement | HTMLVideoElement,
  w: number,
  h: number
) {
  const iw =
    "videoWidth" in el ? el.videoWidth || 1280 : el.naturalWidth || 1280;
  const ih =
    "videoHeight" in el ? el.videoHeight || 720 : el.naturalHeight || 720;
  if (!iw || !ih) return;
  const ar = iw / ih;
  const car = w / h;
  let dw: number;
  let dh: number;
  let dx = 0;
  let dy = 0;
  if (ar > car) {
    dh = h;
    dw = dh * ar;
    dx = (w - dw) / 2;
  } else {
    dw = w;
    dh = dw / ar;
    dy = (h - dh) / 2;
  }
  try {
    ctx.drawImage(el, dx, dy, dw, dh);
  } catch {
    /* video may not be ready */
  }
}

function drawImageLayer(
  ctx: CanvasRenderingContext2D,
  img: ImageLayer,
  state: RenderState,
  bass: number,
  now: number
) {
  const el = state.imageEls.get(img.src);
  if (!el || !el.complete) return;

  let scale = 1;
  if (img.beatZoom) {
    scale = 1 + bass * 0.5 * img.beatZoomAmount;
  }
  let rotation = (img.rotation * Math.PI) / 180;
  if (img.rotationDirection !== "none") {
    const dir = img.rotationDirection === "left" ? -1 : 1;
    rotation += dir * now * img.rotationSpeed * Math.PI * 2;
  }

  const cx = img.x + img.width / 2;
  const cy = img.y + img.height / 2;
  ctx.save();
  ctx.globalAlpha = img.opacity;
  ctx.translate(cx, cy);
  ctx.rotate(rotation);
  ctx.scale(scale, scale);

  const x = -img.width / 2;
  const y = -img.height / 2;

  // mask
  ctx.save();
  ctx.beginPath();
  if (img.shapeMode === "circle") {
    ctx.arc(0, 0, Math.min(img.width, img.height) / 2, 0, Math.PI * 2);
    ctx.clip();
  } else if (img.shapeMode === "rounded") {
    const r = img.cornerRadius;
    roundRect(ctx, x, y, img.width, img.height, r);
    ctx.clip();
  }
  try {
    ctx.drawImage(el, x, y, img.width, img.height);
  } catch {
    /* image not ready */
  }
  ctx.restore();

  // border
  if (img.borderWidth > 0) {
    ctx.strokeStyle = img.borderColor;
    ctx.lineWidth = img.borderWidth;
    ctx.beginPath();
    if (img.shapeMode === "circle") {
      ctx.arc(
        0,
        0,
        Math.min(img.width, img.height) / 2 - img.borderWidth / 2,
        0,
        Math.PI * 2
      );
    } else if (img.shapeMode === "rounded") {
      roundRect(
        ctx,
        x + img.borderWidth / 2,
        y + img.borderWidth / 2,
        img.width - img.borderWidth,
        img.height - img.borderWidth,
        Math.max(0, img.cornerRadius - img.borderWidth / 2)
      );
    } else {
      ctx.rect(
        x + img.borderWidth / 2,
        y + img.borderWidth / 2,
        img.width - img.borderWidth,
        img.height - img.borderWidth
      );
    }
    ctx.stroke();
  }
  ctx.restore();
}

function roundRect(
  ctx: CanvasRenderingContext2D,
  x: number,
  y: number,
  w: number,
  h: number,
  r: number
) {
  const rr = Math.min(r, w / 2, h / 2);
  ctx.moveTo(x + rr, y);
  ctx.lineTo(x + w - rr, y);
  ctx.quadraticCurveTo(x + w, y, x + w, y + rr);
  ctx.lineTo(x + w, y + h - rr);
  ctx.quadraticCurveTo(x + w, y + h, x + w - rr, y + h);
  ctx.lineTo(x + rr, y + h);
  ctx.quadraticCurveTo(x, y + h, x, y + h - rr);
  ctx.lineTo(x, y + rr);
  ctx.quadraticCurveTo(x, y, x + rr, y);
}

function drawText(
  ctx: CanvasRenderingContext2D,
  t: TextLayer,
  w: number,
  h: number
) {
  ctx.save();
  ctx.globalAlpha = t.opacity;
  const style = t.italic ? "italic" : "normal";
  ctx.font = `${style} ${t.fontWeight} ${t.fontSize}px "${t.fontFamily}", sans-serif`;
  ctx.textAlign = t.align;
  ctx.textBaseline = "middle";
  if (t.shadow) {
    ctx.shadowColor = t.shadowColor;
    ctx.shadowBlur = t.shadowBlur;
  }
  const x = t.x * w;
  const y = t.y * h;
  if (t.strokeWidth > 0) {
    ctx.lineWidth = t.strokeWidth;
    ctx.strokeStyle = t.strokeColor;
    ctx.strokeText(t.text, x, y);
  }
  ctx.fillStyle = t.color;
  ctx.fillText(t.text, x, y);
  ctx.restore();
}

function drawLyrics(
  ctx: CanvasRenderingContext2D,
  cfg: LyricsConfig,
  audioTime: number,
  w: number,
  h: number
) {
  const cur = cfg.lines.find(
    (l) => audioTime >= l.start && audioTime <= l.end
  );
  if (!cur) return;
  const prog = (audioTime - cur.start) / Math.max(0.01, cur.end - cur.start);

  let displayText = cur.text;
  const fillStyle = cfg.color;
  let opacity = 1;
  let scale = 1;
  let dx = 0;
  let dy = 0;

  if (cfg.animation === "fade") opacity = Math.min(1, prog * 4) * Math.min(1, (1 - prog) * 4);
  if (cfg.animation === "slide-up") {
    dy = (1 - Math.min(1, prog * 3)) * 40;
    opacity = Math.min(1, prog * 4);
  }
  if (cfg.animation === "slide-left") {
    dx = (1 - Math.min(1, prog * 3)) * 80;
    opacity = Math.min(1, prog * 4);
  }
  if (cfg.animation === "zoom") {
    scale = 0.6 + Math.min(1, prog * 3) * 0.4;
    opacity = Math.min(1, prog * 4);
  }
  if (cfg.animation === "bounce") {
    scale = 1 + Math.sin(prog * Math.PI) * 0.06;
  }
  if (cfg.style === "typewriter") {
    const cps = Math.max(8, cur.text.length / Math.max(0.5, cur.end - cur.start));
    const charsToShow = Math.floor((audioTime - cur.start) * cps);
    displayText = cur.text.slice(0, Math.max(0, charsToShow));
  }

  ctx.save();
  const x = cfg.x * w + dx;
  const y = cfg.y * h + dy;
  ctx.translate(x, y);
  ctx.scale(scale, scale);
  ctx.globalAlpha = opacity;

  const style = cfg.italic ? "italic" : "normal";
  ctx.font = `${style} ${cfg.fontWeight} ${cfg.fontSize}px "${cfg.fontFamily}", sans-serif`;
  ctx.textAlign = cfg.align;
  ctx.textBaseline = "middle";

  if (cfg.shadow) {
    ctx.shadowColor = "rgba(0,0,0,0.7)";
    ctx.shadowBlur = 8;
  }

  if (cfg.background) {
    const m = ctx.measureText(displayText);
    const padX = 16;
    const padY = 8;
    const tw = m.width + padX * 2;
    const th = cfg.fontSize + padY * 2;
    let bx = -tw / 2;
    if (cfg.align === "left") bx = -padX;
    if (cfg.align === "right") bx = -tw + padX;
    ctx.shadowBlur = 0;
    ctx.fillStyle = cfg.backgroundColor;
    roundRect(ctx, bx, -th / 2, tw, th, 8);
    ctx.fill();
    if (cfg.shadow) {
      ctx.shadowColor = "rgba(0,0,0,0.7)";
      ctx.shadowBlur = 8;
    }
  }

  if (cfg.strokeWidth > 0) {
    ctx.lineWidth = cfg.strokeWidth;
    ctx.strokeStyle = cfg.strokeColor;
    ctx.strokeText(displayText, 0, 0);
  }

  if (cfg.style === "karaoke" || cfg.style === "highlight") {
    // draw base text in fill color
    ctx.fillStyle = cfg.color;
    ctx.fillText(displayText, 0, 0);
    // overlay highlight portion
    const fullMetrics = ctx.measureText(displayText);
    const fillW = fullMetrics.width * Math.min(1, prog);
    let startX = 0;
    if (cfg.align === "center") startX = -fullMetrics.width / 2;
    if (cfg.align === "right") startX = -fullMetrics.width;
    ctx.save();
    ctx.beginPath();
    ctx.rect(startX, -cfg.fontSize, fillW, cfg.fontSize * 2);
    ctx.clip();
    ctx.fillStyle = cfg.highlightColor;
    ctx.fillText(displayText, 0, 0);
    ctx.restore();
  } else {
    ctx.fillStyle = fillStyle;
    ctx.fillText(displayText, 0, 0);
  }

  ctx.restore();
}
