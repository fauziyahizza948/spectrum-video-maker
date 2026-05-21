import type { EffectInstance, EffectType } from "../../types";

interface Particle {
  x: number;
  y: number;
  vx: number;
  vy: number;
  size: number;
  life: number;
  maxLife: number;
  rotation: number;
  vr: number;
  alpha: number;
}

interface EffectState {
  particles: Particle[];
  spawnCarry: number;
}

const states = new Map<string, EffectState>();

function getState(id: string): EffectState {
  let s = states.get(id);
  if (!s) {
    s = { particles: [], spawnCarry: 0 };
    states.set(id, s);
  }
  return s;
}

export function resetEffectStates() {
  states.clear();
}

export function drawEffect(
  ctx: CanvasRenderingContext2D,
  e: EffectInstance,
  width: number,
  height: number,
  dt: number,
  bass: number
) {
  if (!e.visible) return;
  const s = getState(e.id);
  const spawnRate = baseSpawnRate(e.type) * e.intensity;
  s.spawnCarry += spawnRate * dt;
  const spawn = Math.floor(s.spawnCarry);
  s.spawnCarry -= spawn;
  for (let i = 0; i < spawn; i++) {
    s.particles.push(spawnParticle(e, width, height));
  }

  const speedMul = e.speed;
  for (let i = s.particles.length - 1; i >= 0; i--) {
    const p = s.particles[i];
    p.life += dt;
    p.x += p.vx * dt * 60 * speedMul;
    p.y += p.vy * dt * 60 * speedMul;
    p.rotation += p.vr * dt;
    if (
      p.life >= p.maxLife ||
      p.x < -50 ||
      p.x > width + 50 ||
      p.y > height + 50 ||
      p.y < -200
    ) {
      s.particles.splice(i, 1);
    }
  }

  // limit
  const maxParticles = maxFor(e.type);
  if (s.particles.length > maxParticles) {
    s.particles.splice(0, s.particles.length - maxParticles);
  }

  ctx.save();
  ctx.globalAlpha = e.opacity;
  for (const p of s.particles) {
    const fade =
      Math.min(1, p.life / 0.3) * Math.min(1, (p.maxLife - p.life) / 0.4);
    ctx.globalAlpha = e.opacity * p.alpha * fade;
    drawParticle(ctx, e.type, p, e.color, bass);
  }
  ctx.restore();

  if (e.type === "lightning") {
    drawLightning(ctx, width, height, e, dt, bass);
  }
  if (e.type === "lightbeams") {
    drawLightBeams(ctx, width, height, e);
  }
  if (e.type === "fog") {
    drawFog(ctx, width, height, e);
  }
}

function baseSpawnRate(t: EffectType): number {
  switch (t) {
    case "rain":
      return 220;
    case "heavy-rain":
      return 540;
    case "snow":
      return 60;
    case "heavy-snow":
      return 140;
    case "smoke":
      return 20;
    case "fog":
      return 0;
    case "fireflies":
      return 12;
    case "bubbles":
      return 22;
    case "leaves":
      return 12;
    case "petals":
      return 16;
    case "stars":
      return 18;
    case "sparkles":
      return 80;
    case "confetti":
      return 60;
    case "fire":
      return 120;
    case "embers":
      return 50;
    case "hearts":
      return 14;
    case "dust":
      return 30;
    default:
      return 20;
  }
}

function maxFor(t: EffectType): number {
  switch (t) {
    case "rain":
      return 600;
    case "heavy-rain":
      return 1200;
    case "fire":
      return 350;
    case "sparkles":
      return 400;
    case "confetti":
      return 600;
    case "fireflies":
      return 120;
    case "stars":
      return 250;
    default:
      return 350;
  }
}

function spawnParticle(
  e: EffectInstance,
  w: number,
  h: number
): Particle {
  const rand = (a: number, b: number) => a + Math.random() * (b - a);
  switch (e.type) {
    case "rain":
    case "heavy-rain":
      return {
        x: rand(-50, w + 50),
        y: rand(-100, -10),
        vx: rand(-0.5, 0.5),
        vy: rand(14, 22),
        size: rand(1, 2.5),
        life: 0,
        maxLife: 3,
        rotation: 0,
        vr: 0,
        alpha: rand(0.6, 1),
      };
    case "snow":
    case "heavy-snow":
      return {
        x: rand(0, w),
        y: rand(-50, -5),
        vx: rand(-0.4, 0.4),
        vy: rand(0.6, 1.8),
        size: rand(2, 5),
        life: 0,
        maxLife: 12,
        rotation: 0,
        vr: rand(-1, 1),
        alpha: rand(0.7, 1),
      };
    case "smoke":
      return {
        x: rand(0, w),
        y: h + rand(0, 20),
        vx: rand(-0.4, 0.4),
        vy: rand(-1.2, -0.5),
        size: rand(40, 80),
        life: 0,
        maxLife: 4,
        rotation: rand(0, Math.PI * 2),
        vr: rand(-0.3, 0.3),
        alpha: rand(0.2, 0.5),
      };
    case "fireflies":
      return {
        x: rand(0, w),
        y: rand(0, h),
        vx: rand(-0.6, 0.6),
        vy: rand(-0.6, 0.6),
        size: rand(2, 4),
        life: 0,
        maxLife: 5,
        rotation: 0,
        vr: 0,
        alpha: rand(0.5, 1),
      };
    case "bubbles":
      return {
        x: rand(0, w),
        y: h + rand(0, 50),
        vx: rand(-0.3, 0.3),
        vy: rand(-2, -0.8),
        size: rand(6, 22),
        life: 0,
        maxLife: 8,
        rotation: 0,
        vr: 0,
        alpha: rand(0.4, 0.8),
      };
    case "leaves":
    case "petals":
      return {
        x: rand(-50, w),
        y: rand(-60, -10),
        vx: rand(-0.5, 1.5),
        vy: rand(0.8, 2.4),
        size: rand(8, 18),
        life: 0,
        maxLife: 8,
        rotation: rand(0, Math.PI * 2),
        vr: rand(-2, 2),
        alpha: rand(0.7, 1),
      };
    case "stars":
      return {
        x: rand(0, w),
        y: rand(0, h),
        vx: 0,
        vy: 0,
        size: rand(0.8, 2.2),
        life: 0,
        maxLife: 10,
        rotation: 0,
        vr: 0,
        alpha: rand(0.4, 1),
      };
    case "sparkles":
      return {
        x: rand(0, w),
        y: rand(0, h),
        vx: rand(-0.4, 0.4),
        vy: rand(-0.4, 0.4),
        size: rand(1.5, 3.5),
        life: 0,
        maxLife: 1.2,
        rotation: 0,
        vr: 0,
        alpha: 1,
      };
    case "confetti":
      return {
        x: rand(0, w),
        y: rand(-100, -10),
        vx: rand(-2, 2),
        vy: rand(2, 5),
        size: rand(5, 10),
        life: 0,
        maxLife: 4,
        rotation: rand(0, Math.PI * 2),
        vr: rand(-6, 6),
        alpha: 1,
      };
    case "fire":
      return {
        x: rand(w * 0.1, w * 0.9),
        y: h + rand(0, 10),
        vx: rand(-0.6, 0.6),
        vy: rand(-4, -2),
        size: rand(10, 30),
        life: 0,
        maxLife: 1.6,
        rotation: 0,
        vr: 0,
        alpha: 1,
      };
    case "embers":
      return {
        x: rand(0, w),
        y: h + rand(0, 10),
        vx: rand(-0.6, 0.6),
        vy: rand(-3, -1),
        size: rand(1.5, 3),
        life: 0,
        maxLife: 2.5,
        rotation: 0,
        vr: 0,
        alpha: rand(0.6, 1),
      };
    case "hearts":
      return {
        x: rand(0, w),
        y: h + rand(0, 30),
        vx: rand(-0.4, 0.4),
        vy: rand(-1.6, -0.8),
        size: rand(10, 22),
        life: 0,
        maxLife: 5,
        rotation: 0,
        vr: rand(-1, 1),
        alpha: 1,
      };
    case "dust":
      return {
        x: rand(0, w),
        y: rand(0, h),
        vx: rand(-0.2, 0.2),
        vy: rand(-0.2, 0.2),
        size: rand(1, 2.5),
        life: 0,
        maxLife: 6,
        rotation: 0,
        vr: 0,
        alpha: rand(0.2, 0.6),
      };
    default:
      return {
        x: rand(0, w),
        y: rand(0, h),
        vx: 0,
        vy: 0,
        size: 2,
        life: 0,
        maxLife: 1,
        rotation: 0,
        vr: 0,
        alpha: 1,
      };
  }
}

function drawParticle(
  ctx: CanvasRenderingContext2D,
  type: EffectType,
  p: Particle,
  color: string,
  bass: number
) {
  switch (type) {
    case "rain":
    case "heavy-rain":
      ctx.strokeStyle = color;
      ctx.lineWidth = p.size;
      ctx.beginPath();
      ctx.moveTo(p.x, p.y);
      ctx.lineTo(p.x - p.vx * 2, p.y - p.vy * 1.2);
      ctx.stroke();
      break;
    case "snow":
    case "heavy-snow":
      ctx.fillStyle = color;
      ctx.beginPath();
      ctx.arc(p.x, p.y, p.size, 0, Math.PI * 2);
      ctx.fill();
      break;
    case "smoke": {
      const g = ctx.createRadialGradient(p.x, p.y, 0, p.x, p.y, p.size);
      g.addColorStop(0, color);
      g.addColorStop(1, "rgba(0,0,0,0)");
      ctx.fillStyle = g;
      ctx.beginPath();
      ctx.arc(p.x, p.y, p.size, 0, Math.PI * 2);
      ctx.fill();
      break;
    }
    case "fireflies": {
      const flick = 0.6 + Math.sin(p.life * 5) * 0.4;
      const g = ctx.createRadialGradient(
        p.x,
        p.y,
        0,
        p.x,
        p.y,
        p.size * 6 * flick
      );
      g.addColorStop(0, color);
      g.addColorStop(1, "rgba(0,0,0,0)");
      ctx.fillStyle = g;
      ctx.beginPath();
      ctx.arc(p.x, p.y, p.size * 6 * flick, 0, Math.PI * 2);
      ctx.fill();
      ctx.fillStyle = color;
      ctx.beginPath();
      ctx.arc(p.x, p.y, p.size, 0, Math.PI * 2);
      ctx.fill();
      break;
    }
    case "bubbles":
      ctx.strokeStyle = color;
      ctx.lineWidth = 1;
      ctx.beginPath();
      ctx.arc(p.x, p.y, p.size, 0, Math.PI * 2);
      ctx.stroke();
      break;
    case "leaves":
    case "petals":
      ctx.save();
      ctx.translate(p.x, p.y);
      ctx.rotate(p.rotation);
      ctx.fillStyle = color;
      ctx.beginPath();
      ctx.ellipse(0, 0, p.size, p.size * 0.5, 0, 0, Math.PI * 2);
      ctx.fill();
      ctx.restore();
      break;
    case "stars":
      ctx.fillStyle = color;
      ctx.globalAlpha *= 0.6 + Math.sin(p.life * 2 + p.x) * 0.4;
      ctx.beginPath();
      ctx.arc(p.x, p.y, p.size, 0, Math.PI * 2);
      ctx.fill();
      break;
    case "sparkles":
      ctx.fillStyle = color;
      ctx.beginPath();
      ctx.moveTo(p.x, p.y - p.size);
      ctx.lineTo(p.x + p.size * 0.4, p.y - p.size * 0.4);
      ctx.lineTo(p.x + p.size, p.y);
      ctx.lineTo(p.x + p.size * 0.4, p.y + p.size * 0.4);
      ctx.lineTo(p.x, p.y + p.size);
      ctx.lineTo(p.x - p.size * 0.4, p.y + p.size * 0.4);
      ctx.lineTo(p.x - p.size, p.y);
      ctx.lineTo(p.x - p.size * 0.4, p.y - p.size * 0.4);
      ctx.closePath();
      ctx.fill();
      break;
    case "confetti":
      ctx.save();
      ctx.translate(p.x, p.y);
      ctx.rotate(p.rotation);
      ctx.fillStyle = color;
      ctx.fillRect(-p.size / 2, -p.size / 4, p.size, p.size / 2);
      ctx.restore();
      break;
    case "fire": {
      const g = ctx.createRadialGradient(p.x, p.y, 0, p.x, p.y, p.size);
      g.addColorStop(0, "#fff7c2");
      g.addColorStop(0.3, color);
      g.addColorStop(1, "rgba(0,0,0,0)");
      ctx.fillStyle = g;
      ctx.beginPath();
      ctx.arc(p.x, p.y, p.size * (1 + bass * 0.3), 0, Math.PI * 2);
      ctx.fill();
      break;
    }
    case "embers": {
      ctx.fillStyle = color;
      ctx.beginPath();
      ctx.arc(p.x, p.y, p.size, 0, Math.PI * 2);
      ctx.fill();
      break;
    }
    case "hearts":
      ctx.save();
      ctx.translate(p.x, p.y);
      ctx.scale(p.size / 14, p.size / 14);
      ctx.fillStyle = color;
      ctx.beginPath();
      ctx.moveTo(0, 4);
      ctx.bezierCurveTo(0, 0, -6, 0, -6, -4);
      ctx.bezierCurveTo(-6, -8, 0, -8, 0, -4);
      ctx.bezierCurveTo(0, -8, 6, -8, 6, -4);
      ctx.bezierCurveTo(6, 0, 0, 0, 0, 4);
      ctx.fill();
      ctx.restore();
      break;
    case "dust":
      ctx.fillStyle = color;
      ctx.beginPath();
      ctx.arc(p.x, p.y, p.size, 0, Math.PI * 2);
      ctx.fill();
      break;
    default:
      ctx.fillStyle = color;
      ctx.beginPath();
      ctx.arc(p.x, p.y, p.size, 0, Math.PI * 2);
      ctx.fill();
  }
}

interface LightningState {
  nextStrike: number;
  flash: number;
}
const lightning = new Map<string, LightningState>();

function drawLightning(
  ctx: CanvasRenderingContext2D,
  w: number,
  h: number,
  e: EffectInstance,
  dt: number,
  _bass: number
) {
  let s = lightning.get(e.id);
  if (!s) {
    s = { nextStrike: 1 + Math.random() * 3, flash: 0 };
    lightning.set(e.id, s);
  }
  s.nextStrike -= dt * e.speed;
  if (s.flash > 0) {
    s.flash -= dt * 3;
    ctx.fillStyle = `${e.color}`;
    ctx.globalAlpha = Math.max(0, s.flash) * 0.7 * e.opacity;
    ctx.fillRect(0, 0, w, h);
    ctx.globalAlpha = 1;
  }
  if (s.nextStrike <= 0) {
    s.flash = 1;
    s.nextStrike = (2 + Math.random() * 5) / Math.max(0.2, e.intensity);
    ctx.strokeStyle = e.color;
    ctx.lineWidth = 2;
    ctx.globalAlpha = e.opacity;
    let x = Math.random() * w;
    let y = 0;
    ctx.beginPath();
    ctx.moveTo(x, y);
    while (y < h) {
      x += (Math.random() - 0.5) * 60;
      y += 10 + Math.random() * 30;
      ctx.lineTo(x, y);
    }
    ctx.stroke();
    ctx.globalAlpha = 1;
  }
}

function drawLightBeams(
  ctx: CanvasRenderingContext2D,
  w: number,
  h: number,
  e: EffectInstance
) {
  ctx.save();
  ctx.globalCompositeOperation = "lighter";
  const cx = w * 0.5;
  const cy = -h * 0.2;
  const count = Math.max(3, Math.floor(8 * e.intensity));
  for (let i = 0; i < count; i++) {
    const a = (i / count) * 0.4 + 0.2;
    ctx.beginPath();
    ctx.moveTo(cx - 60, cy);
    ctx.lineTo(cx + 60, cy);
    ctx.lineTo(cx + a * w * 1.2, h);
    ctx.lineTo(cx - a * w * 1.2, h);
    ctx.closePath();
    const g = ctx.createLinearGradient(cx, cy, cx, h);
    g.addColorStop(0, e.color);
    g.addColorStop(1, "rgba(0,0,0,0)");
    ctx.fillStyle = g;
    ctx.globalAlpha = 0.06 * e.intensity * e.opacity;
    ctx.fill();
  }
  ctx.restore();
}

function drawFog(
  ctx: CanvasRenderingContext2D,
  w: number,
  h: number,
  e: EffectInstance
) {
  ctx.save();
  for (let i = 0; i < 3; i++) {
    const g = ctx.createLinearGradient(0, h * 0.4 + i * 80, 0, h);
    g.addColorStop(0, "rgba(0,0,0,0)");
    g.addColorStop(1, e.color);
    ctx.fillStyle = g;
    ctx.globalAlpha = e.opacity * 0.5 * e.intensity;
    ctx.fillRect(0, h * 0.4 + i * 60, w, h);
  }
  ctx.restore();
}
