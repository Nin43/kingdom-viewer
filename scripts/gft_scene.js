'use strict';
/* Гравити Фолс — трейлер серии с Нином. 1280x720, 31.2 c, 8 эпизодов.
   Рисуется потоково на @napi-rs/canvas. */
const path = require('path');
const { createCanvas, loadImage, GlobalFonts } = require('../tools2d/node_modules/@napi-rs/canvas');

const ROOT = path.resolve(__dirname, '..');
GlobalFonts.registerFromPath(path.join(ROOT, 'work/fonts/BebasNeue-Regular.ttf'), 'Bebas');
GlobalFonts.registerFromPath(path.join(ROOT, 'work/fonts/Montserrat.ttf'), 'Mont');

const W = 1280, H = 720, FPS = 30;
const DUR = 31.2;

const SCENES = [
  { id: 'open',    t0: 0.0,  t1: 2.4 },
  { id: 'forest',  t0: 2.4,  t1: 7.0 },
  { id: 'shack',   t0: 7.0,  t1: 11.0 },
  { id: 'hero',    t0: 11.0, t1: 16.4 },
  { id: 'bill',    t0: 16.4, t1: 20.4 },
  { id: 'montage', t0: 20.4, t1: 23.2 },
  { id: 'title',   t0: 23.2, t1: 27.2 },
  { id: 'end',     t0: 27.2, t1: 31.2 }
];

/* ---------- утилиты ---------- */
const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
const lerp = (a, b, t) => a + (b - a) * t;
const easeOut = t => 1 - Math.pow(1 - clamp(t), 3);
const easeIn = t => Math.pow(clamp(t), 3);
const easeInOut = t => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2);
const hash = n => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
const rand = (i, s = 1) => hash(i * 1.618 + s * 7.31);

function drawTracked(ctx, text, x, y, spacing, opts = {}) {
  const { font = '900 60px Bebas', align = 'center', alpha = 1 } = opts;
  ctx.save();
  ctx.font = font;
  ctx.globalAlpha *= alpha;
  const chars = [...text];
  const widths = chars.map(c => ctx.measureText(c).width + spacing);
  const total = widths.reduce((a, b) => a + b, 0) - spacing;
  let cx = align === 'center' ? x - total / 2 : align === 'right' ? x - total : x;
  ctx.textAlign = 'left';
  chars.forEach((c, i) => {
    ctx.fillText(c, cx, y);
    cx += widths[i];
  });
  ctx.restore();
  return total;
}

function pine(ctx, x, baseY, h, w, fill) {
  ctx.fillStyle = fill;
  const tiers = 4;
  for (let i = 0; i < tiers; i++) {
    const ty = baseY - h + (h * 0.78) * (i / tiers);
    const tw = w * (0.42 + 0.19 * i);
    const th = h * 0.36;
    ctx.beginPath();
    ctx.moveTo(x, ty - th * 0.35);
    ctx.lineTo(x - tw / 2, ty + th);
    ctx.lineTo(x + tw / 2, ty + th);
    ctx.closePath();
    ctx.fill();
  }
  ctx.fillRect(x - w * 0.035, baseY - h * 0.16, w * 0.07, h * 0.16);
}

function fog(ctx, t, y, h, color, alpha, speed, seed = 0) {
  ctx.save();
  ctx.globalAlpha = alpha;
  for (let i = 0; i < 5; i++) {
    const x = ((t * speed + i * 340 + seed * 90) % (W + 700)) - 350;
    const g = ctx.createRadialGradient(x, y, 0, x, y, 420);
    g.addColorStop(0, color);
    g.addColorStop(1, 'rgba(0,0,0,0)');
    ctx.fillStyle = g;
    ctx.save();
    ctx.translate(x, y);
    ctx.scale(1, h / 420);
    ctx.beginPath();
    ctx.arc(0, 0, 420, 0, Math.PI * 2);
    ctx.fill();
    ctx.restore();
  }
  ctx.restore();
}

function grain(ctx, t) {
  const n = grain.tiles;
  if (!n) return;
  ctx.save();
  ctx.globalAlpha = 0.055;
  ctx.globalCompositeOperation = 'overlay';
  const idx = Math.floor(t * 24) % n.length;
  const tile = n[idx];
  const ox = -Math.floor(rand(Math.floor(t * 24), 3) * 200);
  const oy = -Math.floor(rand(Math.floor(t * 24), 5) * 200);
  for (let y = oy; y < H; y += 256) for (let x = ox; x < W; x += 256) ctx.drawImage(tile, x, y);
  ctx.restore();
}

function vignette(ctx, strength = 0.55) {
  const g = ctx.createRadialGradient(W / 2, H * 0.48, H * 0.25, W / 2, H * 0.5, H * 0.95);
  g.addColorStop(0, 'rgba(0,0,0,0)');
  g.addColorStop(1, `rgba(0,0,0,${strength})`);
  ctx.fillStyle = g;
  ctx.fillRect(0, 0, W, H);
}

function shake(ctx, amount, seedT) {
  const dx = (rand(Math.floor(seedT * 60), 11) - 0.5) * amount;
  const dy = (rand(Math.floor(seedT * 60), 17) - 0.5) * amount;
  ctx.translate(dx, dy);
}

function flash(ctx, a, color = '255,255,255') {
  if (a <= 0) return;
  ctx.fillStyle = `rgba(${color},${a})`;
  ctx.fillRect(0, 0, W, H);
}

function eye(ctx, x, y, r, pupil, look = { x: 0, y: 0 }) {
  ctx.save();
  ctx.translate(x, y);
  ctx.fillStyle = '#f4efe2';
  ctx.beginPath(); ctx.ellipse(0, 0, r, r * 0.66, 0, 0, Math.PI * 2); ctx.fill();
  ctx.fillStyle = pupil;
  ctx.save();
  ctx.beginPath(); ctx.ellipse(0, 0, r, r * 0.66, 0, 0, Math.PI * 2); ctx.clip();
  ctx.beginPath();
  ctx.ellipse(look.x * r * 0.32, look.y * r * 0.26, r * 0.16, r * 0.52, 0, 0, Math.PI * 2);
  ctx.fill();
  ctx.restore();
  ctx.strokeStyle = 'rgba(0,0,0,.55)'; ctx.lineWidth = r * 0.07;
  ctx.beginPath(); ctx.ellipse(0, 0, r, r * 0.66, 0, 0, Math.PI * 2); ctx.stroke();
  ctx.restore();
}

/* ---------- эпизоды ---------- */
function sceneOpen(ctx, lt, d) {
  ctx.fillStyle = '#05080a'; ctx.fillRect(0, 0, W, H);
  const flick = lt < 0.35 ? 0 : (0.55 + 0.45 * Math.sin(lt * 34));
  ctx.save();
  ctx.textAlign = 'center';
  ctx.font = '600 30px Mont';
  ctx.fillStyle = 'rgba(126,190,186,' + (0.85 * flick) + ')';
  drawTracked(ctx, 'ЭТОМУ ГОРОДУ', W / 2, H / 2 - 26, 9, { font: '600 30px Mont', alpha: flick });
  const a2 = clamp((lt - 0.75) / 0.5);
  if (a2 > 0) {
    ctx.fillStyle = 'rgba(233,238,230,' + a2 + ')';
    drawTracked(ctx, 'НЕЛЬЗЯ ВЕРИТЬ', W / 2, H / 2 + 34, 12, { font: '900 62px Bebas', alpha: a2 });
  }
  ctx.restore();
  ctx.globalAlpha = clamp(lt / 0.4) * 0.9;
  fog(ctx, lt, H * 0.85, H * 0.5, 'rgba(90,140,138,0.12)', 0.6, 60);
  ctx.globalAlpha = 1;
  const fadeOut = clamp((d - lt) / 0.35);
  flash(ctx, 1 - fadeOut, '0,0,0');
}

function sceneForest(ctx, lt, d) {
  const sky = ctx.createLinearGradient(0, 0, 0, H);
  sky.addColorStop(0, '#07161b');
  sky.addColorStop(0.45, '#0d2b2c');
  sky.addColorStop(1, '#123c38');
  ctx.fillStyle = sky; ctx.fillRect(0, 0, W, H);

  // луна
  const mx = W * 0.78, my = H * 0.24 + Math.sin(lt * 0.4) * 6;
  const mg = ctx.createRadialGradient(mx, my, 20, mx, my, 210);
  mg.addColorStop(0, 'rgba(226,240,208,0.45)');
  mg.addColorStop(1, 'rgba(226,240,208,0)');
  ctx.fillStyle = mg; ctx.beginPath(); ctx.arc(mx, my, 210, 0, Math.PI * 2); ctx.fill();
  ctx.fillStyle = '#e6f0d6';
  ctx.beginPath(); ctx.arc(mx, my, 46, 0, Math.PI * 2); ctx.fill();
  ctx.fillStyle = 'rgba(180,200,170,.35)';
  ctx.beginPath(); ctx.arc(mx - 12, my - 8, 9, 0, Math.PI * 2); ctx.fill();
  ctx.beginPath(); ctx.arc(mx + 14, my + 10, 6, 0, Math.PI * 2); ctx.fill();

  // звёзды
  for (let i = 0; i < 90; i++) {
    const x = rand(i, 1) * W, y = rand(i, 2) * H * 0.55;
    const tw = 0.35 + 0.65 * Math.abs(Math.sin(lt * (0.8 + rand(i, 7)) + i));
    ctx.fillStyle = `rgba(220,240,225,${0.10 + tw * 0.42})`;
    ctx.fillRect(x, y, 1.6, 1.6);
  }

  // три плана леса с параллаксом
  const pan = easeInOut(lt / d);
  const layers = [
    { n: 20, h: 300, y: H * 0.86, col: '#0a2326', sp: 26, w: 130 },
    { n: 16, h: 420, y: H * 0.93, col: '#07191c', sp: 48, w: 190 },
    { n: 12, h: 560, y: H * 1.02, col: '#040f11', sp: 78, w: 260 }
  ];
  layers.forEach((L, li) => {
    for (let i = 0; i < L.n; i++) {
      const base = rand(i + li * 31, 4) * (W + 400) - 200 - pan * L.sp;
      pine(ctx, base, L.y, L.h * (0.75 + rand(i + li * 17, 6) * 0.4), L.w * (0.8 + rand(i, 9) * 0.5), L.col);
    }
    if (li < 2) fog(ctx, lt, L.y - 30, 320, 'rgba(120,175,170,0.10)', 0.85, 40 + li * 25, li);
  });

  // светлячки
  for (let i = 0; i < 26; i++) {
    const x = (rand(i, 12) * W + Math.sin(lt * 0.6 + i) * 18);
    const y = H * 0.45 + rand(i, 13) * H * 0.42 + Math.cos(lt * 0.5 + i * 2) * 14;
    const a = 0.25 + 0.6 * Math.abs(Math.sin(lt * 1.6 + i));
    const g = ctx.createRadialGradient(x, y, 0, x, y, 14);
    g.addColorStop(0, `rgba(180,255,190,${a})`);
    g.addColorStop(1, 'rgba(180,255,190,0)');
    ctx.fillStyle = g; ctx.beginPath(); ctx.arc(x, y, 14, 0, Math.PI * 2); ctx.fill();
  }

  fog(ctx, lt, H * 0.72, H * 0.55, 'rgba(140,195,190,0.12)', 0.7, 55, 3);

  // скрим + текст
  const a = easeOut(clamp((lt - 0.5) / 0.7));
  const scrim = ctx.createLinearGradient(0, H * 0.55, 0, H);
  scrim.addColorStop(0, 'rgba(3,10,12,0)');
  scrim.addColorStop(1, `rgba(3,10,12,${0.72 * a})`);
  ctx.fillStyle = scrim; ctx.fillRect(0, H * 0.55, W, H * 0.45);
  ctx.save();
  ctx.shadowColor = 'rgba(0,0,0,.95)'; ctx.shadowBlur = 22;
  ctx.fillStyle = `rgba(240,246,236,${a})`;
  drawTracked(ctx, 'ТАМ, ГДЕ КОНЧАЮТСЯ', W / 2, H * 0.815, 8, { font: '600 27px Mont', alpha: a });
  ctx.fillStyle = `rgba(255,246,222,${a})`;
  drawTracked(ctx, 'КАРТЫ', W / 2, H * 0.815 + 56, 18, { font: '900 64px Bebas', alpha: a });
  ctx.restore();
}

function sceneShack(ctx, lt, d) {
  const sky = ctx.createLinearGradient(0, 0, 0, H);
  sky.addColorStop(0, '#061018');
  sky.addColorStop(0.5, '#0d2a2e');
  sky.addColorStop(1, '#15413c');
  ctx.fillStyle = sky; ctx.fillRect(0, 0, W, H);

  for (let i = 0; i < 80; i++) {
    const x = rand(i, 21) * W, y = rand(i, 22) * H * 0.52;
    ctx.fillStyle = `rgba(214,236,222,${0.08 + 0.32 * Math.abs(Math.sin(lt + i))})`;
    ctx.fillRect(x, y, 1.6, 1.6);
  }
  // луна
  const mx = W * 0.16, my = H * 0.2;
  const mg = ctx.createRadialGradient(mx, my, 8, mx, my, 200);
  mg.addColorStop(0, 'rgba(214,236,206,0.34)');
  mg.addColorStop(1, 'rgba(214,236,206,0)');
  ctx.fillStyle = mg; ctx.beginPath(); ctx.arc(mx, my, 200, 0, Math.PI * 2); ctx.fill();
  ctx.fillStyle = '#e8f2d9'; ctx.beginPath(); ctx.arc(mx, my, 40, 0, Math.PI * 2); ctx.fill();

  // вспышки
  const boom = Math.max(0, 1 - Math.abs(lt - 2.1) / 0.16) + Math.max(0, 1 - Math.abs(lt - 3.35) / 0.13);

  // дальний лес
  for (let i = 0; i < 18; i++) pine(ctx, rand(i, 31) * W, H * 0.9, 210 + rand(i, 32) * 180, 120, '#082024');

  // --- хижина ---
  const cx = W / 2, base = H * 0.86;
  const bw = 700, bh = 290, topY = base - bh;
  const zoom = 1 + 0.035 * (lt / d);
  ctx.save();
  ctx.translate(cx, base);
  ctx.scale(zoom, zoom);
  ctx.translate(-cx, -base);

  // корпус
  const bodyGrad = ctx.createLinearGradient(0, topY, 0, base);
  bodyGrad.addColorStop(0, '#123037');
  bodyGrad.addColorStop(1, '#060f13');
  ctx.fillStyle = bodyGrad;
  ctx.fillRect(cx - bw / 2, topY, bw, bh);

  // доски
  ctx.strokeStyle = 'rgba(6,18,20,.55)'; ctx.lineWidth = 2;
  for (let y = topY + 16; y < base; y += 22) {
    ctx.beginPath(); ctx.moveTo(cx - bw / 2, y); ctx.lineTo(cx + bw / 2, y); ctx.stroke();
  }

  // крыша с большим свесом
  ctx.fillStyle = '#050f13';
  ctx.beginPath();
  ctx.moveTo(cx - bw / 2 - 70, topY + 6);
  ctx.lineTo(cx, topY - 170);
  ctx.lineTo(cx + bw / 2 + 70, topY + 6);
  ctx.closePath(); ctx.fill();
  // конёк и рёбра — подсветка
  ctx.strokeStyle = `rgba(120,190,185,${0.30 + boom * 0.5})`; ctx.lineWidth = 3;
  ctx.beginPath();
  ctx.moveTo(cx - bw / 2 - 70, topY + 6);
  ctx.lineTo(cx, topY - 170);
  ctx.lineTo(cx + bw / 2 + 70, topY + 6);
  ctx.stroke();

  // труба
  ctx.fillStyle = '#07161a';
  ctx.fillRect(cx + 130, topY - 150, 54, 100);
  ctx.fillStyle = 'rgba(140,190,185,.20)';
  ctx.fillRect(cx + 130, topY - 150, 54, 6);

  // крыльцо + столбы
  ctx.fillStyle = '#0b1e22';
  ctx.fillRect(cx - bw / 2 - 30, base - 96, bw + 60, 16);
  for (const px of [cx - bw / 2 - 20, cx + bw / 2 + 6]) ctx.fillRect(px, base - 96, 16, 96);
  for (const px of [cx - 160, cx + 150]) ctx.fillRect(px, base - 96, 14, 96);

  // окна
  const flick = 0.80 + 0.20 * Math.sin(lt * 7.7) * Math.sin(lt * 2.3);
  const wins = [[cx - 250, topY + 60, 110, 120], [cx - 60, topY + 60, 110, 120], [cx + 175, topY + 78, 96, 96]];
  for (const [wx, wy, ww, wh] of wins) {
    const g = ctx.createRadialGradient(wx + ww / 2, wy + wh / 2, 6, wx + ww / 2, wy + wh / 2, 190);
    g.addColorStop(0, `rgba(255,168,60,${0.78 * flick})`);
    g.addColorStop(1, 'rgba(255,150,40,0)');
    ctx.fillStyle = g; ctx.beginPath(); ctx.arc(wx + ww / 2, wy + wh / 2, 190, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = `rgba(255,196,104,${0.95 * flick})`;
    ctx.fillRect(wx, wy, ww, wh);
    ctx.fillStyle = 'rgba(40,24,10,.6)';
    ctx.fillRect(wx + ww / 2 - 4, wy, 8, wh);
    ctx.fillRect(wx, wy + wh / 2 - 4, ww, 8);
    ctx.strokeStyle = 'rgba(8,20,22,.9)'; ctx.lineWidth = 4;
    ctx.strokeRect(wx, wy, ww, wh);
  }

  // дверь
  ctx.fillStyle = '#08171b';
  ctx.fillRect(cx + 285, base - 150, 90, 150);
  ctx.fillStyle = 'rgba(255,190,90,.55)';
  ctx.fillRect(cx + 285, base - 150, 90, 6);

  // вывеска
  ctx.save();
  ctx.translate(cx, topY + 34);
  ctx.rotate(-0.02);
  ctx.fillStyle = '#0e2429';
  ctx.fillRect(-215, -36, 430, 72);
  ctx.strokeStyle = `rgba(226,238,222,${0.45 + boom * 0.4})`; ctx.lineWidth = 3;
  ctx.strokeRect(-215, -36, 430, 72);
  ctx.shadowColor = 'rgba(0,0,0,.8)'; ctx.shadowBlur = 12;
  ctx.fillStyle = `rgba(238,244,226,${0.95 * flick})`;
  drawTracked(ctx, 'ЛАЧУГА ТАЙН', 0, 14, 8, { font: '900 46px Bebas' });
  ctx.restore();

  // тотем слева
  ctx.fillStyle = '#071619';
  ctx.fillRect(cx - bw / 2 - 130, base - 220, 58, 220);
  ctx.fillStyle = `rgba(160,190,180,${0.16 + boom * 0.25})`;
  for (let i = 0; i < 4; i++) ctx.fillRect(cx - bw / 2 - 122, base - 206 + i * 52, 42, 10);
  ctx.restore();

  flash(ctx, boom * 0.42, '190,225,250');
  fog(ctx, lt, H * 0.97, 300, 'rgba(130,190,180,0.10)', 0.7, 45, 7);
  fog(ctx, lt, H * 0.84, 240, 'rgba(120,175,175,0.07)', 0.5, 70, 11);

  const a = easeOut(clamp((lt - 0.4) / 0.6));
  ctx.save();
  ctx.shadowColor = 'rgba(0,0,0,.9)'; ctx.shadowBlur = 20;
  ctx.fillStyle = `rgba(238,244,234,${a})`;
  drawTracked(ctx, 'ЗДЕСЬ НЕ РАБОТАЕТ СВЯЗЬ', W / 2, H * 0.115, 7, { font: '600 27px Mont', alpha: a });
  ctx.restore();
}

function sceneHero(ctx, lt, d, assets) {
  // фон: глубокая ночь + неоновый ореол (наследие Нина)
  const g = ctx.createRadialGradient(W / 2, H * 0.55, 60, W / 2, H * 0.55, W * 0.62);
  g.addColorStop(0, 'rgba(32,120,140,0.55)');
  g.addColorStop(0.5, 'rgba(12,44,60,0.9)');
  g.addColorStop(1, '#04100f');
  ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);

  // лучи
  ctx.save();
  ctx.translate(W / 2, H * 0.55);
  for (let i = 0; i < 18; i++) {
    const a = (i / 18) * Math.PI * 2 + lt * 0.12;
    ctx.rotate(Math.PI * 2 / 18);
    const grd = ctx.createLinearGradient(0, 0, 520, 0);
    grd.addColorStop(0, `rgba(90,225,255,${0.055 + 0.03 * Math.sin(lt * 2 + i)})`);
    grd.addColorStop(1, 'rgba(90,225,255,0)');
    ctx.fillStyle = grd;
    ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(560, -26); ctx.lineTo(560, 26); ctx.closePath(); ctx.fill();
  }
  ctx.restore();

  // земля
  ctx.fillStyle = 'rgba(4,12,14,0.85)';
  ctx.beginPath(); ctx.ellipse(W / 2, H * 0.965, W * 0.7, 120, 0, 0, Math.PI * 2); ctx.fill();

  // неоновые кольца под ногами
  for (let i = 0; i < 3; i++) {
    const ph = (lt * 0.55 + i / 3) % 1;
    ctx.strokeStyle = `rgba(70,230,255,${0.35 * (1 - ph)})`;
    ctx.lineWidth = 3;
    ctx.beginPath(); ctx.ellipse(W / 2, H * 0.945, 150 + ph * 300, 26 + ph * 46, 0, 0, Math.PI * 2); ctx.stroke();
  }

  // герой
  const appear = easeOut(clamp(lt / 1.0));
  const scale = lerp(0.86, 1, appear) * (1 + 0.012 * Math.sin(lt * 1.6));
  const bob = Math.sin(lt * 1.7) * 5;
  const img = lt > 3.9 ? assets.point : lt > 1.6 ? assets.walk : assets.front;
  const ih = 545, iw = img.width * (ih / img.height);
  ctx.save();
  ctx.globalAlpha = appear;
  ctx.translate(W / 2, H * 0.965 + bob);
  ctx.scale(scale, scale);
  // свечение позади
  const hg = ctx.createRadialGradient(0, -ih * 0.45, 30, 0, -ih * 0.45, 420);
  hg.addColorStop(0, 'rgba(90,225,255,0.30)');
  hg.addColorStop(1, 'rgba(90,225,255,0)');
  ctx.fillStyle = hg; ctx.beginPath(); ctx.arc(0, -ih * 0.45, 420, 0, Math.PI * 2); ctx.fill();
  // тень
  ctx.fillStyle = 'rgba(0,0,0,.45)';
  ctx.beginPath(); ctx.ellipse(0, 0, iw * 0.42, 16, 0, 0, Math.PI * 2); ctx.fill();
  ctx.drawImage(img, -iw / 2, -ih, iw, ih);
  ctx.restore();

  // частицы
  for (let i = 0; i < 40; i++) {
    const px = W / 2 + (rand(i, 41) - 0.5) * 900;
    const sp = 0.25 + rand(i, 42) * 0.6;
    const py = H - ((lt * 90 * sp + rand(i, 43) * H) % H);
    const a = 0.25 + 0.55 * Math.abs(Math.sin(lt * 2 + i));
    ctx.fillStyle = `rgba(120,235,255,${a * 0.7})`;
    ctx.fillRect(px, py, 2.2, 2.2);
  }

  // имя
  const nA = easeOut(clamp((lt - 0.6) / 0.8));
  if (nA > 0) {
    ctx.save();
    ctx.shadowColor = 'rgba(60,220,255,.75)'; ctx.shadowBlur = 34;
    ctx.fillStyle = `rgba(240,252,255,${nA})`;
    drawTracked(ctx, 'НИН', W / 2, H * 0.165, 32, { font: '900 116px Bebas', alpha: nA });
    ctx.restore();
    const sA = easeOut(clamp((lt - 1.5) / 0.7));
    ctx.fillStyle = `rgba(160,225,235,${sA * 0.9})`;
    drawTracked(ctx, 'ОН ПРИЕХАЛ НА ЛЕТО', W / 2, H * 0.165 + 42, 11, { font: '600 20px Mont', alpha: sA });
  }

  // вспышка на появлении
  flash(ctx, Math.max(0, 1 - lt / 0.22) * 0.8, '180,240,255');
}

function sceneBill(ctx, lt, d) {
  const g = ctx.createRadialGradient(W / 2, H * 0.46, 40, W / 2, H * 0.46, W * 0.7);
  g.addColorStop(0, 'rgba(70,40,10,0.55)');
  g.addColorStop(1, '#050a0b');
  ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);

  // вращающиеся лучи
  ctx.save();
  ctx.translate(W / 2, H * 0.46);
  for (let i = 0; i < 16; i++) {
    ctx.rotate(Math.PI * 2 / 16);
    const grd = ctx.createLinearGradient(0, 0, 700, 0);
    grd.addColorStop(0, 'rgba(255,190,60,0.10)');
    grd.addColorStop(1, 'rgba(255,190,60,0)');
    ctx.fillStyle = grd;
    ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(760, -34); ctx.lineTo(760, 34); ctx.closePath(); ctx.fill();
  }
  ctx.restore();

  const inA = easeOut(clamp(lt / 0.6));
  const s = lerp(0.7, 1, inA);
  const cx = W / 2, cy = H * 0.5;

  ctx.save();
  ctx.translate(cx, cy);
  ctx.scale(s, s);
  ctx.rotate(Math.sin(lt * 0.9) * 0.02);
  ctx.globalAlpha = inA;

  // тело-треугольник
  const R = 190;
  const tri = (rr, fill, stroke, lw) => {
    ctx.beginPath();
    ctx.moveTo(0, -rr);
    ctx.lineTo(rr * 0.93, rr * 0.62);
    ctx.lineTo(-rr * 0.93, rr * 0.62);
    ctx.closePath();
    if (fill) { ctx.fillStyle = fill; ctx.fill(); }
    if (stroke) { ctx.strokeStyle = stroke; ctx.lineWidth = lw || 4; ctx.stroke(); }
  };
  ctx.shadowColor = 'rgba(255,200,60,.55)'; ctx.shadowBlur = 40;
  tri(R, '#ffd23f', '#3a2c0a', 6);
  ctx.shadowBlur = 0;

  // кирпичи
  ctx.save();
  ctx.beginPath();
  ctx.moveTo(0, -R); ctx.lineTo(R * 0.93, R * 0.62); ctx.lineTo(-R * 0.93, R * 0.62); ctx.closePath();
  ctx.clip();
  ctx.strokeStyle = 'rgba(120,90,20,.45)'; ctx.lineWidth = 2;
  for (let y = -R; y < R; y += 26) {
    ctx.beginPath(); ctx.moveTo(-R, y); ctx.lineTo(R, y); ctx.stroke();
    const off = (Math.round((y + R) / 26) % 2) * 30;
    for (let x = -R + off; x < R; x += 60) {
      ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x, y + 26); ctx.stroke();
    }
  }
  ctx.restore();

  // цилиндр
  ctx.fillStyle = '#241a06';
  ctx.fillRect(-62, -R - 58, 124, 16);
  ctx.beginPath();
  ctx.moveTo(-46, -R - 58); ctx.lineTo(46, -R - 58);
  ctx.lineTo(38, -R + 8); ctx.lineTo(-38, -R + 8); ctx.closePath(); ctx.fill();
  ctx.fillStyle = '#0f0b03';
  ctx.fillRect(-46, -R - 52, 92, 12);

  // глаз
  const look = { x: Math.sin(lt * 1.1) * 0.9, y: Math.cos(lt * 0.8) * 0.5 };
  ctx.fillStyle = '#f7f2e2';
  ctx.beginPath(); ctx.ellipse(0, -R * 0.12, 74, 52, 0, 0, Math.PI * 2); ctx.fill();
  ctx.save();
  ctx.beginPath(); ctx.ellipse(0, -R * 0.12, 74, 52, 0, 0, Math.PI * 2); ctx.clip();
  ctx.fillStyle = '#0b0906';
  ctx.beginPath(); ctx.ellipse(look.x * 26, -R * 0.12 + look.y * 14, 11, 44, 0, 0, Math.PI * 2); ctx.fill();
  ctx.restore();
  ctx.strokeStyle = '#241a06'; ctx.lineWidth = 4;
  ctx.beginPath(); ctx.ellipse(0, -R * 0.12, 74, 52, 0, 0, Math.PI * 2); ctx.stroke();

  // бабочка
  ctx.fillStyle = '#1b1405';
  ctx.beginPath(); ctx.moveTo(0, R * 0.34); ctx.lineTo(-44, R * 0.22); ctx.lineTo(-44, R * 0.5); ctx.closePath(); ctx.fill();
  ctx.beginPath(); ctx.moveTo(0, R * 0.34); ctx.lineTo(44, R * 0.22); ctx.lineTo(44, R * 0.5); ctx.closePath(); ctx.fill();

  // руки и ноги
  ctx.strokeStyle = '#1b1405'; ctx.lineWidth = 5; ctx.lineCap = 'round';
  const wave = Math.sin(lt * 3) * 10;
  ctx.beginPath(); ctx.moveTo(-R * 0.55, R * 0.1); ctx.quadraticCurveTo(-R * 0.9, R * 0.1 + wave, -R * 1.05, R * 0.42); ctx.stroke();
  ctx.beginPath(); ctx.moveTo(R * 0.55, R * 0.1); ctx.quadraticCurveTo(R * 0.9, R * 0.1 - wave, R * 1.05, R * 0.42); ctx.stroke();
  ctx.beginPath(); ctx.moveTo(-30, R * 0.58); ctx.lineTo(-40, R * 0.95); ctx.stroke();
  ctx.beginPath(); ctx.moveTo(30, R * 0.58); ctx.lineTo(40, R * 0.95); ctx.stroke();
  ctx.restore();

  // глитч
  const g1 = Math.max(0, 1 - Math.abs(lt - 1.15) / 0.16) + Math.max(0, 1 - Math.abs(lt - 2.55) / 0.18);
  if (g1 > 0.01 && Math.floor(lt * 18) % 2 === 0) {
    const y0 = H * 0.3, hh = 60 + rand(Math.floor(lt * 30), 51) * 120;
    const shift = (rand(Math.floor(lt * 30), 52) - 0.5) * 80 * g1;
    const strip = ctx.getImageData(0, y0, W, hh);
    ctx.putImageData(strip, shift, y0);
  }
  flash(ctx, g1 * 0.12, '255,220,150');

  // текст
  const a = easeOut(clamp((lt - 0.5) / 0.6));
  ctx.save();
  ctx.shadowColor = 'rgba(0,0,0,.9)'; ctx.shadowBlur = 18;
  ctx.fillStyle = `rgba(240,232,205,${a})`;
  drawTracked(ctx, 'ОН ВИДИТ СКВОЗЬ ТЕБЯ', W / 2, H * 0.885, 8, { font: '900 46px Bebas', alpha: a });
  ctx.restore();
}

function sceneMontage(ctx, lt, d, assets) {
  const cuts = [
    { t: 0.0, kind: 'eye',    word: 'ШИФРЫ' },
    { t: 0.7, kind: 'journal', word: 'ТАЙНЫ' },
    { t: 1.4, kind: 'forest', word: 'ЛОВУШКИ' },
    { t: 2.1, kind: 'static', word: 'ТРЕУГОЛЬНИК' }
  ];
  const cur = cuts.filter(c => lt >= c.t).pop() || cuts[0];
  const local = lt - cur.t;

  if (cur.kind === 'eye') {
    ctx.fillStyle = '#06100f'; ctx.fillRect(0, 0, W, H);
    const k = 1 + local * 0.3;
    ctx.save(); ctx.translate(W / 2, H / 2); ctx.scale(k, k);
    eye(ctx, 0, 0, 300, '#1b1405', { x: Math.sin(local * 8) * 0.7, y: 0.1 });
    ctx.restore();
  } else if (cur.kind === 'journal') {
    ctx.fillStyle = '#c9b48a'; ctx.fillRect(0, 0, W, H);
    ctx.fillStyle = 'rgba(120,95,60,.35)';
    for (let i = 0; i < 22; i++) ctx.fillRect(60, 70 + i * 26, W - 120, 1.5);
    ctx.strokeStyle = '#3b2c18'; ctx.lineWidth = 5;
    // набросок треугольника
    ctx.beginPath(); ctx.moveTo(W / 2, 170); ctx.lineTo(W / 2 + 170, 470); ctx.lineTo(W / 2 - 170, 470); ctx.closePath(); ctx.stroke();
    ctx.beginPath(); ctx.ellipse(W / 2, 350, 52, 36, 0, 0, Math.PI * 2); ctx.stroke();
    ctx.fillStyle = '#3b2c18'; ctx.font = '900 120px Bebas'; ctx.textAlign = 'center';
    ctx.fillText('3', 130, 620);
    ctx.font = '600 30px Mont'; ctx.textAlign = 'left';
    ctx.fillText('ДОВЕРЯЙ  НИКОМУ', 250, 600);
    ctx.globalAlpha = 0.25; ctx.fillStyle = '#6b4f2a';
    ctx.fillRect(0, 0, W, 40); ctx.fillRect(0, H - 30, W, 30); ctx.globalAlpha = 1;
  } else if (cur.kind === 'forest') {
    const sky = ctx.createLinearGradient(0, 0, 0, H);
    sky.addColorStop(0, '#08161b'); sky.addColorStop(1, '#123c38');
    ctx.fillStyle = sky; ctx.fillRect(0, 0, W, H);
    for (let i = 0; i < 16; i++) pine(ctx, rand(i, 61) * W, H, 380 + rand(i, 62) * 320, 190, '#04100f');
    const beam = ctx.createLinearGradient(W * 0.2, 0, W * 0.45, H);
    beam.addColorStop(0, 'rgba(255,240,190,0.30)');
    beam.addColorStop(1, 'rgba(255,240,190,0)');
    ctx.fillStyle = beam;
    ctx.beginPath(); ctx.moveTo(W * 0.2, -20); ctx.lineTo(W * 0.34, -20); ctx.lineTo(W * 0.62, H); ctx.lineTo(W * 0.3, H); ctx.closePath(); ctx.fill();
  } else {
    ctx.fillStyle = '#05080a'; ctx.fillRect(0, 0, W, H);
    for (let i = 0; i < 2600; i++) {
      const v = Math.floor(rand(i + Math.floor(lt * 40) * 91, 71) * 255);
      ctx.fillStyle = `rgb(${v},${v},${v})`;
      ctx.fillRect(rand(i, 72) * W, rand(i, 73) * H, 2.2, 2.2);
    }
    ctx.strokeStyle = 'rgba(255,210,63,.95)'; ctx.lineWidth = 6;
    ctx.beginPath(); ctx.moveTo(W / 2, H * 0.22); ctx.lineTo(W / 2 + 150, H * 0.76); ctx.lineTo(W / 2 - 150, H * 0.76); ctx.closePath(); ctx.stroke();
    ctx.fillStyle = 'rgba(255,210,63,.95)';
    ctx.beginPath(); ctx.ellipse(W / 2, H * 0.6, 30, 20, 0, 0, Math.PI * 2); ctx.fill();
  }

  // удар + слово
  const hit = Math.max(0, 1 - local / 0.16);
  flash(ctx, hit * 0.55, cur.kind === 'journal' ? '255,255,255' : '220,255,255');
  const a = clamp(local / 0.12);
  ctx.save();
  ctx.shadowColor = 'rgba(0,0,0,.9)'; ctx.shadowBlur = 24;
  ctx.fillStyle = cur.kind === 'journal' ? `rgba(40,28,12,${a})` : `rgba(245,250,245,${a})`;
  const sc = 1 + (1 - easeOut(clamp(local / 0.3))) * 0.12;
  ctx.translate(W / 2, H * 0.84); ctx.scale(sc, sc);
  drawTracked(ctx, cur.word, 0, 0, 12, { font: '900 78px Bebas', alpha: a });
  ctx.restore();
}

function sceneTitle(ctx, lt, d) {
  const g = ctx.createRadialGradient(W / 2, H * 0.42, 40, W / 2, H * 0.5, W * 0.75);
  g.addColorStop(0, 'rgba(24,86,96,0.85)');
  g.addColorStop(1, '#04100f');
  ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);

  fog(ctx, lt, H * 0.78, H * 0.55, 'rgba(120,200,190,0.13)', 0.8, 40, 9);

  for (let i = 0; i < 60; i++) {
    const px = W / 2 + (rand(i, 81) - 0.5) * 1200;
    const py = H - ((lt * (40 + rand(i, 82) * 90) + rand(i, 83) * H) % H);
    ctx.fillStyle = `rgba(150,240,230,${0.12 + 0.3 * Math.abs(Math.sin(lt + i))})`;
    ctx.fillRect(px, py, 2, 2);
  }

  const s = 1 + Math.max(0, 1 - easeOut(clamp(lt / 1.2))) * 0.16;
  const a1 = easeOut(clamp(lt / 0.5));
  ctx.save();
  ctx.translate(W / 2, H * 0.44); ctx.scale(s, s);
  ctx.shadowColor = 'rgba(70,230,255,.55)'; ctx.shadowBlur = 40;
  ctx.fillStyle = `rgba(236,250,248,${a1})`;
  drawTracked(ctx, 'ГРАВИТИ', 0, -18, 22, { font: '900 104px Bebas', alpha: a1 });
  ctx.fillStyle = `rgba(255,214,92,${a1})`;
  ctx.shadowColor = 'rgba(255,190,60,.5)';
  drawTracked(ctx, 'ФОЛС', 0, 96, 30, { font: '900 136px Bebas', alpha: a1 });
  ctx.restore();

  const lineA = easeOut(clamp((lt - 0.5) / 0.5));
  ctx.strokeStyle = `rgba(120,235,235,${lineA * 0.75})`;
  ctx.lineWidth = 3;
  ctx.beginPath();
  ctx.moveTo(W / 2 - 260 * lineA, H * 0.63);
  ctx.lineTo(W / 2 + 260 * lineA, H * 0.63);
  ctx.stroke();

  const tag = easeOut(clamp((lt - 2.0) / 0.8));
  ctx.fillStyle = `rgba(226,240,235,${tag})`;
  drawTracked(ctx, 'ЭТИМ ЛЕТОМ ВСЁ ИЗМЕНИТСЯ', W / 2, H * 0.72, 8, { font: '600 27px Mont', alpha: tag });

  flash(ctx, Math.max(0, 1 - lt / 0.25) * 0.6, '200,245,255');
}

function sceneEnd(ctx, lt, d, assets) {
  ctx.fillStyle = '#04090b'; ctx.fillRect(0, 0, W, H);

  // маленький Нин с мигающим глазом (рисуем силуэт + неон)
  const a = easeOut(clamp(lt / 0.6));
  const cy = H * 0.40;
  ctx.save();
  ctx.globalAlpha = a;
  ctx.translate(W / 2, cy);
  const glow = ctx.createRadialGradient(0, 0, 10, 0, 0, 240);
  glow.addColorStop(0, 'rgba(70,225,255,0.18)');
  glow.addColorStop(1, 'rgba(70,225,255,0)');
  ctx.fillStyle = glow; ctx.beginPath(); ctx.arc(0, 0, 240, 0, Math.PI * 2); ctx.fill();

  const ih = 430, iw = assets.front.width * (ih / assets.front.height);
  ctx.drawImage(assets.front, -iw / 2, -ih / 2, iw, ih);
  ctx.restore();

  const blinkPhase = (lt % 3.1);
  const closed = blinkPhase > 2.95 && blinkPhase < 3.12;

  const t1 = easeOut(clamp((lt - 0.7) / 0.7));
  ctx.fillStyle = `rgba(232,244,238,${t1})`;
  drawTracked(ctx, 'СЕРИЯ 01 · НИН', W / 2, H * 0.80, 12, { font: '900 44px Bebas', alpha: t1 });
  const t2 = easeOut(clamp((lt - 1.5) / 0.8));
  ctx.fillStyle = `rgba(150,215,215,${t2})`;
  drawTracked(ctx, 'СМОТРИ, ЕСЛИ СМЕЕШЬ', W / 2, H * 0.875, 9, { font: '600 22px Mont', alpha: t2 });

  // закрытие кадра
  flash(ctx, clamp((lt - (d - 0.7)) / 0.7), '0,0,0');
}

/* ---------- сборка ---------- */
async function init() {
  const A = {};
  A.front = await loadImage(path.join(ROOT, 'work/gft/n_front.png'));
  A.point = await loadImage(path.join(ROOT, 'work/gft/n_point.png'));
  A.walk = await loadImage(path.join(ROOT, 'work/gft/n_walk.png'));
  A.quarter = await loadImage(path.join(ROOT, 'work/gft/n_34.png'));

  const tiles = [];
  for (let k = 0; k < 4; k++) {
    const c = createCanvas(256, 256);
    const g = c.getContext('2d');
    const id = g.createImageData(256, 256);
    for (let i = 0; i < id.data.length; i += 4) {
      const v = 90 + Math.random() * 130;
      id.data[i] = v; id.data[i + 1] = v; id.data[i + 2] = v; id.data[i + 3] = 255;
    }
    g.putImageData(id, 0, 0);
    tiles.push(c);
  }
  grain.tiles = tiles;
  return A;
}

function drawFrame(ctx, t, assets) {
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  ctx.globalAlpha = 1;
  ctx.fillStyle = '#000'; ctx.fillRect(0, 0, W, H);
  const sc = SCENES.find(s => t >= s.t0 && t < s.t1) || SCENES[SCENES.length - 1];
  const lt = t - sc.t0, d = sc.t1 - sc.t0;

  ctx.save();
  if (sc.id === 'title' || sc.id === 'montage' || sc.id === 'bill') shake(ctx, sc.id === 'title' ? 3 : 2, t);
  switch (sc.id) {
    case 'open': sceneOpen(ctx, lt, d); break;
    case 'forest': sceneForest(ctx, lt, d); break;
    case 'shack': sceneShack(ctx, lt, d); break;
    case 'hero': sceneHero(ctx, lt, d, assets); break;
    case 'bill': sceneBill(ctx, lt, d); break;
    case 'montage': sceneMontage(ctx, lt, d, assets); break;
    case 'title': sceneTitle(ctx, lt, d); break;
    case 'end': sceneEnd(ctx, lt, d, assets); break;
  }
  ctx.restore();

  grain(ctx, t);
  vignette(ctx, sc.id === 'montage' ? 0.35 : 0.5);
}

module.exports = { init, drawFrame, W, H, FPS, DUR, SCENES };
