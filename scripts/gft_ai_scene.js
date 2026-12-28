'use strict';
/* Трейлер «Гравити Фолс × Нин» — версия из сгенерированных кадров.
   Кадры-плейты двигаются как в настоящем трейлере: наезд, отъезд, панорама,
   вспышки молний, глитчи, зерно и виньетка. */
const path = require('path');
const fs = require('fs');
const { GlobalFonts, createCanvas, loadImage } = require('../tools2d/node_modules/@napi-rs/canvas');

const W = 1280, H = 720, FPS = 30, DUR = 31.4;
const ROOT = path.resolve(__dirname, '..');
const AI = path.join(ROOT, 'work/gft/ai');

GlobalFonts.registerFromPath(path.join(ROOT, 'work/fonts/BebasNeue-Regular.ttf'), 'Bebas');
GlobalFonts.registerFromPath(path.join(ROOT, 'work/fonts/Montserrat.ttf'), 'Mont');

const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const easeOut = t => 1 - Math.pow(1 - t, 3);
const easeInOut = t => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2);
const lerp = (a, b, t) => a + (b - a) * t;

/* ---------- раскадровка ---------- */
const SHOTS = [
  { img: 'nin_closeup', t0: 0.0, t1: 3.4, z0: 1.04, z1: 1.15, cx: 0.50, cy: 0.46 },
  { img: 'bg_forest',   t0: 3.4, t1: 7.4, z0: 1.16, z1: 1.02, cx: 0.50, cy: 0.40 },
  { img: 'bg_shack',    t0: 7.4, t1: 11.4, z0: 1.02, z1: 1.14, cx: 0.52, cy: 0.50, storm: true },
  { img: 'hero_composite', t0: 11.4, t1: 15.6, z0: 1.02, z1: 1.12, cx: 0.50, cy: 0.56 },
  { img: 'vill_void',   t0: 15.6, t1: 19.4, z0: 1.00, z1: 1.10, cx: 0.50, cy: 0.48, glitch: 1 },
  { img: 'journal',     t0: 19.4, t1: 21.7, z0: 1.14, z1: 1.02, cx: 0.52, cy: 0.48 },
  { img: 'vill_eye',    t0: 21.7, t1: 22.6, z0: 1.20, z1: 1.06, cx: 0.50, cy: 0.45, glitch: 2 },
  { img: 'journal_hand',t0: 22.6, t1: 23.4, z0: 1.10, z1: 1.00, cx: 0.50, cy: 0.50 },
  { img: 'bg_forest',   t0: 23.4, t1: 27.6, z0: 1.18, z1: 1.03, cx: 0.50, cy: 0.62 },
  { img: 'end_shack',   t0: 27.6, t1: 31.4, z0: 1.14, z1: 1.00, cx: 0.50, cy: 0.52 },
];

/* ---------- тексты: дословно из оригинального интро, имя героя заменено ---------- */
const TEXTS = [
  { t0: 0.45, t1: 3.30, lines: ['AH, SUMMER BREAK.', 'A TIME FOR LEISURE, RECREATION,', "AND TAKING 'ER EASY..."], y: 0.78 },
  { t0: 3.85, t1: 7.25, lines: ["...UNLESS YOU'RE ME."], y: 0.80, big: true },
  { t0: 7.85, t1: 11.25, lines: ['MY NAME IS NIN.', 'AND THIS TOWN', 'IS NOT ON ANY MAP.'], y: 0.79 },
  { t0: 11.70, t1: 15.40, lines: ["YOU MAY BE WONDERING WHAT WE'RE", 'DOING IN A GOLF CART, FLEEING', 'FROM A CREATURE OF UNIMAGINABLE HORROR.'], y: 0.84 },
  { t0: 15.95, t1: 19.15, lines: ['REST ASSURED,', "THERE'S A PERFECTLY", 'LOGICAL EXPLANATION.'], y: 0.80 },
  { t0: 19.65, t1: 21.50, lines: ['IN GRAVITY FALLS', 'THERE IS NO ONE', 'YOU CAN TRUST.'], y: 0.78 },
  { t0: 23.60, t1: 27.35, title: true },
  { t0: 27.85, t1: 31.10, end: true },
];

function drawTracked(ctx, text, x, y, spacing, opt = {}) {
  const { font = '700 24px Mont', color = '#fff', alpha = 1 } = opt;
  ctx.save();
  ctx.font = font; ctx.fillStyle = color; ctx.globalAlpha = alpha;
  ctx.textBaseline = 'alphabetic';
  const chars = [...text];
  let total = 0;
  for (const c of chars) total += ctx.measureText(c).width + spacing;
  total -= spacing;
  let cx = x - total / 2;
  for (const c of chars) {
    ctx.fillText(c, cx, y);
    cx += ctx.measureText(c).width + spacing;
  }
  ctx.restore();
}

function coverRect(img, zoom, cx, cy) {
  const s = Math.max(W / img.width, H / img.height) * zoom;
  const dw = img.width * s, dh = img.height * s;
  const x = W / 2 - dw * cx, y = H / 2 - dh * cy;
  return [x, y, dw, dh];
}

function drawGrain(ctx, assets, t) {
  const g = assets.grain;
  const pat = ctx.createPattern(g, 'repeat');
  ctx.save();
  ctx.globalAlpha = 0.055;
  ctx.globalCompositeOperation = 'overlay';
  ctx.translate(-(t * 61) % 256, -(t * 97) % 256);
  ctx.fillStyle = pat;
  ctx.fillRect(0, 0, W + 256, H + 256);
  ctx.restore();
}

function vignette(ctx, strength = 0.55) {
  const g = ctx.createRadialGradient(W / 2, H * 0.5, H * 0.28, W / 2, H * 0.5, H * 0.95);
  g.addColorStop(0, 'rgba(0,0,0,0)');
  g.addColorStop(1, `rgba(0,0,0,${strength})`);
  ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
}

function drawShot(ctx, shot, t, assets) {
  const p = clamp((t - shot.t0) / (shot.t1 - shot.t0));
  const e = easeInOut(p);

  if (false) {
    // вертикальный кадр героя: размытая подложка + фигура в полный рост
    ctx.drawImage(assets.hero_plate_bg, 0, 0, W, H);
    const img = assets.hero_nin_fade;
    const ih = 700 + 26 * e, iw = img.width * (ih / img.height);
    ctx.save();
    ctx.globalAlpha = clamp(p * 6);
    ctx.shadowColor = 'rgba(0,0,0,0.5)'; ctx.shadowBlur = 50;
    ctx.drawImage(img, W / 2 - iw / 2, H * 1.02 - ih + 14 * e, iw, ih);
    ctx.restore();
    // световой конус
    const beam = ctx.createLinearGradient(W / 2, 0, W / 2, H);
    beam.addColorStop(0, 'rgba(150,215,235,0.14)');
    beam.addColorStop(0.6, 'rgba(150,215,235,0.0)');
    ctx.fillStyle = beam; ctx.fillRect(0, 0, W, H);
    return;
  }

  const img = assets[shot.img];
  const zoom = lerp(shot.z0, shot.z1, e);
  const [x, y, dw, dh] = coverRect(img, zoom, shot.cx, shot.cy);
  ctx.drawImage(img, x, y, dw, dh);

  if (shot.storm) {
    const flashes = [[0.42, 0.10], [1.35, 0.14], [2.6, 0.09]];
    let f = 0;
    for (const [ft, amp] of flashes) {
      const d = p * (shot.t1 - shot.t0) - ft;
      if (d > -0.06 && d < 0.55) f += amp * Math.exp(-Math.max(0, d) * 7);
    }
    if (f > 0.005) {
      ctx.fillStyle = `rgba(205,235,255,${Math.min(0.55, f)})`;
      ctx.fillRect(0, 0, W, H);
    }
  }

  if (shot.glitch) {
    const amp = shot.glitch * (1 - p) * 26;
    ctx.save();
    for (let i = 0; i < 7; i++) {
      const sy = Math.random() * H, sh = 6 + Math.random() * 26;
      const dx = (Math.random() - 0.5) * amp;
      ctx.drawImage(ctx.canvas, 0, sy, W, sh, dx, sy, W, sh);
    }
    if (Math.random() < 0.25) {
      ctx.globalCompositeOperation = 'screen';
      ctx.fillStyle = 'rgba(0,255,225,0.10)';
      ctx.fillRect(0, 0, W, H);
    }
    ctx.restore();
  }
}

function drawTexts(ctx, t) {
  for (const T of TEXTS) {
    if (t < T.t0 || t > T.t1) continue;
    const lt = t - T.t0;
    const a = easeOut(clamp(lt / 0.45)) * (1 - easeInOut(clamp((t - (T.t1 - 0.35)) / 0.35)));

    if (T.title) {
      const p = clamp(lt / (T.t1 - T.t0));
      ctx.save();
      ctx.shadowColor = 'rgba(0,0,0,0.9)'; ctx.shadowBlur = 28;
      const sc = 1 + 0.03 * easeOut(clamp(lt / 1.2));
      ctx.translate(W / 2, H * 0.50); ctx.scale(sc, sc);
      ctx.fillStyle = `rgba(255,255,255,${a})`;
      drawTracked(ctx, 'GRAVITY', 0, -14, 14, { font: '900 104px Bebas', color: `rgba(245,250,244,${a})` });
      drawTracked(ctx, 'FALLS', 0, 92, 30, { font: '900 128px Bebas', color: `rgba(255,214,110,${a})` });
      ctx.restore();
      const sc3 = ctx.createLinearGradient(0, H * 0.60, 0, H);
      sc3.addColorStop(0, 'rgba(0,0,0,0)');
      sc3.addColorStop(1, `rgba(0,0,0,${0.6 * a})`);
      ctx.fillStyle = sc3; ctx.fillRect(0, H * 0.60, W, H * 0.40);
      const a2 = easeOut(clamp((lt - 0.9) / 0.5)) * a;
      drawTracked(ctx, 'THIS SUMMER WILL CHANGE EVERYTHING', W / 2, H * 0.795, 9,
        { font: '600 22px Mont', color: `rgba(226,238,230,${a2})` });
      continue;
    }

    if (T.end) {
      const sc2 = ctx.createLinearGradient(0, H * 0.62, 0, H);
      sc2.addColorStop(0, 'rgba(0,0,0,0)');
      sc2.addColorStop(1, `rgba(0,0,0,${0.72 * a})`);
      ctx.fillStyle = sc2; ctx.fillRect(0, H * 0.62, W, H * 0.38);
      const a2 = easeOut(clamp((lt - 0.7) / 0.6));
      drawTracked(ctx, 'ЭПИЗОД 01 · НИН', W / 2, H * 0.845, 12, { font: '700 30px Bebas', color: `rgba(246,250,242,${a})` });
      drawTracked(ctx, 'СМОТРИ, ЕСЛИ СМЕЕШЬ', W / 2, H * 0.895, 8, { font: '600 18px Mont', color: `rgba(214,228,214,${a2})` });
      drawTracked(ctx, 'THREE LETTERS BACK', W / 2, H * 0.94, 6, { font: '400 12px Mont', color: `rgba(150,175,160,${a2 * 0.55})` });
      continue;
    }

    const n = T.lines.length;
    const scrim = ctx.createLinearGradient(0, H * 0.52, 0, H);
    scrim.addColorStop(0, 'rgba(0,0,0,0)');
    scrim.addColorStop(1, `rgba(0,0,0,${0.55 * a})`);
    ctx.fillStyle = scrim; ctx.fillRect(0, H * 0.52, W, H * 0.48);
    ctx.save();
    ctx.shadowColor = 'rgba(0,0,0,0.95)'; ctx.shadowBlur = 18;
    T.lines.forEach((line, i) => {
      const big = T.big && i === 0;
      const y = H * T.y + i * (big ? 66 : 42);
      const x = W / 2;
      if (big) drawTracked(ctx, line, x, y, 8, { font: '800 46px Bebas', color: `rgba(250,252,246,${a})` });
      else drawTracked(ctx, line, x, y, 6, { font: '600 27px Mont', color: `rgba(240,246,238,${a})` });
    });
    ctx.restore();
  }
}

async function init() {
  const names = ['nin_closeup', 'bg_forest', 'bg_shack', 'hero_nin', 'vill_void', 'journal',
    'vill_eye', 'journal_hand', 'end_shack', 'hero_plate_bg', 'hero_nin_fade', 'hero_composite', 'grain'];
  const assets = {};
  for (const n of names) {
    const f = path.join(AI, n + '.png');
    assets[n] = await loadImage(fs.readFileSync(f));
  }
  return assets;
}

function drawFrame(ctx, t, assets) {
  ctx.fillStyle = '#000';
  ctx.fillRect(0, 0, W, H);

  let cur = null;
  for (let i = 0; i < SHOTS.length; i++) {
    if (t >= SHOTS[i].t0 && t < SHOTS[i].t1) { cur = SHOTS[i]; break; }
  }
  if (!cur) cur = SHOTS[SHOTS.length - 1];

  // кроссфейд между кадрами
  const FADE = 0.30;
  const idx = SHOTS.indexOf(cur);
  const prev = idx > 0 ? SHOTS[idx - 1] : null;
  if (t - cur.t0 < FADE && prev) {
    ctx.save(); ctx.globalAlpha = 1; drawShot(ctx, prev, prev.t1 - 0.001, assets); ctx.restore();
    ctx.save(); ctx.globalAlpha = easeOut((t - cur.t0) / FADE);
    drawShot(ctx, cur, t, assets);
    ctx.restore();
  } else {
    drawShot(ctx, cur, t, assets);
  }

  // затемнение на открытии и в самом конце
  if (t < 0.6) { ctx.fillStyle = `rgba(0,0,0,${1 - t / 0.6})`; ctx.fillRect(0, 0, W, H); }
  if (t > DUR - 0.7) { ctx.fillStyle = `rgba(0,0,0,${(t - (DUR - 0.7)) / 0.7 * 0.9})`; ctx.fillRect(0, 0, W, H); }

  vignette(ctx, 0.62);
  drawGrain(ctx, assets, t);
  drawTexts(ctx, t);
}

module.exports = { init, drawFrame, W, H, FPS, DUR, SHOTS, TEXTS };
