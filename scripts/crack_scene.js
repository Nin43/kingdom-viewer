'use strict';
/* Референс №4 (B) — «Сколько выдержит стекло»: стеклянная плита, каждый удар —
   длинная трещина, счётчик осколков 13 → 1 193, в финале плита рассыпается.
   720×1280, 30 fps, 28.65 с. */
const path = require('path');
const { GlobalFonts } = require('../tools2d/node_modules/@napi-rs/canvas');

const W = 720, H = 1280, FPS = 30, DUR = 28.65;
GlobalFonts.registerFromPath(path.resolve(__dirname, '../work/fonts/Montserrat.ttf'), 'Mont');
GlobalFonts.registerFromPath(path.resolve(__dirname, '../work/fonts/BebasNeue-Regular.ttf'), 'Bebas');

// плита
const PX0 = 118, PY0 = 392, PX1 = 602, PY1 = 876;
const PCX = (PX0 + PX1) / 2, PCY = (PY0 + PY1) / 2;
const PW = PX1 - PX0, PH = PY1 - PY0;

const T_SH = 25.35;        // рассыпание
const MAX_PIECES = 1193;

function mulberry32(a) {
  return function () {
    a |= 0; a = (a + 0x6D2B79F5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

/* узел-«арматура» из белых трубок */
const ARMATURE = [
  [-86, -34], [-34, 62], [78, -18],
];

function edgePoint(rnd) {
  const per = 2 * (PW + PH);
  let s = rnd() * per;
  if (s < PW) return [PX0 + s, PY0];
  s -= PW;
  if (s < PH) return [PX1, PY0 + s];
  s -= PH;
  if (s < PW) return [PX1 - s, PY1];
  s -= PW;
  return [PX0, PY1 - s];
}

function makeCuts() {
  const rnd = mulberry32(20261231);
  const cuts = [];
  const nodeA = [PCX + ARMATURE[0][0], PCY + ARMATURE[0][1]];
  const nodeB = [PCX + ARMATURE[2][0], PCY + ARMATURE[2][1]];
  for (let i = 0; i < 1500; i++) {
    const mode = rnd();
    if (mode < 0.46) {
      // линия через узел арматуры
      const node = rnd() < 0.5 ? nodeA : nodeB;
      const a = rnd() * Math.PI * 2;
      const L = 1400;
      const p0 = [node[0] - Math.cos(a) * L, node[1] - Math.sin(a) * L];
      const p1 = [node[0] + Math.cos(a) * L, node[1] + Math.sin(a) * L];
      cuts.push({ pts: clipRect(p0, p1), heat: 1 });
    } else if (mode < 0.82) {
      // случайная хорда целиком внутри плиты
      const a = edgePoint(rnd), b = edgePoint(rnd);
      cuts.push({ pts: [a, b], heat: 0.7 });
    } else {
      // ломаная из трёх отрезков
      const a = edgePoint(rnd);
      const ang = rnd() * Math.PI * 2;
      const mid = [a[0] + Math.cos(ang) * (80 + rnd() * 260), a[1] + Math.sin(ang) * (80 + rnd() * 260)];
      const ang2 = ang + (rnd() - 0.5) * 1.1;
      const b = edgePoint(rnd);
      const seg = clipPoly([a, mid, b]);
      if (seg) cuts.push({ pts: seg, heat: 0.85 });
    }
  }
  return cuts;
}

function clipPoly(pts) {
  // складываем отсечённые куски в одну ломаную (через «мост» не рисуем: возвращаем первый кусок)
  const out = [];
  for (let i = 0; i + 1 < pts.length; i++) {
    const seg = clipRect(pts[i], pts[i + 1]);
    if (seg) out.push(seg[0], seg[1]);
  }
  return out.length >= 2 ? out : null;
}

function clipRect(p0, p1) {
  // отсечение отрезка прямоугольником (Liang–Barsky)
  let t0 = 0, t1 = 1;
  const dx = p1[0] - p0[0], dy = p1[1] - p0[1];
  const p = [-dx, dx, -dy, dy];
  const q = [p0[0] - PX0, PX1 - p0[0], p0[1] - PY0, PY1 - p0[1]];
  for (let i = 0; i < 4; i++) {
    if (p[i] === 0) { if (q[i] < 0) return null; continue; }
    const r = q[i] / p[i];
    if (p[i] < 0) { if (r > t1) return null; if (r > t0) t0 = r; }
    else { if (r < t0) return null; if (r < t1) t1 = r; }
  }
  return [[p0[0] + t0 * dx, p0[1] + t0 * dy], [p0[0] + t1 * dx, p0[1] + t1 * dy]];
}

function makeShards() {
  const rnd = mulberry32(777);
  const shards = [];
  for (let i = 0; i < 170; i++) {
    const cx = PX0 + rnd() * PW, cy = PY0 + rnd() * PH;
    const r = 10 + rnd() * 46;
    const pts = [];
    const n = 3 + Math.floor(rnd() * 2);
    for (let k = 0; k < n; k++) {
      const a = (k / n) * Math.PI * 2 + rnd() * 0.6;
      pts.push([Math.cos(a) * r * (0.6 + rnd() * 0.7), Math.sin(a) * r * (0.6 + rnd() * 0.7)]);
    }
    const dx = cx - PCX, dy = cy - PCY, d = Math.hypot(dx, dy) || 1;
    shards.push({
      cx, cy, pts,
      vx: (dx / d) * (60 + rnd() * 420) + (rnd() - 0.5) * 90,
      vy: (dy / d) * (60 + rnd() * 420) - 60 - rnd() * 140,
      rot: (rnd() - 0.5) * 6, spin: (rnd() - 0.5) * 5,
    });
  }
  return shards;
}

function pieceCount(t) {
  if (t < 1.0) return 13;
  const p = Math.min(1, (t - 1.0) / (T_SH - 0.55 - 1.0));
  return Math.round(13 + (MAX_PIECES - 13) * Math.pow(p, 2.15));
}

let state = null;
function initState() {
  state = { lastT: 0, cuts: makeCuts(), shards: makeShards() };
  return state;
}

function drawFrame(ctx, t, st) {
  const S = st || state;
  const nCuts = Math.min(S.cuts.length, pieceCount(t));
  const shattered = t >= T_SH;

  ctx.fillStyle = '#05070c';
  ctx.fillRect(0, 0, W, H);
  const bg = ctx.createRadialGradient(PCX, PCY, 60, PCX, PCY, H * 0.8);
  bg.addColorStop(0, 'rgba(24,30,44,0.85)');
  bg.addColorStop(1, 'rgba(3,4,8,0)');
  ctx.fillStyle = bg;
  ctx.fillRect(0, 0, W, H);

  const flash = shattered ? Math.max(0, 1 - (t - T_SH) / 0.45) : 0;

  // подложка стекла
  if (!shattered) {
    const g = ctx.createLinearGradient(PX0, PY0, PX1, PY1);
    g.addColorStop(0, 'rgba(40,52,74,0.55)');
    g.addColorStop(0.5, 'rgba(18,24,36,0.75)');
    g.addColorStop(1, 'rgba(34,44,64,0.5)');
    ctx.fillStyle = g;
    ctx.fillRect(PX0, PY0, PW, PH);
    const gl = ctx.createRadialGradient(PCX - 60, PCY - 80, 20, PCX, PCY, PW * 0.8);
    gl.addColorStop(0, 'rgba(140,180,230,0.14)');
    gl.addColorStop(1, 'rgba(140,180,230,0)');
    ctx.fillStyle = gl;
    ctx.fillRect(PX0, PY0, PW, PH);
  } else {
    const core = ctx.createRadialGradient(PCX, PCY, 10, PCX, PCY, 210);
    core.addColorStop(0, `rgba(225,240,255,${0.30 + 0.35 * flash})`);
    core.addColorStop(0.45, 'rgba(150,195,255,0.12)');
    core.addColorStop(1, 'rgba(120,170,240,0)');
    ctx.fillStyle = core;
    ctx.fillRect(PCX - 210, PCY - 210, 420, 420);
    const gl = ctx.createRadialGradient(PCX, PCY, 20, PCX, PCY, PW * 0.75);
    gl.addColorStop(0, `rgba(150,195,255,${0.20 + 0.5 * flash})`);
    gl.addColorStop(1, 'rgba(20,30,46,0)');
    ctx.fillStyle = gl;
    ctx.fillRect(PX0 - 60, PY0 - 60, PW + 120, PH + 120);
  }

  // трещины
  if (!shattered) {
    ctx.save();
    ctx.lineCap = 'round';
    ctx.strokeStyle = 'rgba(198,222,255,0.42)';
    ctx.lineWidth = 1.15;
    ctx.beginPath();
    for (let i = 0; i < nCuts; i++) {
      const c = S.cuts[i];
      if (!c.pts) continue;
      ctx.moveTo(c.pts[0][0], c.pts[0][1]);
      for (let k = 1; k < c.pts.length; k++) ctx.lineTo(c.pts[k][0], c.pts[k][1]);
    }
    ctx.stroke();
    // свежие трещины — с бликом
    const fresh = Math.max(0, nCuts - 34);
    ctx.strokeStyle = 'rgba(225,240,255,0.9)';
    ctx.lineWidth = 1.5;
    ctx.shadowColor = 'rgba(170,210,255,0.9)';
    ctx.shadowBlur = 9;
    ctx.beginPath();
    for (let i = fresh; i < nCuts; i++) {
      const c = S.cuts[i];
      if (!c.pts) continue;
      ctx.moveTo(c.pts[0][0], c.pts[0][1]);
      for (let k = 1; k < c.pts.length; k++) ctx.lineTo(c.pts[k][0], c.pts[k][1]);
    }
    ctx.stroke();
    ctx.restore();
  } else {
    // осколки разлетаются
    const dt = t - T_SH;
    ctx.save();
    for (const s of S.shards) {
      const x = s.cx + s.vx * dt;
      const y = s.cy + s.vy * dt + 0.5 * 780 * dt * dt;
      const rot = s.rot + s.spin * dt;
      ctx.save();
      ctx.translate(x, y);
      ctx.rotate(rot);
      ctx.beginPath();
      ctx.moveTo(s.pts[0][0], s.pts[0][1]);
      for (let i = 1; i < s.pts.length; i++) ctx.lineTo(s.pts[i][0], s.pts[i][1]);
      ctx.closePath();
      ctx.fillStyle = 'rgba(150,190,240,0.16)';
      ctx.fill();
      ctx.strokeStyle = 'rgba(205,228,255,0.55)';
      ctx.lineWidth = 1.1;
      ctx.stroke();
      ctx.restore();
    }
    ctx.restore();
  }

  // арматура (белая изогнутая трубка) — остаётся после рассыпания
  const armAngle = 0.05 * Math.sin(t * 0.6) + (shattered ? (t - T_SH) * 0.10 : 0);
  const armScale = shattered ? 1 + Math.min(0.16, (t - T_SH) * 0.06) : 1;
  ctx.save();
  ctx.translate(PCX, PCY);
  ctx.rotate(armAngle);
  ctx.scale(armScale, armScale);
  ctx.lineCap = 'round';
  ctx.shadowColor = 'rgba(210,232,255,0.95)';
  ctx.shadowBlur = shattered ? 26 : 16;
  ctx.strokeStyle = 'rgba(246,250,255,0.98)';
  ctx.lineWidth = 8;
  ctx.beginPath();
  ctx.moveTo(ARMATURE[0][0], ARMATURE[0][1]);
  ctx.lineTo(ARMATURE[1][0], ARMATURE[1][1]);
  ctx.lineTo(ARMATURE[2][0], ARMATURE[2][1]);
  ctx.stroke();
  ctx.shadowBlur = 22;
  ctx.fillStyle = 'rgba(255,255,255,0.98)';
  for (const p of [ARMATURE[0], ARMATURE[1], ARMATURE[2]]) {
    ctx.beginPath(); ctx.arc(p[0], p[1], 6.5, 0, Math.PI * 2); ctx.fill();
  }
  ctx.restore();

  // блики-звёздочки на стекле
  if (!shattered) {
    const sparkle = [[0.28, 0.34], [0.66, 0.22], [0.52, 0.78], [0.22, 0.68]];
    for (let i = 0; i < sparkle.length; i++) {
      const sx = PX0 + sparkle[i][0] * PW, sy = PY0 + sparkle[i][1] * PH;
      const a = 0.35 + 0.3 * Math.sin(t * 1.6 + i * 1.7);
      const rg = ctx.createRadialGradient(sx, sy, 0, sx, sy, 16);
      rg.addColorStop(0, `rgba(235,245,255,${a})`);
      rg.addColorStop(1, 'rgba(235,245,255,0)');
      ctx.fillStyle = rg;
      ctx.beginPath(); ctx.arc(sx, sy, 16, 0, Math.PI * 2); ctx.fill();
    }
  }

  // рамка плиты
  if (!shattered) {
    ctx.save();
    ctx.shadowColor = 'rgba(190,220,255,0.75)';
    ctx.shadowBlur = 20;
    ctx.strokeStyle = 'rgba(238,246,255,0.95)';
    ctx.lineWidth = 2.2;
    ctx.strokeRect(PX0, PY0, PW, PH);
    ctx.restore();
  }

  // подписи
  ctx.textAlign = 'left';
  ctx.font = '600 17px Mont';
  ctx.fillStyle = 'rgba(236,243,255,0.9)';
  ctx.fillText('Every hit is a cut.', PX0, 232);
  ctx.fillText('When does it fall apart?', PX0, 258);

  const pc = pieceCount(t);
  ctx.textAlign = 'center';
  ctx.font = '700 54px Bebas';
  ctx.fillStyle = shattered ? 'rgba(255,214,110,0.98)' : 'rgba(246,250,255,0.97)';
  ctx.fillText(pc.toLocaleString('en-US') + ' pieces', PCX, 372);

  if (flash > 0) {
    ctx.fillStyle = `rgba(200,225,255,${0.28 * flash})`;
    ctx.fillRect(0, 0, W, H);
  }

  // виньетка
  const vg = ctx.createRadialGradient(PCX, PCY, 260, PCX, PCY, H * 0.78);
  vg.addColorStop(0, 'rgba(0,0,0,0)');
  vg.addColorStop(1, 'rgba(0,0,0,0.6)');
  ctx.fillStyle = vg;
  ctx.fillRect(0, 0, W, H);

  if (t < 0.6) { ctx.fillStyle = `rgba(0,0,0,${1 - t / 0.6})`; ctx.fillRect(0, 0, W, H); }
  if (t > DUR - 1.0) { ctx.fillStyle = `rgba(0,0,0,${(t - (DUR - 1.0)) / 1.0})`; ctx.fillRect(0, 0, W, H); }
}

module.exports = { drawFrame, initState, W, H, FPS, DUR, manualStep: true, pieceCount, T_SH };
