'use strict';
/* Трейлер v3 — сетка 1:1 как в оригинальном интро Gravity Falls (39.9 с).
   12 планов, наши герои: Нин вместо Диппера, телефон-«Владыка» вместо Билла. */
const path = require('path');
const fs = require('fs');
const { GlobalFonts, loadImage } = require('../tools2d/node_modules/@napi-rs/canvas');

const W = 1280, H = 720, FPS = 30, DUR = 39.9;
const ROOT = path.resolve(__dirname, '..');
const A1 = path.join(ROOT, 'work/gft/ai');
const A2 = path.join(ROOT, 'work/gft/ai2');
const A3 = path.join(ROOT, 'work/gft/ai3');
const A4 = path.join(ROOT, 'work/gft/ai4');
const A5 = path.join(ROOT, 'work/gft/ai5');

GlobalFonts.registerFromPath(path.join(ROOT, 'work/fonts/BebasNeue-Regular.ttf'), 'Bebas');
GlobalFonts.registerFromPath(path.join(ROOT, 'work/fonts/Montserrat.ttf'), 'Mont');

const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const easeOut = t => 1 - Math.pow(1 - t, 3);
const easeIO = t => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2);
const lerp = (a, b, t) => a + (b - a) * t;

/* --- сетка планов: тайминги взяты из оригинала --- */
const SHOTS = [
  { img: 'valley', t0: 0.00, t1: 1.00, z0: 1.14, z1: 1.05, cx: 0.46, cy: 0.46 },
  { img: 'valley2', t0: 1.00, t1: 2.00, z0: 1.10, z1: 1.00, cx: 0.50, cy: 0.48 },
  { img: 'lumberjack', t0: 2.00, t1: 3.00, z0: 1.05, z1: 1.14, cx: 0.50, cy: 0.50 },
  { img: 'tower2', t0: 3.00, t1: 3.90, z0: 1.12, z1: 1.00, cx: 0.50, cy: 0.46 },
  { img: 'towerTxt', t0: 3.90, t1: 4.90, z0: 1.10, z1: 1.01, cx: 0.40, cy: 0.50 },
  { img: 'kidsBench', t0: 4.90, t1: 5.80, z0: 1.14, z1: 1.03, cx: 0.52, cy: 0.52 },
  { img: 'gpStreet', t0: 5.80, t1: 6.80, z0: 1.03, z1: 1.13, cx: 0.50, cy: 0.50 },
  { img: 'street', t0: 6.80, t1: 7.60, z0: 1.12, z1: 1.02, cx: 0.50, cy: 0.55 },
  { img: 'shackSign', t0: 7.60, t1: 8.60, z0: 1.14, z1: 1.03, cx: 0.50, cy: 0.50 },
  { img: 'shopKids', t0: 8.60, t1: 9.60, z0: 1.03, z1: 1.12, cx: 0.50, cy: 0.50 },
  { img: 'shop', t0: 9.60, t1: 10.50, z0: 1.14, z1: 1.02, cx: 0.50, cy: 0.50 },
  { img: 'cashiers', t0: 10.50, t1: 11.40, z0: 1.12, z1: 1.01, cx: 0.52, cy: 0.48 },
  { img: 'glade', t0: 11.40, t1: 12.30, z0: 1.04, z1: 1.14, cx: 0.50, cy: 0.52 },
  { img: 'gpShop', t0: 12.30, t1: 13.20, z0: 1.12, z1: 1.02, cx: 0.50, cy: 0.48 },
  { img: 'ninRun', t0: 13.20, t1: 14.10, z0: 1.04, z1: 1.14, cx: 0.55, cy: 0.48 },
  { img: 'forestMonster', t0: 14.10, t1: 15.00, z0: 1.10, z1: 1.00, cx: 0.50, cy: 0.46 },
  { img: 'eyesWall', t0: 15.00, t1: 15.70, z0: 1.12, z1: 1.00, cx: 0.50, cy: 0.50 },
  { img: 'question', t0: 15.70, t1: 16.60, z0: 1.14, z1: 1.02, cx: 0.56, cy: 0.50 },
  { img: 'hero', t0: 16.60, t1: 17.60, z0: 1.06, z1: 1.16, cx: 0.50, cy: 0.55 },
  { img: 'caveSkull', t0: 17.60, t1: 18.60, z0: 1.04, z1: 1.14, cx: 0.50, cy: 0.48 },
  { img: 'journalHand', t0: 18.60, t1: 19.40, z0: 1.14, z1: 1.02, cx: 0.50, cy: 0.50 },
  { img: 'pairShop', t0: 19.40, t1: 20.30, z0: 1.12, z1: 1.01, cx: 0.52, cy: 0.50 },
  { img: 'shackNin', t0: 20.30, t1: 21.20, z0: 1.03, z1: 1.13, cx: 0.50, cy: 0.52 },
  { img: 'gpShop', t0: 21.20, t1: 22.10, z0: 1.02, z1: 1.10, cx: 0.48, cy: 0.46 },
  { img: 'gpChair', t0: 22.10, t1: 23.00, z0: 1.10, z1: 1.00, cx: 0.50, cy: 0.50 },
  { img: 'forestPath', t0: 23.00, t1: 23.90, z0: 1.04, z1: 1.14, cx: 0.50, cy: 0.52 },
  { img: 'campfire', t0: 23.90, t1: 24.80, z0: 1.04, z1: 1.14, cx: 0.50, cy: 0.52 },
  { img: 'monsterCamp', t0: 24.80, t1: 25.70, z0: 1.10, z1: 1.00, cx: 0.50, cy: 0.48 },
  { img: 'campNin', t0: 25.70, t1: 26.60, z0: 1.04, z1: 1.12, cx: 0.50, cy: 0.52 },
  { img: 'attic', t0: 26.60, t1: 27.50, z0: 1.12, z1: 1.00, cx: 0.50, cy: 0.48 },
  { img: 'ninJournal', t0: 27.50, t1: 28.40, z0: 1.05, z1: 1.15, cx: 0.52, cy: 0.50 },
  { img: 'roofNight', t0: 28.40, t1: 29.30, z0: 1.12, z1: 1.00, cx: 0.50, cy: 0.46 },
  { img: 'photo', t0: 29.30, t1: 30.20, z0: 1.02, z1: 1.13, cx: 0.50, cy: 0.50 },
  { img: 'groupPhoto', t0: 30.20, t1: 31.10, z0: 1.10, z1: 1.01, cx: 0.50, cy: 0.50 },
  { img: 'gnomes', t0: 31.10, t1: 32.00, z0: 1.10, z1: 1.00, cx: 0.50, cy: 0.52 },
  { img: 'villain', t0: 32.00, t1: 32.90, z0: 1.02, z1: 1.12, cx: 0.50, cy: 0.48, glitch: 1 },
  { img: 'villMacro', t0: 32.90, t1: 33.80, z0: 1.12, z1: 1.00, cx: 0.50, cy: 0.46, glitch: 2 },
  { img: 'endShack', t0: 33.80, t1: 34.70, z0: 1.12, z1: 1.01, cx: 0.50, cy: 0.52 },
  { img: 'forestPath', t0: 34.70, t1: 35.60, z0: 1.14, z1: 1.02, cx: 0.50, cy: 0.50 },
  { img: 'logoPlate', t0: 35.60, t1: 37.60, z0: 1.14, z1: 1.04, cx: 0.50, cy: 0.50 },
  { img: 'logoBg', t0: 37.60, t1: 39.90, z0: 1.02, z1: 1.14, cx: 0.50, cy: 0.52 },
];

function drawTracked(ctx, text, x, y, spacing, opt = {}) {
  const { font = '700 24px Mont', color = '#fff', alpha = 1 } = opt;
  ctx.save();
  ctx.font = font; ctx.fillStyle = color; ctx.globalAlpha = alpha; ctx.textBaseline = 'alphabetic';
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

function drawShot(ctx, shot, t, assets) {
  const p = clamp((t - shot.t0) / (shot.t1 - shot.t0));
  const e = easeIO(p);
  const img = assets[shot.img];
  const zoom = lerp(shot.z0, shot.z1, e);
  const s = Math.max(W / img.width, H / img.height) * zoom;
  const dw = img.width * s, dh = img.height * s;
  const x = W / 2 - dw * shot.cx, y = H / 2 - dh * shot.cy;
  ctx.drawImage(img, x, y, dw, dh);

  if (shot.glitch) {
    const amp = shot.glitch * 22 * (1 - p);
    for (let i = 0; i < 6; i++) {
      const sy = Math.random() * H, sh = 5 + Math.random() * 22;
      ctx.drawImage(ctx.canvas, 0, sy, W, sh, (Math.random() - 0.5) * amp, sy, W, sh);
    }
  }
}

/* --- надписи --- */
function drawOverlays(ctx, t, assets) {
  // 1. «НИН» мелом на скале (кадр героя, 19.4–22.8)
  if (t > 16.7 && t < 17.6) {
    const a = easeOut(clamp((t - 16.7) / 0.3)) * (1 - clamp((t - 17.35) / 0.25));
    ctx.save();
    ctx.translate(W * 0.245, H * 0.30);
    ctx.rotate(-0.06);
    ctx.shadowColor = 'rgba(0,0,0,.8)'; ctx.shadowBlur = 16;
    drawTracked(ctx, 'НИН', 0, 0, 10, { font: '900 96px Bebas', color: `rgba(248,246,236,${a * 0.95})` });
    ctx.restore();
  }

  // 2. подпись под знаком «?» (16.0–19.4)
  if (t > 15.75 && t < 16.55) {
    const a = easeOut(clamp((t - 15.75) / 0.3)) * (1 - clamp((t - 16.3) / 0.25));
    drawTracked(ctx, 'ЧТО ЭТО ЗНАЧИТ?', W / 2, H * 0.90, 12, { font: '700 26px Bebas', color: `rgba(255,238,214,${a})` });
  }

  // 3. злодей (22.8–26.0)
  if (t > 32.1 && t < 33.7) {
    const a = easeOut(clamp((t - 32.1) / 0.3)) * (1 - clamp((t - 33.4) / 0.3));
    drawTracked(ctx, 'ВЛАДЫКА ЭКРАНА', W / 2, H * 0.90, 12, { font: '700 26px Bebas', color: `rgba(180,245,255,${a})` });
  }


  // 5. граффити-имена как в оригинале (DIPPER / MABEL / STAN)
  const graffiti = (txt, t0, t1, xf, yf, size) => {
    if (t < t0 || t > t1) return;
    const a = easeOut(clamp((t - t0) / 0.3)) * (1 - clamp((t - (t1 - 0.25)) / 0.25));
    ctx.save();
    ctx.translate(W * xf, H * yf); ctx.rotate(-0.05);
    ctx.shadowColor = 'rgba(0,0,0,.85)'; ctx.shadowBlur = 18;
    drawTracked(ctx, txt, 0, 0, 9, { font: `900 ${size}px Bebas`, color: `rgba(250,247,236,${a * 0.95})` });
    ctx.restore();
  };
  graffiti('МИЯ', 19.5, 20.3, 0.235, 0.28, 78);
  graffiti('ДЕД', 21.3, 22.1, 0.230, 0.26, 82);

  // 4. логотип (36.3–39.9)
  if (t > 35.8) {
    const lt = t - 35.8;
    const a = easeOut(clamp(lt / 0.7));
    const sc = 1 + 0.04 * easeOut(clamp(lt / 2.0));
    ctx.save();
    ctx.translate(W / 2, H * 0.46); ctx.scale(sc, sc);
    ctx.shadowColor = 'rgba(0,0,0,.85)'; ctx.shadowBlur = 30;
    drawTracked(ctx, 'ГРАВИТИ', 0, -10, 12, { font: '900 92px Bebas', color: `rgba(120,214,140,${a})` });
    drawTracked(ctx, 'ФОЛС', 0, 84, 34, { font: '900 116px Bebas', color: `rgba(255,176,66,${a})` });
    ctx.restore();
    const a2 = easeOut(clamp((lt - 1.1) / 0.6));
    drawTracked(ctx, 'НИН · СЕРИЯ 01', W / 2, H * 0.775, 12, { font: '700 24px Bebas', color: `rgba(246,250,242,${a2})` });
    const a3 = easeOut(clamp((lt - 1.7) / 0.6));
    drawTracked(ctx, 'СМОТРИ, ЕСЛИ СМЕЕШЬ', W / 2, H * 0.845, 9, { font: '600 17px Mont', color: `rgba(220,232,216,${a3})` });
  }
}

async function init() {
  const map = {
    valley: [A2, 'valley.png'], valley2: [A5, 'valley2.png'], lumberjack: [A5, 'lumberjack.png'],
    tower2: [A5, 'tower2.png'], towerTxt: [A2, 'tower_text.png'],
    kidsBench: [A4, 'kids_bench.png'], gpStreet: [A4, 'grandpa_street.png'],
    street: [A2, 'street.png'], shackSign: [A4, 'shack_sign.png'],
    shopKids: [A4, 'shop_kids.png'], shop: [A2, 'shop.png'], cashiers: [A5, 'cashier.png'],
    glade: [A2, 'glade.png'], gpShop: [A4, 'grandpa_shop.png'],
    ninRun: [A3, 'nin_run.png'], forestMonster: [A5, 'forest_monster.png'],
    eyesWall: [A3, 'eyes_wall.png'], question: [A2, 'question.png'],
    hero: [A1, 'hero_composite.png'], caveSkull: [A4, 'cave_skull.png'],
    journalHand: [A1, 'journal_hand.png'], pairShop: [A3, 'pair_shop.png'],
    shackNin: [A3, 'shack_nin.png'], gpChair: [A5, 'grandpa_chair.png'],
    forestPath: [A5, 'forest_path.png'], campfire: [A2, 'campfire.png'],
    monsterCamp: [A4, 'monster_camp.png'], campNin: [A3, 'camp_nin.png'],
    attic: [A5, 'attic.png'], ninJournal: [A3, 'nin_journal.png'],
    roofNight: [A3, 'roof_night.png'], photo: [A2, 'photo.png'],
    groupPhoto: [A5, 'group_photo.png'], gnomes: [A3, 'gnomes.png'],
    villain: [A1, 'vill_void.png'], villMacro: [A3, 'vill_macro.png'],
    endShack: [A1, 'end_shack.png'], logoPlate: [A5, 'logo_plate.png'],
    logoBg: [A2, 'logo_bg.png'], grain: [A1, 'grain.png'],
  };
  const out = {};
  for (const k of Object.keys(map)) {
    const [dir, f] = map[k];
    out[k] = await loadImage(fs.readFileSync(path.join(dir, f)));
  }
  // для логотипа — затемнённый кадр
  return out;
}

function drawGrain(ctx, g, t) {
  const pat = ctx.createPattern(g, 'repeat');
  ctx.save();
  ctx.globalAlpha = 0.05; ctx.globalCompositeOperation = 'overlay';
  ctx.translate(-(t * 57) % 256, -(t * 91) % 256);
  ctx.fillStyle = pat; ctx.fillRect(0, 0, W + 256, H + 256);
  ctx.restore();
}

function drawFrame(ctx, t, assets) {
  ctx.fillStyle = '#000'; ctx.fillRect(0, 0, W, H);

  let cur = SHOTS[SHOTS.length - 1];
  for (const s of SHOTS) if (t >= s.t0 && t < s.t1) { cur = s; break; }
  const idx = SHOTS.indexOf(cur);

  const FADE = 0.14;
  if (idx > 0 && t - cur.t0 < FADE) {
    const prev = SHOTS[idx - 1];
    drawShot(ctx, prev, prev.t1 - 0.001, assets);
    ctx.save(); ctx.globalAlpha = easeOut((t - cur.t0) / FADE);
    drawShot(ctx, cur, t, assets);
    ctx.restore();
  } else {
    drawShot(ctx, cur, t, assets);
  }

  // затемнение на логотипе
  if (cur.img === 'logoPlate' || cur.img === 'logoBg') {
    const p = clamp((t - cur.t0) / (cur.t1 - cur.t0));
    ctx.fillStyle = `rgba(6,10,10,${0.35 + 0.35 * p})`;
    ctx.fillRect(0, 0, W, H);
  }

  // плавное открытие и закрытие
  if (t < 0.5) { ctx.fillStyle = `rgba(0,0,0,${1 - t / 0.5})`; ctx.fillRect(0, 0, W, H); }
  if (t > DUR - 0.6) { ctx.fillStyle = `rgba(0,0,0,${(t - (DUR - 0.6)) / 0.6})`; ctx.fillRect(0, 0, W, H); }

  const vg = ctx.createRadialGradient(W / 2, H / 2, H * 0.3, W / 2, H / 2, H * 0.95);
  vg.addColorStop(0, 'rgba(0,0,0,0)'); vg.addColorStop(1, 'rgba(0,0,0,0.55)');
  ctx.fillStyle = vg; ctx.fillRect(0, 0, W, H);

  drawGrain(ctx, assets.grain, t);
  drawOverlays(ctx, t, assets);
}

module.exports = { init, drawFrame, W, H, FPS, DUR, SHOTS };
