// skia_mannequin.js — Skia-движок 2D-персонажей (@napi-rs/canvas).
// Настоящее сглаживание, радиальные градиенты, мягкие тени, свечение.
// Использование: node skia_mannequin.js demo out.png
const { createCanvas, GlobalFonts, Path2D } = require('../tools2d/node_modules/@napi-rs/canvas');
const fs = require('fs');
const path = require('path');

const FONTS = path.join(__dirname, '..', 'work', 'fonts');
try { GlobalFonts.registerFromPath(path.join(FONTS, 'RubikBold.ttf'), 'RubikBold'); } catch (e) {}

const COL = {
  ink: '#12141c',
  suitHi: '#f4f4f8', suitLo: '#a8aab6',
  greyHi: '#8e919c', greyLo: '#3e404a',
  maskHi: '#ffcd5a', maskMid: '#f5a623', maskLo: '#aa6410',
  red: '#d7282d', blue: '#286eeb',
};

function lerp(a, b, t) { return a + (b - a) * t; }

// ---------- фигура ----------
// opts: {x, y, h, hero, child, phase(0..1 цикл походки), t, pose, face, glow, shadow}
function drawMannequin(ctx, o) {
  const h = o.h, x = o.x, y = o.y;
  const hero = !!(o.hero || o.child);
  const face = o.face === -1 ? -1 : 1;
  const pose = o.pose || 'stand';
  const t = o.t || 0;
  const phase = o.phase || 0;
  const bob = Math.sin(t * 2.2 + phase * 6.28) * h * 0.008;
  const suitHi = hero ? COL.suitHi : COL.greyHi;
  const suitLo = hero ? COL.suitLo : COL.greyLo;

  // тень на полу
  if (o.shadow !== false) {
    ctx.save();
    ctx.fillStyle = 'rgba(10,12,20,0.45)';
    ctx.filter = 'blur(6px)';
    ctx.beginPath();
    ctx.ellipse(x, y + h * 0.02, h * 0.22, h * 0.045, 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.restore();
  }

  let hipY = y - h * 0.42 + bob;
  let shY = y - h * 0.78 + bob;
  const hr = h * 0.16;
  let legs = [], arms = [];
  const sw = Math.sin(phase * 2 * Math.PI);

  if (pose === 'sit') {
    hipY = y - h * 0.30; shY = y - h * 0.66;
    legs = [
      [x, hipY, x + face * h * 0.22, hipY + h * 0.02],
      [x + face * h * 0.22, hipY + h * 0.02, x + face * h * 0.24, y],
      [x, hipY + h * 0.03, x + face * h * 0.18, hipY + h * 0.06],
      [x + face * h * 0.18, hipY + h * 0.06, x + face * h * 0.20, y],
    ];
  } else if (pose === 'walk') {
    legs = [
      [x - h * 0.05, hipY, x - h * 0.05 + sw * h * 0.16 * face, y - Math.abs(sw) * h * 0.03],
      [x + h * 0.05, hipY, x + h * 0.05 - sw * h * 0.16 * face, y - Math.abs(-sw) * h * 0.03],
    ];
  } else {
    legs = [[x - h * 0.06, hipY, x - h * 0.07, y], [x + h * 0.06, hipY, x + h * 0.07, y]];
  }

  const asw = pose === 'walk' ? sw : Math.sin(t * 2.2 + phase * 3) * 0.15;
  if (pose === 'type') {
    const ty = shY + h * 0.16;
    const t1 = Math.sin(t * 11 + phase * 9) * h * 0.012;
    const t2 = Math.sin(t * 13 + phase * 5 + 1) * h * 0.012;
    arms = [
      [x - face * h * 0.04, shY + h * 0.02, x + face * h * 0.16, ty + t1],
      [x + face * h * 0.02, shY + h * 0.03, x + face * h * 0.20, ty + t2],
    ];
  } else if (pose === 'hold') {
    arms = [
      [x - face * h * 0.05, shY + h * 0.02, x + face * h * 0.13, shY + h * 0.13],
      [x + face * h * 0.04, shY + h * 0.03, x + face * h * 0.16, shY + h * 0.12],
    ];
  } else if (pose === 'reach') {
    arms = [
      [x - face * h * 0.05, shY + h * 0.02, x + face * h * 0.14, shY + h * 0.20],
      [x + face * h * 0.04, shY + h * 0.03, x + face * h * 0.20, shY - h * 0.06],
    ];
  } else if (pose === 'lift') {
    arms = [
      [x - face * h * 0.04, shY + h * 0.02, x - face * h * 0.10, shY - h * 0.16],
      [x + face * h * 0.04, shY + h * 0.03, x + face * h * 0.10, shY - h * 0.17],
    ];
  } else if (pose === 'sit') {
    arms = [
      [x - face * h * 0.03, shY + h * 0.02, x + face * h * 0.16, shY + h * 0.14],
      [x + face * h * 0.04, shY + h * 0.03, x + face * h * 0.20, shY + h * 0.13],
    ];
  } else {
    arms = [
      [x - h * 0.05, shY + h * 0.02, x - h * 0.15 + asw * h * 0.07 * face, shY + h * 0.30],
      [x + h * 0.05, shY + h * 0.03, x + h * 0.13 - asw * h * 0.07 * face, shY + h * 0.30],
    ];
  }

  const capsule = (x0, y0, x1, y1, w) => {
    const g = ctx.createLinearGradient(x0 - w * 0.5, y0 - w * 0.5, x0 + w * 0.5, y0 + w * 0.5);
    g.addColorStop(0, suitHi); g.addColorStop(1, suitLo);
    ctx.strokeStyle = g;
    ctx.lineWidth = w;
    ctx.lineCap = 'round';
    ctx.beginPath(); ctx.moveTo(x0, y0); ctx.lineTo(x1, y1); ctx.stroke();
    ctx.strokeStyle = COL.ink;
    ctx.lineWidth = Math.max(1.5, w * 0.07);
    ctx.beginPath(); ctx.moveTo(x0, y0); ctx.lineTo(x1, y1); ctx.stroke();
  };

  // ноги
  for (const [a, b, c, d2] of legs) capsule(a, b, c, d2, h * 0.075);
  // торс
  if (pose === 'sit') capsule(x, hipY, x - face * h * 0.02, shY, h * 0.14);
  else capsule(x, hipY, x, shY, h * 0.15);
  // руки
  arms.forEach(([a, b, c, d2], i) => {
    capsule(a, b, c, d2, h * 0.062);
    if (hero && i === 0) {
      const mx = lerp(a, c, 0.45), my = lerp(b, d2, 0.45);
      ctx.save();
      ctx.fillStyle = COL.blue;
      ctx.strokeStyle = COL.ink; ctx.lineWidth = Math.max(1, h * 0.008);
      ctx.beginPath(); ctx.ellipse(mx, my, h * 0.042, h * 0.033, Math.atan2(d2 - b, c - a), 0, Math.PI * 2);
      ctx.fill(); ctx.stroke();
      ctx.restore();
    }
    // кисть
    ctx.fillStyle = suitHi;
    ctx.strokeStyle = COL.ink; ctx.lineWidth = Math.max(1, h * 0.006);
    ctx.beginPath(); ctx.arc(c, d2, h * 0.037, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
  });

  // голова-маска
  const hy = shY - hr * 1.25 + bob;
  const hx = x;
  if (o.glow > 0) {
    ctx.save();
    const gg = ctx.createRadialGradient(hx, hy, hr * 0.4, hx, hy, hr * (2.2 + o.glow));
    gg.addColorStop(0, `rgba(255,190,80,${0.35 * Math.min(1, o.glow)})`);
    gg.addColorStop(1, 'rgba(255,190,80,0)');
    ctx.fillStyle = gg;
    ctx.beginPath(); ctx.arc(hx, hy, hr * (2.2 + o.glow), 0, Math.PI * 2); ctx.fill();
    ctx.restore();
  }
  drawMask(ctx, hx, hy, hr, hero, face);
}

function drawMask(ctx, cx, cy, r, hero, face = 1) {
  const g = ctx.createRadialGradient(cx - r * 0.35, cy - r * 0.4, r * 0.15, cx, cy, r * 1.15);
  if (hero) { g.addColorStop(0, COL.maskHi); g.addColorStop(0.55, COL.maskMid); g.addColorStop(1, COL.maskLo); }
  else { g.addColorStop(0, COL.greyHi); g.addColorStop(0.55, '#63666f'); g.addColorStop(1, COL.greyLo); }
  ctx.fillStyle = g;
  ctx.beginPath(); ctx.arc(cx, cy, r, 0, Math.PI * 2); ctx.fill();
  ctx.strokeStyle = COL.ink; ctx.lineWidth = Math.max(2, r * 0.08);
  ctx.stroke();
  // блик
  ctx.save();
  ctx.globalAlpha = 0.5;
  const hl = ctx.createRadialGradient(cx - r * 0.4, cy - r * 0.45, 1, cx - r * 0.4, cy - r * 0.45, r * 0.5);
  hl.addColorStop(0, 'rgba(255,255,255,0.85)'); hl.addColorStop(1, 'rgba(255,255,255,0)');
  ctx.fillStyle = hl;
  ctx.beginPath(); ctx.arc(cx - r * 0.4, cy - r * 0.45, r * 0.5, 0, Math.PI * 2); ctx.fill();
  ctx.restore();

  ctx.strokeStyle = COL.ink;
  ctx.lineCap = 'round';
  if (hero) {
    ctx.lineWidth = Math.max(2, r * 0.13);
    const ex = r * 0.34, ey = cy - r * 0.16;
    ctx.beginPath(); ctx.arc(cx - ex, ey, r * 0.20, Math.PI * 1.15, Math.PI * 1.85); ctx.stroke();
    ctx.beginPath(); ctx.arc(cx + ex, ey, r * 0.20, Math.PI * 1.15, Math.PI * 1.85); ctx.stroke();
    ctx.lineWidth = Math.max(2, r * 0.14);
    ctx.beginPath(); ctx.arc(cx, cy + r * 0.06, r * 0.5, Math.PI * 0.12, Math.PI * 0.88); ctx.stroke();
  } else {
    ctx.fillStyle = COL.ink;
    const ex = r * 0.32, ey = cy - r * 0.10;
    ctx.beginPath(); ctx.ellipse(cx - ex, ey, r * 0.12, r * 0.15, 0, 0, Math.PI * 2); ctx.fill();
    ctx.beginPath(); ctx.ellipse(cx + ex, ey, r * 0.12, r * 0.15, 0, 0, Math.PI * 2); ctx.fill();
    ctx.lineWidth = Math.max(2, r * 0.10);
    ctx.beginPath(); ctx.moveTo(cx - r * 0.42, cy + r * 0.42); ctx.lineTo(cx + r * 0.42, cy + r * 0.42); ctx.stroke();
  }
  // красный ремешок
  const by = cy + r * 0.36;
  ctx.strokeStyle = COL.red;
  ctx.lineWidth = Math.max(2, r * 0.11);
  ctx.beginPath(); ctx.arc(cx, by - r * 0.12, r * 0.95, Math.PI * 0.08, Math.PI * 0.92); ctx.stroke();
  const bx = cx + r * 0.88 * face;
  const bs = r * 0.18;
  ctx.fillStyle = COL.red;
  ctx.strokeStyle = COL.ink; ctx.lineWidth = Math.max(1, r * 0.05);
  ctx.beginPath(); ctx.roundRect(bx - bs, by - bs * 0.8, bs * 2, bs * 1.6, bs * 0.4); ctx.fill(); ctx.stroke();
}

// красная лазерная линия с мягким свечением
function redLine(ctx, y, t, w, amp = 1) {
  ctx.save();
  ctx.strokeStyle = `rgba(255,60,60,${0.20 * amp})`;
  ctx.lineWidth = 26;
  ctx.filter = 'blur(6px)';
  ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(w, y); ctx.stroke();
  ctx.filter = 'none';
  ctx.strokeStyle = `rgba(255,90,80,${0.9 * amp})`;
  ctx.lineWidth = 5;
  ctx.shadowColor = 'rgba(255,60,60,0.9)';
  ctx.shadowBlur = 18;
  ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(w, y); ctx.stroke();
  ctx.restore();
}

// тёмный виньетированный фон-градиент (когда нет картинки)
function nightBG(ctx, w, h, t) {
  const g = ctx.createLinearGradient(0, 0, 0, h);
  g.addColorStop(0, '#0a0e18'); g.addColorStop(0.6, '#101724'); g.addColorStop(1, '#0a0d14');
  ctx.fillStyle = g;
  ctx.fillRect(0, 0, w, h);
}

// демо-кадр: офис, герой и толпа (проверка качества)
function demo(out) {
  const W = 1080, H = 1920;
  const canvas = createCanvas(W, H);
  const ctx = canvas.getContext('2d');
  nightBG(ctx, W, H, 0);
  redLine(ctx, 1560, 0, W);
  redLine(ctx, 1180, 0, W, 0.6);
  for (let i = 0; i < 4; i++) {
    drawMannequin(ctx, { x: 150 + i * 260, y: 1420, h: 360, hero: false, pose: 'sit', t: 1.3 + i, phase: i * 0.13, face: i < 2 ? 1 : -1 });
  }
  drawMannequin(ctx, { x: 420, y: 1560, h: 560, hero: true, pose: 'stand', t: 0.7, face: 1, glow: 0.5 });
  drawMannequin(ctx, { x: 760, y: 1520, h: 480, hero: false, pose: 'walk', t: 2.1, phase: 0.3, face: -1 });
  drawMannequin(ctx, { x: 300, y: 1750, h: 260, hero: false, child: true, pose: 'reach', t: 1.1, face: 1, glow: 0.4 });
  fs.writeFileSync(out, canvas.toBuffer('image/png'));
  console.log('demo ->', out);
}

module.exports = { drawMannequin, drawMask, redLine, nightBG, COL };
if (require.main === module) demo(process.argv[2] || '/tmp/skia_demo.png');
