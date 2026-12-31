'use strict';
/* Референс №1 — радиальная инфографика: 128 цветных штрихов по кругу,
   в центре из точек собираются цифры. 720×1280, 30 fps, 66 с. */
const path = require('path');
const { createCanvas, GlobalFonts } = require('../tools2d/node_modules/@napi-rs/canvas');

const W = 720, H = 1280, FPS = 30, DUR = 66.0;
GlobalFonts.registerFromPath(path.resolve(__dirname, '../work/fonts/Montserrat.ttf'), 'Mont');
GlobalFonts.registerFromPath(path.resolve(__dirname, '../work/fonts/BebasNeue-Regular.ttf'), 'Bebas');

const CX = W / 2, CY = H * 0.455;
const R_TICK_OUT = 268, R_TICK_IN = 182;
const N_TICKS = 128;
const DIGITS = [0, 8, 9, 4, 3, 7, 1, 5, 2, 6, 8];
const SEG = DUR / DIGITS.length;
const N_PART = 1350;

const tmp = createCanvas(420, 420);
const tctx = tmp.getContext('2d');

function digitTargets(ch) {
  tctx.clearRect(0, 0, 420, 420);
  tctx.fillStyle = '#fff';
  tctx.font = '800 250px Mont';
  tctx.textAlign = 'center';
  tctx.textBaseline = 'middle';
  tctx.fillText(String(ch), 210, 210);
  const d = tctx.getImageData(0, 0, 420, 420).data;
  const pts = [];
  for (let y = 0; y < 420; y += 3) {
    for (let x = 0; x < 420; x += 3) {
      if (d[(y * 420 + x) * 4 + 3] > 140) {
        pts.push([CX + (x - 210) * 1.75, CY + (y - 210) * 1.75]);
      }
    }
  }
  // нормализуем количество
  const out = [];
  for (let i = 0; i < N_PART; i++) out.push(pts[Math.floor(i * pts.length / N_PART) % pts.length]);
  return out;
}

let state = null;

function initState() {
  const targets = DIGITS.map(digitTargets);
  const parts = [];
  for (let i = 0; i < N_PART; i++) {
    const a = Math.random() * Math.PI * 2, r = 40 + Math.random() * 380;
    parts.push({ x: CX + Math.cos(a) * r, y: CY + Math.sin(a) * r, tx: targets[0][i][0], ty: targets[0][i][1] });
  }
  state = { lastT: 0, parts, targets, idx: 0 };
  return state;
}

function drawFrame(ctx, t) {
  // фон
  const bg = ctx.createLinearGradient(0, 0, 0, H);
  bg.addColorStop(0, '#060a1a');
  bg.addColorStop(0.55, '#04060f');
  bg.addColorStop(1, '#02030a');
  ctx.fillStyle = bg;
  ctx.fillRect(0, 0, W, H);

  // смена цифры
  let idx = Math.min(DIGITS.length - 1, Math.floor(t / SEG));
  if (idx !== state.idx) {
    state.idx = idx;
    const tg = state.targets[idx];
    for (let i = 0; i < N_PART; i++) {
      state.parts[i].tx = tg[i][0] + (Math.random() - 0.5) * 2;
      state.parts[i].ty = tg[i][1] + (Math.random() - 0.5) * 2;
    }
  }
  // штрихи по кругу
  ctx.save();
  ctx.lineCap = 'round';
  for (let i = 0; i < N_TICKS; i++) {
    const a = (i / N_TICKS) * Math.PI * 2 - Math.PI / 2;
    const ph = t * 1.9 + i * 0.37;
    const wob = 0.58 + 0.42 * Math.pow(0.5 + 0.5 * Math.sin(ph) * Math.sin(ph * 0.31 + 1.7), 1.3);
    const len = (R_TICK_OUT - R_TICK_IN) * wob;
    const hue = (i / N_TICKS) * 300 + 12 + Math.sin(t * 0.35) * 14;
    ctx.strokeStyle = `hsla(${hue},88%,58%,${0.55 + 0.45 * wob})`;
    ctx.lineWidth = 7;
    const x1 = CX + Math.cos(a) * R_TICK_IN, y1 = CY + Math.sin(a) * R_TICK_IN;
    const x2 = CX + Math.cos(a) * (R_TICK_IN + len), y2 = CY + Math.sin(a) * (R_TICK_IN + len);
    ctx.beginPath(); ctx.moveTo(x1, y1); ctx.lineTo(x2, y2); ctx.stroke();
  }
  ctx.restore();

  // тонкое внутреннее кольцо
  ctx.strokeStyle = 'rgba(120,170,255,0.12)';
  ctx.lineWidth = 1;
  ctx.beginPath(); ctx.arc(CX, CY, R_TICK_IN - 26, 0, Math.PI * 2); ctx.stroke();

  // частицы-цифры
  ctx.save();
  for (const p of state.parts) {
    p.x += (p.tx - p.x) * 0.13;
    p.y += (p.ty - p.y) * 0.13;
    const jx = Math.sin(t * 1.7 + p.tx * 0.05) * 0.6;
    const jy = Math.cos(t * 1.3 + p.ty * 0.05) * 0.6;
    ctx.fillStyle = 'rgba(248,250,255,0.88)';
    ctx.beginPath();
    ctx.arc(p.x + jx, p.y + jy, 1.9, 0, Math.PI * 2);
    ctx.fill();
  }
  ctx.restore();

  // виньетка + затемнение краёв
  const vg = ctx.createRadialGradient(CX, CY, 220, CX, CY, H * 0.72);
  vg.addColorStop(0, 'rgba(0,0,0,0)');
  vg.addColorStop(1, 'rgba(0,0,0,0.55)');
  ctx.fillStyle = vg;
  ctx.fillRect(0, 0, W, H);

  // подписи поверх виньетки
  ctx.textAlign = 'left';
  ctx.font = '600 18px Mont';
  ctx.fillStyle = 'rgba(170,205,255,0.75)';
  ctx.fillText('СИГНАЛ · ' + String(idx + 1).padStart(2, '0'), 42, 64);
  ctx.textAlign = 'right';
  ctx.fillText(DIGITS[idx] + ' / ' + (DIGITS.length * 9), W - 42, 64);
  ctx.textAlign = 'center';
  ctx.font = '500 21px Mont';
  ctx.fillStyle = 'rgba(205,225,255,0.62)';
  ctx.fillText('ДАННЫЕ СХОДЯТСЯ В ОДНО ЧИСЛО', W / 2, H - 96);

  if (t < 0.8) { ctx.fillStyle = `rgba(0,0,0,${1 - t / 0.8})`; ctx.fillRect(0, 0, W, H); }
  if (t > DUR - 1.0) { ctx.fillStyle = `rgba(0,0,0,${(t - (DUR - 1.0)) / 1.0})`; ctx.fillRect(0, 0, W, H); }
}

module.exports = { drawFrame, initState, W, H, FPS, DUR, manualStep: true };
