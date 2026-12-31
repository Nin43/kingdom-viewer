'use strict';
/* «ХАОС» — вертикальный ролик 720×1280: двойной маятник, две траектории
   с разницей начального угла 0.001°, расхождение, лавина хаоса. */
const path = require('path');
const { GlobalFonts } = require('../tools2d/node_modules/@napi-rs/canvas');

const W = 720, H = 1280, FPS = 30, DUR = 47.0;

GlobalFonts.registerFromPath(path.resolve(__dirname, '../work/fonts/Montserrat.ttf'), 'Mont');
GlobalFonts.registerFromPath(path.resolve(__dirname, '../work/fonts/BebasNeue-Regular.ttf'), 'Bebas');

const G = 9.81;
const L1 = 1.0, L2 = 1.0, M1 = 1.0, M2 = 1.0;

function deriv(s) {
  const [t1, w1, t2, w2] = s;
  const d = t1 - t2;
  const den = 2 * M1 + M2 - M2 * Math.cos(2 * d);
  const a1 = (-G * (2 * M1 + M2) * Math.sin(t1)
    - M2 * G * Math.sin(t1 - 2 * t2)
    - 2 * Math.sin(d) * M2 * (w2 * w2 * L2 + w1 * w1 * L1 * Math.cos(d)))
    / (L1 * den);
  const a2 = (2 * Math.sin(d) * (w1 * w1 * L1 * (M1 + M2)
    + G * (M1 + M2) * Math.cos(t1)
    + w2 * w2 * L2 * M2 * Math.cos(d)))
    / (L2 * den);
  return [w1, a1, w2, a2];
}

function step(s, dt) {
  const k1 = deriv(s);
  const s2 = s.map((v, i) => v + dt / 2 * k1[i]);
  const k2 = deriv(s2);
  const s3 = s.map((v, i) => v + dt / 2 * k2[i]);
  const k3 = deriv(s3);
  const s4 = s.map((v, i) => v + dt * k3[i]);
  const k4 = deriv(s4);
  return s.map((v, i) => v + dt / 6 * (k1[i] + 2 * k2[i] + 2 * k3[i] + k4[i]));
}

const DEG = Math.PI / 180;
const ORIGIN = { x: W / 2, y: H * 0.30 };
const SCALE = 235; // пикселей на метр

function tipPos(s) {
  const x1 = Math.sin(s[0]) * L1, y1 = Math.cos(s[0]) * L1;
  const x2 = x1 + Math.sin(s[2]) * L2, y2 = y1 + Math.cos(s[2]) * L2;
  return {
    x1: ORIGIN.x + x1 * SCALE, y1: ORIGIN.y + y1 * SCALE,
    x2: ORIGIN.x + x2 * SCALE, y2: ORIGIN.y + y2 * SCALE,
  };
}

/* --- состояние --- */
const N_EXTRA = 34;
const pends = [];
for (let i = 0; i < 2 + N_EXTRA; i++) {
  const jitter = i < 2 ? 0 : (i - 1.5) * 0.9 * DEG;
  pends.push({
    s: [89.5 * DEG + (i === 1 ? 0.001 * DEG : 0) + jitter, 0, 91.0 * DEG + jitter * 0.6, 0],
    trail: [],
    hue: i === 0 ? 330 : i === 1 ? 190 : (200 + (i * 47) % 160),
    sat: i < 2 ? 100 : 85,
    light: i < 2 ? 62 : 58,
  });
}

/* --- тексты --- */
const CAPS = [
  [0.8, 5.2, ['разница на старте:', '0.001°']],
  [5.6, 10.4, ['будут ли они', 'двигаться одинаково?']],
  [10.8, 15.6, ['первые секунды —', 'почти одно и то же']],
  [16.0, 20.6, ['потом — расхождение']],
  [21.0, 27.0, ['и вот уже хаос']],
  [27.4, 33.4, ['предсказать невозможно', 'даже на месяц вперёд']],
  [33.8, 39.4, ['так же непредсказуема', 'и жизнь']],
  [39.8, 46.4, ['ХАОС', '0.001° РЕШАЕТ ВСЁ']],
];

const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const easeOut = t => 1 - Math.pow(1 - t, 3);

function drawFrame(ctx, t, state) {
  // физика: 10 подшагов на кадр
  if (state.lastT === undefined) state.lastT = 0;
  while (state.lastT + 1 / FPS <= t + 1e-9) {
    for (const p of pends) {
      for (let k = 0; k < 10; k++) p.s = step(p.s, 1 / (FPS * 10));
      const tp = tipPos(p.s);
      p.trail.push(tp.x2, tp.y2);
      const maxLen = state.maxTrail * 2;
      if (p.trail.length > maxLen) p.trail.splice(0, p.trail.length - maxLen);
    }
    state.lastT += 1 / FPS;
  }

  // фон
  ctx.fillStyle = '#050408';
  ctx.fillRect(0, 0, W, H);
  const g = ctx.createRadialGradient(W / 2, H * 0.33, 40, W / 2, H * 0.33, H * 0.75);
  g.addColorStop(0, 'rgba(40,30,70,0.55)');
  g.addColorStop(1, 'rgba(3,3,8,0)');
  ctx.fillStyle = g;
  ctx.fillRect(0, 0, W, H);

  // сколько маятников видно
  const showAll = t > 20.5 ? clamp((t - 20.5) / 3.5) : 0;
  const visible = 2 + Math.round(N_EXTRA * showAll);
  const fadeEnd = t > 33.5 ? clamp((t - 33.5) / 2.5) : 0;

  ctx.lineCap = 'round';
  for (let i = visible - 1; i >= 0; i--) {
    const p = pends[i];
    const isLead = i < 2;
    let alpha = isLead ? 1 : 0.52 * showAll;
    if (!isLead) alpha *= (1 - fadeEnd);
    if (alpha <= 0.01) continue;
    const hue = p.hue, sat = p.sat, light = p.light;
    const trailN = p.trail.length / 2;
    const maxN = isLead ? (t < 12 ? 90 : 420) : 200;
    const start = Math.max(0, trailN - maxN);
    // след
    for (let k = start + 1; k < trailN; k++) {
      const a = (k - start) / (trailN - start);
      ctx.strokeStyle = `hsla(${hue},${sat}%,${Math.min(78, light + 12)}%,${alpha * (0.25 + 0.75 * a * a)})`;
      ctx.lineWidth = isLead ? 2.6 : 1.25;
      ctx.beginPath();
      ctx.moveTo(p.trail[(k - 1) * 2], p.trail[(k - 1) * 2 + 1]);
      ctx.lineTo(p.trail[k * 2], p.trail[k * 2 + 1]);
      ctx.stroke();
    }
    if (isLead) {
      const tp = tipPos(p.s);
      ctx.strokeStyle = `hsla(${hue},${sat}%,${light}%,${alpha * 0.85})`;
      ctx.lineWidth = 2.4;
      ctx.beginPath();
      ctx.moveTo(ORIGIN.x, ORIGIN.y); ctx.lineTo(tp.x1, tp.y1);
      ctx.lineTo(tp.x2, tp.y2);
      ctx.stroke();
      ctx.shadowColor = `hsla(${hue},${sat}%,${light}%,0.9)`;
      ctx.shadowBlur = 18;
      ctx.fillStyle = `hsla(${hue},${sat}%,${Math.min(92, light + 28)}%,${alpha})`;
      for (const [x, y] of [[ORIGIN.x, ORIGIN.y], [tp.x1, tp.y1], [tp.x2, tp.y2]]) {
        ctx.beginPath(); ctx.arc(x, y, 4.2, 0, Math.PI * 2); ctx.fill();
      }
      ctx.shadowBlur = 0;
    }
  }

  // живой счётчик расхождения
  const d1 = pends[0].s, d2 = pends[1].s;
  let diff = Math.abs(d1[0] - d2[0]) + Math.abs(d1[2] - d2[2]);
  diff = (diff * 180) / Math.PI;
  ctx.font = '500 22px Mont';
  ctx.fillStyle = 'rgba(255,255,255,0.42)';
  ctx.textAlign = 'left';
  ctx.fillText('расхождение', 42, H - 108);
  ctx.font = '600 30px Mont';
  ctx.fillStyle = 'rgba(255,255,255,0.82)';
  ctx.fillText(diff < 10 ? diff.toFixed(3) + '°' : diff.toFixed(1) + '°', 42, H - 70);

  // шапка
  ctx.font = '600 17px Mont';
  ctx.fillStyle = 'rgba(255,255,255,0.28)';
  ctx.textAlign = 'left';
  ctx.fillText('ДВОЙНОЙ МАЯТНИК · ЛАБОРАТОРИЯ', 42, 64);
  ctx.textAlign = 'right';
  ctx.fillText('0.001°', W - 42, 64);

  // подписи
  ctx.textAlign = 'center';
  for (const [t0, t1, lines] of CAPS) {
    if (t < t0 || t > t1) continue;
    const a = easeOut(clamp((t - t0) / 0.45)) * (1 - clamp((t - (t1 - 0.4)) / 0.4));
    const isTitle = lines[0] === 'ХАОС';
    let y = H * 0.845;
    if (isTitle) {
      ctx.save();
      ctx.shadowColor = 'rgba(0,0,0,.8)'; ctx.shadowBlur = 26;
      ctx.font = '700 104px Bebas';
      ctx.fillStyle = `rgba(255,255,255,${a})`;
      ctx.fillText(lines[0], W / 2, H * 0.80);
      ctx.font = '500 21px Mont';
      ctx.fillStyle = `rgba(255,180,80,${a})`;
      ctx.fillText(lines[1], W / 2, H * 0.80 + 44);
      ctx.restore();
      continue;
    }
    lines.forEach((ln, i) => {
      ctx.font = i === 0 ? '500 27px Mont' : '600 34px Mont';
      ctx.fillStyle = `rgba(255,255,255,${a * (i === 0 ? 0.72 : 0.92)})`;
      ctx.fillText(ln, W / 2, y + i * 46);
    });
    // тонкая линия под подписью
    ctx.strokeStyle = `rgba(255,255,255,${a * 0.18})`;
    ctx.lineWidth = 1;
    ctx.beginPath();
    ctx.moveTo(W / 2 - 90, y + lines.length * 46 - 18);
    ctx.lineTo(W / 2 + 90, y + lines.length * 46 - 18);
    ctx.stroke();
  }

  // зерно
  if (state.grainPat) {
    ctx.save();
    ctx.globalAlpha = 0.045;
    ctx.globalCompositeOperation = 'overlay';
    ctx.translate(-(t * 40) % 256, -(t * 70) % 256);
    ctx.fillStyle = state.grainPat;
    ctx.fillRect(0, -256, W + 512, H + 512);
    ctx.restore();
  }

  // виньетка
  const vg = ctx.createRadialGradient(W / 2, H * 0.45, H * 0.25, W / 2, H * 0.55, H * 0.9);
  vg.addColorStop(0, 'rgba(0,0,0,0)');
  vg.addColorStop(1, 'rgba(0,0,0,0.62)');
  ctx.fillStyle = vg;
  ctx.fillRect(0, 0, W, H);

  if (t < 0.6) { ctx.fillStyle = `rgba(0,0,0,${1 - t / 0.6})`; ctx.fillRect(0, 0, W, H); }
  if (t > DUR - 0.8) { ctx.fillStyle = `rgba(0,0,0,${(t - (DUR - 0.8)) / 0.8})`; ctx.fillRect(0, 0, W, H); }
}

function initState(loadImage) {
  const state = { lastT: 0, maxTrail: 420 };
  return state;
}

module.exports = { drawFrame, initState, W, H, FPS, DUR };
