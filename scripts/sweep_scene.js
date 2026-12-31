'use strict';
/* Референс №4 (A) — «накопитель»: круглый барабан, жёлтый сгребатель по кругу,
   цветные шары заполняют диск, счётчик до 1 999, на 2 000 — переполнение.
   720×1280, 30 fps, 26.4 с. */
const path = require('path');
const { GlobalFonts } = require('../tools2d/node_modules/@napi-rs/canvas');

const W = 720, H = 1280, FPS = 30, DUR = 26.4;
GlobalFonts.registerFromPath(path.resolve(__dirname, '../work/fonts/Montserrat.ttf'), 'Mont');
GlobalFonts.registerFromPath(path.resolve(__dirname, '../work/fonts/BebasNeue-Regular.ttf'), 'Bebas');

const CX = W / 2, CY = 640;
const R = 292;            // радиус белого кольца
const BR = 5.4;           // радиус шара
const MAXN = 1999;
const T_FULL = 21.4;      // к этому моменту 1 999
const T_OVER = 23.6;      // «2 000» — переполнение

let state = null;

/* ---- раскладка шаров: плотные кольца снаружи внутрь ---- */
function makeLayout() {
  const slots = [];
  const step = 2 * BR + 0.4;
  for (let k = 0; k < 40; k++) {
    const r = R - 12 - k * (step * 0.90);
    if (r < 24) break;
    const n = Math.max(1, Math.floor((2 * Math.PI * r) / step));
    const off = k * 0.7;
    for (let i = 0; i < n; i++) {
      const a = off + (i / n) * Math.PI * 2;
      const jr = (Math.random() - 0.5) * 5.0, ja = (Math.random() - 0.5) * 0.018;
      slots.push({
        x: CX + Math.cos(a + ja) * (r + jr),
        y: CY + Math.sin(a + ja) * (r + jr),
        k,
      });
    }
  }
  // цветовые пятна (крупные области, как в референсе)
  const HUES = [46, 318, 186, 24, 284, 92, 208, 12, 300, 160, 60, 250];
  for (const s of slots) {
    const v = Math.sin(s.x * 0.0062 + 1.3) + Math.cos(s.y * 0.0051 - 0.7) + 0.8 * Math.sin((s.x - s.y) * 0.0043);
    const idx = Math.abs(Math.floor(((v + 2.8) / 5.6) * HUES.length + s.k * 0.10)) % HUES.length;
    s.hue = HUES[idx] + (Math.random() - 0.5) * 12;
    s.lit = 0.5 + Math.random() * 0.5;
  }
  return slots;
}

function initState() {
  const slots = makeLayout();
  state = { lastT: 0, slots, t0: performance.now() };
  return state;
}

function countAt(t) {
  if (t <= 0.4) return 0;
  if (t >= T_OVER) return MAXN + 1;
  const p = Math.min(1, Math.max(0, (t - 0.4) / (T_FULL - 0.4)));
  return Math.min(MAXN, Math.round(MAXN * Math.pow(p, 2.35)));
}

function drawFrame(ctx, t, st) {
  const state_ = st || state;
  const slots = state_.slots;
  const n = countAt(t);
  const over = n > MAXN;
  const nShow = Math.min(n, MAXN);

  ctx.fillStyle = '#050507';
  ctx.fillRect(0, 0, W, H);
  const bg = ctx.createRadialGradient(CX, CY, 40, CX, CY, H * 0.72);
  bg.addColorStop(0, 'rgba(28,30,44,0.9)');
  bg.addColorStop(1, 'rgba(3,3,6,0)');
  ctx.fillStyle = bg;
  ctx.fillRect(0, 0, W, H);

  // белое кольцо
  ctx.save();
  ctx.shadowColor = 'rgba(190,215,255,0.55)';
  ctx.shadowBlur = 18;
  ctx.strokeStyle = 'rgba(236,244,255,0.92)';
  ctx.lineWidth = 2.4;
  ctx.beginPath();
  ctx.arc(CX, CY, R, 0, Math.PI * 2);
  ctx.stroke();
  ctx.restore();

  // тонкая внутренняя окружность (направляющая)
  ctx.strokeStyle = 'rgba(150,175,215,0.10)';
  ctx.lineWidth = 1.2;
  ctx.beginPath();
  ctx.arc(CX, CY, R - 16, 0, Math.PI * 2);
  ctx.stroke();

  // шары
  const clearFade = t > T_OVER ? Math.max(0, 1 - (t - T_OVER) / 0.55) : 1;
  if (clearFade > 0) {
    ctx.save();
    ctx.globalAlpha = clearFade;
    for (let i = 0; i < nShow; i++) {
      const s = slots[i % slots.length];
      const hue = s.hue;
      ctx.fillStyle = `hsl(${hue}, 82%, ${52 * s.lit + 8}%)`;
      ctx.beginPath();
      ctx.arc(s.x, s.y, BR, 0, Math.PI * 2);
      ctx.fill();
      ctx.fillStyle = `hsla(${hue}, 100%, 88%, 0.55)`;
      ctx.beginPath();
      ctx.arc(s.x - BR * 0.28, s.y - BR * 0.3, BR * 0.42, 0, Math.PI * 2);
      ctx.fill();
    }
    ctx.restore();
  }

  // жёлтый сгребатель
  const rot = t * 1.15 - 1.9;
  const sweepStart = rot - 2.25, sweepEnd = rot;
  ctx.save();
  ctx.lineCap = 'round';
  // дуга по внутренней стороне кольца
  ctx.setLineDash([8, 7]);
  ctx.lineWidth = 10;
  ctx.strokeStyle = 'rgba(255,198,44,0.95)';
  ctx.beginPath();
  ctx.arc(CX, CY, R - 14, sweepStart, sweepEnd);
  ctx.stroke();
  ctx.setLineDash([]);
  // «лопасть» от центра к кольцу
  const ax = CX + Math.cos(rot) * (R - 12), ay = CY + Math.sin(rot) * (R - 12);
  ctx.strokeStyle = 'rgba(255,206,54,0.95)';
  ctx.lineWidth = 6;
  ctx.beginPath();
  ctx.moveTo(CX + Math.cos(rot) * 72, CY + Math.sin(rot) * 78);
  ctx.lineTo(ax, ay);
  ctx.stroke();
  // квадратный наконечник
  ctx.save();
  ctx.translate(ax, ay);
  ctx.rotate(rot);
  ctx.fillStyle = 'rgba(255,210,60,0.98)';
  ctx.beginPath();
  ctx.roundRect(-11, -11, 22, 22, 4);
  ctx.fill();
  ctx.restore();
  ctx.restore();

  // центральная «обойма» (появляется на 2.6 с)
  const hoopA = Math.min(1, Math.max(0, (t - 2.6) / 0.8));
  if (hoopA > 0) {
    ctx.save();
    ctx.globalAlpha = hoopA;
    ctx.setLineDash([7, 6]);
    ctx.lineWidth = 9;
    ctx.strokeStyle = 'rgba(255,200,45,0.9)';
    ctx.beginPath();
    ctx.arc(CX, CY, 66, 0, Math.PI * 2);
    ctx.stroke();
    ctx.setLineDash([]);
    ctx.restore();
  }

  // ---- счётчик
  const numStr = over ? '2,000' : String(n).replace(/\B(?=(\d{3})+(?!\d))/g, ',');
  const numColor = over ? 'rgba(214,58,58,0.95)' : (n >= MAXN ? 'rgba(255,146,44,1)' : 'rgba(245,248,255,0.97)');
  ctx.textAlign = 'center';
  ctx.font = '700 68px Bebas';
  ctx.fillStyle = numColor;
  ctx.fillText(numStr, CX, 148);
  ctx.font = '600 17px Mont';
  ctx.fillStyle = over ? 'rgba(190,90,90,0.75)' : 'rgba(178,190,212,0.75)';
  ctx.fillText('MAX 1,999', CX, 178);

  // вспышка на переполнении
  if (t > T_OVER && t < T_OVER + 0.35) {
    ctx.fillStyle = `rgba(255,80,60,${0.20 * (1 - (t - T_OVER) / 0.35)})`;
    ctx.fillRect(0, 0, W, H);
  }

  // виньетка
  const vg = ctx.createRadialGradient(CX, CY, 240, CX, CY, H * 0.8);
  vg.addColorStop(0, 'rgba(0,0,0,0)');
  vg.addColorStop(1, 'rgba(0,0,0,0.55)');
  ctx.fillStyle = vg;
  ctx.fillRect(0, 0, W, H);

  if (t < 0.5) { ctx.fillStyle = `rgba(0,0,0,${1 - t / 0.5})`; ctx.fillRect(0, 0, W, H); }
  if (t > DUR - 0.9) { ctx.fillStyle = `rgba(0,0,0,${(t - (DUR - 0.9)) / 0.9})`; ctx.fillRect(0, 0, W, H); }
}

module.exports = { drawFrame, initState, W, H, FPS, DUR, manualStep: true, countAt, T_OVER, MAXN };
