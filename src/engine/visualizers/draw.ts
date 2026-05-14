import type { VisualizerSettings } from "../../types";

export interface DrawContext {
  ctx: CanvasRenderingContext2D;
  width: number;
  height: number;
  freq: Uint8Array;
  time: Uint8Array;
  audioTime: number;
}

function gradient(
  ctx: CanvasRenderingContext2D,
  x0: number,
  y0: number,
  x1: number,
  y1: number,
  c1: string,
  c2: string
) {
  const g = ctx.createLinearGradient(x0, y0, x1, y1);
  g.addColorStop(0, c1);
  g.addColorStop(1, c2);
  return g;
}

function downsample(arr: Uint8Array, n: number): number[] {
  const out: number[] = new Array(n);
  const step = arr.length / n;
  for (let i = 0; i < n; i++) {
    let sum = 0;
    let count = 0;
    const start = Math.floor(i * step);
    const end = Math.floor((i + 1) * step);
    for (let j = start; j < end && j < arr.length; j++) {
      sum += arr[j];
      count++;
    }
    out[i] = count ? sum / count : 0;
  }
  return out;
}

export function drawVisualizer(
  dctx: DrawContext,
  v: VisualizerSettings,
  bounds: { x: number; y: number; w: number; h: number }
) {
  const { ctx, freq, time, audioTime } = dctx;
  const { x, y, w, h } = bounds;
  ctx.save();
  ctx.globalAlpha = v.opacity;
  if (v.glow > 0) {
    ctx.shadowBlur = v.glow;
    ctx.shadowColor = v.color1;
  }

  switch (v.type) {
    case "bars":
      drawBars(ctx, freq, v, x, y, w, h);
      break;
    case "circular-bars":
      drawCircularBars(ctx, freq, v, x, y, w, h);
      break;
    case "wave":
      drawWave(ctx, time, v, x, y, w, h);
      break;
    case "circular-wave":
      drawCircularWave(ctx, time, v, x, y, w, h);
      break;
    case "mirror-bars":
      drawMirrorBars(ctx, freq, v, x, y, w, h);
      break;
    case "dots":
      drawDots(ctx, freq, v, x, y, w, h);
      break;
    case "radial-dots":
      drawRadialDots(ctx, freq, v, x, y, w, h);
      break;
    case "line":
      drawLine(ctx, freq, v, x, y, w, h);
      break;
    case "fill-wave":
      drawFillWave(ctx, time, v, x, y, w, h);
      break;
    case "ring":
      drawRing(ctx, freq, v, x, y, w, h);
      break;
    case "particles-radial":
      drawParticlesRadial(ctx, freq, v, x, y, w, h, audioTime);
      break;
    case "spiral":
      drawSpiral(ctx, freq, v, x, y, w, h, audioTime);
      break;
    case "petals":
      drawPetals(ctx, freq, v, x, y, w, h, audioTime);
      break;
    case "tunnel":
      drawTunnel(ctx, freq, v, x, y, w, h);
      break;
    case "split-bars":
      drawSplitBars(ctx, freq, v, x, y, w, h);
      break;
    case "polygon":
      drawPolygon(ctx, freq, v, x, y, w, h, audioTime);
      break;
    case "starburst":
      drawStarburst(ctx, freq, v, x, y, w, h);
      break;
    case "ribbon":
      drawRibbon(ctx, time, v, x, y, w, h);
      break;
  }
  ctx.restore();
}

function drawBars(
  ctx: CanvasRenderingContext2D,
  freq: Uint8Array,
  v: VisualizerSettings,
  x: number,
  y: number,
  w: number,
  h: number
) {
  const data = downsample(freq, v.barCount);
  const gap = Math.max(2, Math.min(v.lineWidth * 0.2, 6));
  const barW = (w - gap * (v.barCount - 1)) / v.barCount;
  const g = gradient(ctx, x, y + h, x, y, v.color1, v.color2);
  ctx.fillStyle = g;
  for (let i = 0; i < v.barCount; i++) {
    const amp = (data[i] / 255) * v.sensitivity;
    const bh = Math.min(h, amp * h);
    const bx = x + i * (barW + gap);
    const by = y + h - bh;
    ctx.fillRect(bx, by, barW, bh);
  }
}

function drawMirrorBars(
  ctx: CanvasRenderingContext2D,
  freq: Uint8Array,
  v: VisualizerSettings,
  x: number,
  y: number,
  w: number,
  h: number
) {
  const data = downsample(freq, v.barCount);
  const gap = Math.max(1, Math.min(v.lineWidth * 0.25, 6));
  const barW = (w - gap * (v.barCount - 1)) / v.barCount;
  const cy = y + h / 2;
  const g = ctx.createLinearGradient(x, y, x, y + h);
  g.addColorStop(0, v.color2);
  g.addColorStop(0.5, v.color1);
  g.addColorStop(1, v.color2);
  ctx.fillStyle = g;
  for (let i = 0; i < v.barCount; i++) {
    const amp = (data[i] / 255) * v.sensitivity;
    const bh = Math.min(h / 2, amp * (h / 2));
    const bx = x + i * (barW + gap);
    ctx.fillRect(bx, cy - bh, barW, bh * 2);
  }
}

function drawSplitBars(
  ctx: CanvasRenderingContext2D,
  freq: Uint8Array,
  v: VisualizerSettings,
  x: number,
  y: number,
  w: number,
  h: number
) {
  const halfCount = Math.floor(v.barCount / 2);
  const data = downsample(freq, halfCount);
  const gap = Math.max(1, Math.min(v.lineWidth * 0.25, 6));
  const barW = (w / 2 - gap * (halfCount - 1)) / halfCount;
  const cy = y + h / 2;
  for (let i = 0; i < halfCount; i++) {
    const amp = (data[i] / 255) * v.sensitivity;
    const bh = Math.min(h / 2, amp * (h / 2));
    const c = i % 2 === 0 ? v.color1 : v.color2;
    ctx.fillStyle = c;
    const cx = x + w / 2;
    ctx.fillRect(cx + i * (barW + gap), cy - bh, barW, bh * 2);
    ctx.fillRect(cx - (i + 1) * (barW + gap), cy - bh, barW, bh * 2);
  }
}

function drawCircularBars(
  ctx: CanvasRenderingContext2D,
  freq: Uint8Array,
  v: VisualizerSettings,
  x: number,
  y: number,
  w: number,
  h: number
) {
  const data = downsample(freq, v.barCount);
  const cx = x + w / 2;
  const cy = y + h / 2;
  const baseR = (Math.min(w, h) / 2) * (v.innerRadius || 0.18);
  const maxR = Math.min(w, h) / 2;
  for (let i = 0; i < v.barCount; i++) {
    const amp = (data[i] / 255) * v.sensitivity;
    const len = amp * (maxR - baseR) * 0.95;
    const angle = (i / v.barCount) * Math.PI * 2 - Math.PI / 2;
    const x1 = cx + Math.cos(angle) * baseR;
    const y1 = cy + Math.sin(angle) * baseR;
    const x2 = cx + Math.cos(angle) * (baseR + len);
    const y2 = cy + Math.sin(angle) * (baseR + len);
    const g = ctx.createLinearGradient(x1, y1, x2, y2);
    g.addColorStop(0, v.color1);
    g.addColorStop(1, v.color2);
    ctx.strokeStyle = g;
    ctx.lineWidth = v.lineWidth;
    ctx.lineCap = "round";
    ctx.beginPath();
    ctx.moveTo(x1, y1);
    ctx.lineTo(x2, y2);
    ctx.stroke();
  }
}

function drawWave(
  ctx: CanvasRenderingContext2D,
  time: Uint8Array,
  v: VisualizerSettings,
  x: number,
  y: number,
  w: number,
  h: number
) {
  ctx.lineWidth = v.lineWidth;
  const g = gradient(ctx, x, y, x + w, y, v.color1, v.color2);
  ctx.strokeStyle = g;
  ctx.beginPath();
  const step = time.length / w;
  const cy = y + h / 2;
  for (let i = 0; i < w; i++) {
    const idx = Math.floor(i * step);
    const val = (time[idx] - 128) / 128;
    const py = cy + val * (h / 2) * v.sensitivity;
    if (i === 0) ctx.moveTo(x + i, py);
    else ctx.lineTo(x + i, py);
  }
  ctx.stroke();
}

function drawFillWave(
  ctx: CanvasRenderingContext2D,
  time: Uint8Array,
  v: VisualizerSettings,
  x: number,
  y: number,
  w: number,
  h: number
) {
  const g = gradient(ctx, x, y, x, y + h, v.color1, v.color2);
  ctx.fillStyle = g;
  ctx.beginPath();
  const step = time.length / w;
  const cy = y + h / 2;
  ctx.moveTo(x, y + h);
  for (let i = 0; i < w; i++) {
    const idx = Math.floor(i * step);
    const val = (time[idx] - 128) / 128;
    const py = cy + val * (h / 2) * v.sensitivity;
    ctx.lineTo(x + i, py);
  }
  ctx.lineTo(x + w, y + h);
  ctx.closePath();
  ctx.fill();
}

function drawCircularWave(
  ctx: CanvasRenderingContext2D,
  time: Uint8Array,
  v: VisualizerSettings,
  x: number,
  y: number,
  w: number,
  h: number
) {
  const cx = x + w / 2;
  const cy = y + h / 2;
  const baseR = (Math.min(w, h) / 2) * (v.innerRadius || 0.25);
  const span = Math.min(w, h) / 2 - baseR;
  ctx.lineWidth = v.lineWidth;
  const g = ctx.createLinearGradient(cx - baseR, cy, cx + baseR, cy);
  g.addColorStop(0, v.color1);
  g.addColorStop(1, v.color2);
  ctx.strokeStyle = g;
  ctx.beginPath();
  const n = Math.max(64, v.barCount);
  for (let i = 0; i <= n; i++) {
    const idx = Math.floor((i / n) * time.length) % time.length;
    const val = (time[idx] - 128) / 128;
    const r = baseR + val * span * v.sensitivity;
    const a = (i / n) * Math.PI * 2 - Math.PI / 2;
    const px = cx + Math.cos(a) * r;
    const py = cy + Math.sin(a) * r;
    if (i === 0) ctx.moveTo(px, py);
    else ctx.lineTo(px, py);
  }
  ctx.closePath();
  ctx.stroke();
}

function drawDots(
  ctx: CanvasRenderingContext2D,
  freq: Uint8Array,
  v: VisualizerSettings,
  x: number,
  y: number,
  w: number,
  h: number
) {
  const data = downsample(freq, v.barCount);
  const gap = w / v.barCount;
  for (let i = 0; i < v.barCount; i++) {
    const amp = (data[i] / 255) * v.sensitivity;
    const r = Math.max(2, v.lineWidth);
    const px = x + i * gap + gap / 2;
    const py = y + h - amp * h;
    const g = ctx.createRadialGradient(px, py, 0, px, py, r * 2);
    g.addColorStop(0, v.color1);
    g.addColorStop(1, v.color2);
    ctx.fillStyle = g;
    ctx.beginPath();
    ctx.arc(px, py, r, 0, Math.PI * 2);
    ctx.fill();
  }
}

function drawRadialDots(
  ctx: CanvasRenderingContext2D,
  freq: Uint8Array,
  v: VisualizerSettings,
  x: number,
  y: number,
  w: number,
  h: number
) {
  const data = downsample(freq, v.barCount);
  const cx = x + w / 2;
  const cy = y + h / 2;
  const baseR = (Math.min(w, h) / 2) * (v.innerRadius || 0.15);
  const maxR = Math.min(w, h) / 2;
  for (let i = 0; i < v.barCount; i++) {
    const amp = (data[i] / 255) * v.sensitivity;
    const r = baseR + amp * (maxR - baseR);
    const a = (i / v.barCount) * Math.PI * 2;
    const px = cx + Math.cos(a) * r;
    const py = cy + Math.sin(a) * r;
    ctx.fillStyle = i % 2 ? v.color1 : v.color2;
    ctx.beginPath();
    ctx.arc(px, py, Math.max(2, v.lineWidth), 0, Math.PI * 2);
    ctx.fill();
  }
}

function drawLine(
  ctx: CanvasRenderingContext2D,
  freq: Uint8Array,
  v: VisualizerSettings,
  x: number,
  y: number,
  w: number,
  h: number
) {
  ctx.lineWidth = v.lineWidth;
  const g = gradient(ctx, x, y, x + w, y, v.color1, v.color2);
  ctx.strokeStyle = g;
  ctx.beginPath();
  const n = v.barCount;
  const data = downsample(freq, n);
  for (let i = 0; i < n; i++) {
    const amp = (data[i] / 255) * v.sensitivity;
    const px = x + (i / (n - 1)) * w;
    const py = y + h - amp * h;
    if (i === 0) ctx.moveTo(px, py);
    else ctx.lineTo(px, py);
  }
  ctx.stroke();
}

function drawRing(
  ctx: CanvasRenderingContext2D,
  freq: Uint8Array,
  v: VisualizerSettings,
  x: number,
  y: number,
  w: number,
  h: number
) {
  const cx = x + w / 2;
  const cy = y + h / 2;
  const data = downsample(freq, v.barCount);
  const baseR = (Math.min(w, h) / 2) * (v.innerRadius || 0.2);
  const span = Math.min(w, h) / 2 - baseR;
  ctx.lineWidth = v.lineWidth;
  const g = ctx.createLinearGradient(cx - baseR, cy, cx + baseR, cy);
  g.addColorStop(0, v.color1);
  g.addColorStop(1, v.color2);
  ctx.strokeStyle = g;
  ctx.beginPath();
  for (let i = 0; i <= v.barCount; i++) {
    const amp = (data[i % v.barCount] / 255) * v.sensitivity;
    const r = baseR + amp * span;
    const a = (i / v.barCount) * Math.PI * 2 - Math.PI / 2;
    const px = cx + Math.cos(a) * r;
    const py = cy + Math.sin(a) * r;
    if (i === 0) ctx.moveTo(px, py);
    else ctx.lineTo(px, py);
  }
  ctx.closePath();
  ctx.stroke();
}

function drawParticlesRadial(
  ctx: CanvasRenderingContext2D,
  freq: Uint8Array,
  v: VisualizerSettings,
  x: number,
  y: number,
  w: number,
  h: number,
  t: number
) {
  const cx = x + w / 2;
  const cy = y + h / 2;
  const data = downsample(freq, v.barCount);
  const baseR = (Math.min(w, h) / 2) * (v.innerRadius || 0.1);
  const maxR = Math.min(w, h) / 2;
  for (let i = 0; i < v.barCount; i++) {
    const amp = (data[i] / 255) * v.sensitivity;
    const r = baseR + amp * (maxR - baseR);
    const a = (i / v.barCount) * Math.PI * 2 + t * 0.4;
    const px = cx + Math.cos(a) * r;
    const py = cy + Math.sin(a) * r;
    const grd = ctx.createRadialGradient(px, py, 0, px, py, 6);
    grd.addColorStop(0, v.color1);
    grd.addColorStop(1, "rgba(0,0,0,0)");
    ctx.fillStyle = grd;
    ctx.beginPath();
    ctx.arc(px, py, 3 + amp * 5, 0, Math.PI * 2);
    ctx.fill();
  }
}

function drawSpiral(
  ctx: CanvasRenderingContext2D,
  freq: Uint8Array,
  v: VisualizerSettings,
  x: number,
  y: number,
  w: number,
  h: number,
  t: number
) {
  const cx = x + w / 2;
  const cy = y + h / 2;
  const n = v.barCount;
  const data = downsample(freq, n);
  ctx.lineWidth = v.lineWidth;
  const g = ctx.createLinearGradient(x, y, x + w, y + h);
  g.addColorStop(0, v.color1);
  g.addColorStop(1, v.color2);
  ctx.strokeStyle = g;
  ctx.beginPath();
  for (let i = 0; i < n; i++) {
    const amp = (data[i] / 255) * v.sensitivity;
    const r = (i / n) * (Math.min(w, h) / 2) + amp * 12;
    const a = (i / n) * Math.PI * 6 + t * 0.5;
    const px = cx + Math.cos(a) * r;
    const py = cy + Math.sin(a) * r;
    if (i === 0) ctx.moveTo(px, py);
    else ctx.lineTo(px, py);
  }
  ctx.stroke();
}

function drawPetals(
  ctx: CanvasRenderingContext2D,
  freq: Uint8Array,
  v: VisualizerSettings,
  x: number,
  y: number,
  w: number,
  h: number,
  t: number
) {
  const cx = x + w / 2;
  const cy = y + h / 2;
  const data = downsample(freq, v.barCount);
  const baseR = (Math.min(w, h) / 2) * (v.innerRadius || 0.16);
  const maxR = Math.min(w, h) / 2;
  ctx.lineWidth = v.lineWidth;
  for (let i = 0; i < v.barCount; i++) {
    const amp = (data[i] / 255) * v.sensitivity;
    const r = baseR + amp * (maxR - baseR);
    const a = (i / v.barCount) * Math.PI * 2 + t * 0.2;
    const g = ctx.createLinearGradient(
      cx,
      cy,
      cx + Math.cos(a) * r,
      cy + Math.sin(a) * r
    );
    g.addColorStop(0, v.color2);
    g.addColorStop(1, v.color1);
    ctx.strokeStyle = g;
    ctx.beginPath();
    ctx.moveTo(cx, cy);
    ctx.quadraticCurveTo(
      cx + Math.cos(a - 0.1) * r * 0.6,
      cy + Math.sin(a - 0.1) * r * 0.6,
      cx + Math.cos(a) * r,
      cy + Math.sin(a) * r
    );
    ctx.stroke();
  }
}

function drawTunnel(
  ctx: CanvasRenderingContext2D,
  freq: Uint8Array,
  v: VisualizerSettings,
  x: number,
  y: number,
  w: number,
  h: number
) {
  const cx = x + w / 2;
  const cy = y + h / 2;
  const rings = 8;
  const data = downsample(freq, rings);
  for (let i = 0; i < rings; i++) {
    const amp = (data[i] / 255) * v.sensitivity;
    const r = (i + 1) * (Math.min(w, h) / 2 / rings) + amp * 12;
    ctx.lineWidth = v.lineWidth + amp * 6;
    ctx.strokeStyle =
      i % 2 ? `${v.color1}` : `${v.color2}`;
    ctx.globalAlpha = 0.6 + amp * 0.4;
    ctx.beginPath();
    ctx.arc(cx, cy, r, 0, Math.PI * 2);
    ctx.stroke();
  }
  ctx.globalAlpha = 1;
}

function drawPolygon(
  ctx: CanvasRenderingContext2D,
  freq: Uint8Array,
  v: VisualizerSettings,
  x: number,
  y: number,
  w: number,
  h: number,
  t: number
) {
  const sides = Math.max(3, v.barCount);
  const data = downsample(freq, sides);
  const cx = x + w / 2;
  const cy = y + h / 2;
  const baseR = (Math.min(w, h) / 2) * (v.innerRadius || 0.2);
  const maxR = Math.min(w, h) / 2;
  ctx.lineWidth = v.lineWidth;
  const g = ctx.createLinearGradient(x, y, x + w, y + h);
  g.addColorStop(0, v.color1);
  g.addColorStop(1, v.color2);
  ctx.strokeStyle = g;
  ctx.beginPath();
  for (let i = 0; i <= sides; i++) {
    const amp = (data[i % sides] / 255) * v.sensitivity;
    const r = baseR + amp * (maxR - baseR);
    const a = (i / sides) * Math.PI * 2 + t * 0.1;
    const px = cx + Math.cos(a) * r;
    const py = cy + Math.sin(a) * r;
    if (i === 0) ctx.moveTo(px, py);
    else ctx.lineTo(px, py);
  }
  ctx.closePath();
  ctx.stroke();
}

function drawStarburst(
  ctx: CanvasRenderingContext2D,
  freq: Uint8Array,
  v: VisualizerSettings,
  x: number,
  y: number,
  w: number,
  h: number
) {
  const data = downsample(freq, v.barCount);
  const cx = x + w / 2;
  const cy = y + h / 2;
  const baseR = (Math.min(w, h) / 2) * (v.innerRadius || 0.12);
  const maxR = Math.min(w, h) / 2;
  ctx.lineWidth = v.lineWidth;
  ctx.lineCap = "round";
  for (let i = 0; i < v.barCount; i++) {
    const amp = (data[i] / 255) * v.sensitivity;
    const r = baseR + amp * (maxR - baseR);
    const a = (i / v.barCount) * Math.PI * 2;
    const x1 = cx + Math.cos(a) * baseR;
    const y1 = cy + Math.sin(a) * baseR;
    const x2 = cx + Math.cos(a) * r;
    const y2 = cy + Math.sin(a) * r;
    const g = ctx.createLinearGradient(x1, y1, x2, y2);
    g.addColorStop(0, v.color1);
    g.addColorStop(1, v.color2);
    ctx.strokeStyle = g;
    ctx.beginPath();
    ctx.moveTo(x1, y1);
    ctx.lineTo(x2, y2);
    ctx.stroke();
  }
}

function drawRibbon(
  ctx: CanvasRenderingContext2D,
  time: Uint8Array,
  v: VisualizerSettings,
  x: number,
  y: number,
  w: number,
  h: number
) {
  const cy = y + h / 2;
  const step = time.length / w;
  const g = gradient(ctx, x, y, x + w, y, v.color1, v.color2);
  ctx.fillStyle = g;
  ctx.beginPath();
  ctx.moveTo(x, cy);
  for (let i = 0; i < w; i++) {
    const idx = Math.floor(i * step);
    const val = (time[idx] - 128) / 128;
    const py = cy + val * (h / 2) * v.sensitivity;
    ctx.lineTo(x + i, py);
  }
  for (let i = w - 1; i >= 0; i--) {
    const idx = Math.floor(i * step);
    const val = (time[idx] - 128) / 128;
    const py = cy - val * (h / 2) * v.sensitivity;
    ctx.lineTo(x + i, py);
  }
  ctx.closePath();
  ctx.fill();
}
