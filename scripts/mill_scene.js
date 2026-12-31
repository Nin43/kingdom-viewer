'use strict';
/* Референс №2 — «Переполнится?»: барабан с двумя лопастями, внутрь сыпятся
   цветные шары, физика с ударами, в финале всё вываливается наружу.
   720×1280, 30 fps, 49 с. */
const path = require('path');
const { GlobalFonts } = require('../tools2d/node_modules/@napi-rs/canvas');

const W = 720, H = 1280, FPS = 30, DUR = 49.0;
GlobalFonts.registerFromPath(path.resolve(__dirname, '../work/fonts/Montserrat.ttf'), 'Mont');
GlobalFonts.registerFromPath(path.resolve(__dirname, '../work/fonts/BebasNeue-Regular.ttf'), 'Bebas');

const CX = W / 2, CY = H * 0.50, R = 292;
const GAP = 0.22;            // полуугол открытого верха (рад)
const OMEGA = 0.85;          // рад/с вращение лопастей
const GRAV = 950;
const MAX_P = 760;

let state = null;

function initState() {
  state = {
    lastT: 0,
    phi: 0,
    parts: [],
    spawned: 0,
    nextSpawn: 0.6,
    omega: OMEGA,
    burst: false,
  };
  return state;
}

function spawn(state) {
  const hue = (state.parts.length * 47) % 360;
  state.parts.push({
    x: CX + (Math.random() - 0.5) * 60,
    y: CY - R - 40,
    vx: (Math.random() - 0.5) * 60,
    vy: 120 + Math.random() * 80,
    r: 6.0 + Math.random() * 2.6,
    hue, escaped: false,
  });
}

function paddleHit(p, phi, om) {
  // две лопасти: углы phi и phi+PI, от центра до 0.92R
  for (const base of [phi, phi + Math.PI]) {
    const dx = Math.cos(base), dy = Math.sin(base);
    const px = p.x - CX, py = p.y - CY;
    let proj = px * dx + py * dy;
    proj = Math.max(0, Math.min(R * 0.92, proj));
    const cx = CX + dx * proj, cy = CY + dy * proj;
    const nx = p.x - cx, ny = p.y - cy;
    const d = Math.hypot(nx, ny) || 0.001;
    const pad = 7;
    if (d < p.r + pad && proj > 6) {
      const ux = nx / d, uy = ny / d;
      const push = p.r + pad - d;
      p.x += ux * push; p.y += uy * push;
      // скорость точки лопасти
      const svx = -dy * proj * om, svy = dx * proj * om;
      const rel = (p.vx - svx) * ux + (p.vy - svy) * uy;
      if (rel < 0) {
        p.vx -= 1.55 * rel * ux;
        p.vy -= 1.55 * rel * uy;
      }
      p.vx += ux * 40; p.vy += uy * 40;
      p.vx += svx * 0.12; p.vy += svy * 0.12;
    }
  }
}

function stepPhysics(state, dt) {
  state.phi += state.omega * dt;
  const nSub = 2;
  const h = dt / nSub;
  for (let s = 0; s < nSub; s++) {
    for (const p of state.parts) {
      p.vy += GRAV * h;
      p.vx *= 0.999; p.vy *= 0.999;
      p.x += p.vx * h; p.y += p.vy * h;

      paddleHit(p, state.phi, state.omega);

      // стенка круга с открытым верхом
      const dx = p.x - CX, dy = p.y - CY;
      const d = Math.hypot(dx, dy);
      const ang = Math.atan2(dy, dx) + Math.PI / 2; // 0 = вверх
      const inGap = Math.abs(((ang + Math.PI) % (Math.PI * 2)) - Math.PI) < GAP;
      if (!inGap && d > R - p.r) {
        const ux = dx / d, uy = dy / d;
        p.x = CX + ux * (R - p.r);
        p.y = CY + uy * (R - p.r);
        const vn = p.vx * ux + p.vy * uy;
        if (vn > 0) {
          p.vx -= 1.38 * vn * ux;
          p.vy -= 1.38 * vn * uy;
          p.vx *= 0.82; p.vy *= 0.82;
        }
      }
      // пол за пределами барабана
      if (p.y > H - 26) { p.y = H - 26; p.vy *= -0.28; p.vx *= 0.7; }
      if (Math.abs(p.x - CX) > W) p.vx *= -0.5;
    }
    // расталкивание шаров — пространственная сетка
    const arr = state.parts;
    const CELL = 22;
    const grid = new Map();
    for (let i = 0; i < arr.length; i++) {
      const a = arr[i];
      const gx = Math.floor(a.x / CELL), gy = Math.floor(a.y / CELL);
      const k = gx * 100003 + gy;
      let cell = grid.get(k);
      if (!cell) { cell = []; grid.set(k, cell); }
      cell.push(i);
    }
    for (let i = 0; i < arr.length; i++) {
      const a = arr[i];
      const gx = Math.floor(a.x / CELL), gy = Math.floor(a.y / CELL);
      for (let ox = -1; ox <= 1; ox++) {
        for (let oy = -1; oy <= 1; oy++) {
          const cell = grid.get((gx + ox) * 100003 + (gy + oy));
          if (!cell) continue;
          for (const j of cell) {
            if (j <= i) continue;
            const b = arr[j];
            const dx = b.x - a.x, dy = b.y - a.y;
            const rr = a.r + b.r;
            const d2 = dx * dx + dy * dy;
            if (d2 > 0.0001 && d2 < rr * rr) {
              const d = Math.sqrt(d2);
              const ux = dx / d, uy = dy / d;
              const push = (rr - d) * 0.5;
              a.x -= ux * push; a.y -= uy * push;
              b.x += ux * push; b.y += uy * push;
              const rel = (b.vx - a.vx) * ux + (b.vy - a.vy) * uy;
              if (rel < 0) {
                const imp = rel * 0.5;
                a.vx += ux * imp; a.vy += uy * imp;
                b.vx -= ux * imp; b.vy -= uy * imp;
                const fr = 0.86;
                a.vx *= fr; a.vy *= fr; b.vx *= fr; b.vy *= fr;
              }
            }
          }
        }
      }
    }
  }
}

function drawFrame(ctx, t, st) {
  const state_ = st || state;
  while (state_.lastT + 1 / FPS <= t + 1e-9) {
    // спавн
    if (state_.lastT < 42 && state_.parts.length < MAX_P && state_.lastT >= state_.nextSpawn) {
      spawn(state_);
      state_.spawned++;
      const rate = state_.lastT < 6 ? 0.10 : state_.lastT < 18 ? 0.05 : state_.lastT < 32 ? 0.035 : 0.03;
      state_.nextSpawn = state_.lastT + rate;
    }
    const T = state_.lastT;
    state_.omega = T < 40 ? OMEGA : Math.min(2.9, OMEGA + (T - 40) * 0.42);
    if (!state_.burst && T > 45.6) {
      state_.burst = true;
      for (const p of state_.parts) {
        const dx = p.x - CX, dy = p.y - CY, d = Math.hypot(dx, dy) || 1;
        const sp = 380 + Math.random() * 620;
        p.vx += (dx / d) * sp + (Math.random() - 0.5) * 200;
        p.vy += (dy / d) * sp - 260 - Math.random() * 300;
      }
    }
    stepPhysics(state_, 1 / FPS);
    state_.lastT += 1 / FPS;
  }

  ctx.fillStyle = '#0a0612';
  ctx.fillRect(0, 0, W, H);
  const bg = ctx.createRadialGradient(CX, CY, 60, CX, CY, H * 0.75);
  bg.addColorStop(0, 'rgba(48,26,70,0.85)');
  bg.addColorStop(1, 'rgba(6,4,12,0)');
  ctx.fillStyle = bg;
  ctx.fillRect(0, 0, W, H);

  // барабан
  ctx.save();
  ctx.strokeStyle = 'rgba(150,170,210,0.22)';
  ctx.lineWidth = 10;
  ctx.beginPath();
  ctx.arc(CX, CY, R, -Math.PI / 2 + GAP, -Math.PI / 2 - GAP + Math.PI * 2);
  ctx.stroke();
  // лопасти
  for (const base of [state_.phi, state_.phi + Math.PI]) {
    ctx.strokeStyle = 'rgba(170,190,225,0.30)';
    ctx.lineWidth = 14;
    ctx.beginPath();
    ctx.moveTo(CX, CY);
    ctx.lineTo(CX + Math.cos(base) * R * 0.92, CY + Math.sin(base) * R * 0.92);
    ctx.stroke();
  }
  ctx.restore();

  // шары
  for (const p of state_.parts) {
    ctx.fillStyle = `hsl(${p.hue},85%,62%)`;
    ctx.beginPath();
    ctx.arc(p.x, p.y, p.r, 0, Math.PI * 2);
    ctx.fill();
    ctx.fillStyle = `hsla(${p.hue},95%,85%,0.75)`;
    ctx.beginPath();
    ctx.arc(p.x - p.r * 0.3, p.y - p.r * 0.35, p.r * 0.35, 0, Math.PI * 2);
    ctx.fill();
  }

  // счётчики и заголовок
  ctx.textAlign = 'center';
  ctx.font = '700 54px Bebas';
  ctx.fillStyle = 'rgba(236,242,255,0.92)';
  ctx.fillText('ПЕРЕПОЛНИТСЯ?', CX, 96);
  ctx.font = '500 18px Mont';
  ctx.fillStyle = 'rgba(205,222,255,0.62)';
  ctx.fillText('каждый удар закидывает ещё один шар', CX, 130);

  ctx.font = '600 26px Mont';
  ctx.fillStyle = 'rgba(236,244,255,0.95)';
  const pct = Math.min(100, Math.round(state_.parts.length / MAX_P * 100));
  ctx.textAlign = 'left';
  ctx.fillText('шаров: ' + state_.parts.length, 42, H - 54);
  ctx.textAlign = 'right';
  ctx.fillStyle = pct >= 100 ? 'rgba(255,130,130,1)' : 'rgba(236,244,255,0.95)';
  ctx.fillText('заполнено: ' + pct + '%', W - 42, H - 54);

  const vg = ctx.createRadialGradient(CX, CY, 260, CX, CY, H * 0.8);
  vg.addColorStop(0, 'rgba(0,0,0,0)');
  vg.addColorStop(1, 'rgba(0,0,0,0.6)');
  ctx.fillStyle = vg;
  ctx.fillRect(0, 0, W, H);

  if (t < 0.7) { ctx.fillStyle = `rgba(0,0,0,${1 - t / 0.7})`; ctx.fillRect(0, 0, W, H); }
  if (t > DUR - 0.9) { ctx.fillStyle = `rgba(0,0,0,${(t - (DUR - 0.9)) / 0.9})`; ctx.fillRect(0, 0, W, H); }
}

module.exports = { drawFrame, initState, W, H, FPS, DUR, manualStep: true };
