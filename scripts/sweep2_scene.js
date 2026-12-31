'use strict';
/* Референс №4 (A), версия 2 — «деление шаров».
   Сюжет оригинала (покадровый разбор, 26.42 с):
   0-5 с  — в круге один шар, жёлтая пружина-сжиматель дышит (то сжимается в малое кольцо,
            то растягивается вдоль стенки), счётчик «1»;
   5-22 с — пружина сжимает шары, те сплющиваются в «восьмёрку» и делятся надвое,
            счёт растёт по экспоненте 2 → 5 → 10 → 27 → 75 → 440 → 871 → 1 495 → 1 999;
   22 с   — «1 999» оранжевым;
   23.6 с — переполнение «2 000», шары вылетают из круга;
   25 с   — сброс обратно на «1», круг пустой.
   720×1280, 30 fps. */
const path = require('path');
const { GlobalFonts } = require('../tools2d/node_modules/@napi-rs/canvas');

const W = 720, H = 1280, FPS = 30, DUR = 26.4;
GlobalFonts.registerFromPath(path.resolve(__dirname, '../work/fonts/Montserrat.ttf'), 'Mont');
GlobalFonts.registerFromPath(path.resolve(__dirname, '../work/fonts/BebasNeue-Regular.ttf'), 'Bebas');

const CX = W / 2, CY = 640;
const R = 288;                 // радиус белого кольца-контейнера
const MAXN = 1999;
const T_START = 5.2;           // с этого момента начинается деление
const T_FULL = 22.0;           // к этому моменту 1 999
const T_OVER = 23.6;           // «2 000» — выброс
const T_RESET = 25.1;          // снова одна шара

const HUES = [286, 190, 322, 40, 210, 168, 300, 24, 258, 200];
let state = null;

function countAt(t) {
  if (t < T_START) return 1;
  if (t < T_FULL) {
    const p = (t - T_START) / (T_FULL - T_START);
    return Math.max(1, Math.min(MAXN, Math.round(Math.exp(Math.log(MAXN) * p))));
  }
  if (t < T_OVER) return MAXN;
  if (t >= T_RESET) return 1;
  return MAXN + 1;
}

function coilRadius(t) {
  // дыхание пружины: 2.55 с цикл, от малого кольца к дуге у стенки
  const ph = (t / 2.55) * Math.PI * 2;
  const s = 0.5 - 0.5 * Math.cos(ph);
  return 78 + (R - 62 - 78) * Math.pow(s, 0.75);
}

function ballRadius(n) {
  // суммарная площадь шаров занимает ~72 % площади круга
  const area = 0.72 * Math.PI * R * R;
  return Math.min(30, Math.max(4.2, Math.sqrt(area / (Math.PI * Math.max(1, n)))));
}

function initState() {
  state = {
    lastT: 0,
    balls: [{
      x: CX + 26, y: CY - 18, vx: 0, vy: 0, r: 26,
      hue: HUES[0], squash: 0, div: 0, seed: Math.random() * 100,
    }],
    nextHue: 1,
    popped: [],
    overflow: false,
  };
  return state;
}

function split(st) {
  if (!st.balls.length) {
    st.balls.push({ x: CX, y: CY, vx: 0, vy: 0, r: 12, hue: HUES[0], squash: 0, div: 0, seed: Math.random() * 100 });
    return;
  }
  // делим самый крупный шар
  let bi = 0;
  for (let i = 1; i < st.balls.length; i++) if (st.balls[i].r > st.balls[bi].r) bi = i;
  const a = st.balls[bi];
  const ang = Math.random() * Math.PI * 2;
  const nr = a.r / Math.SQRT2;
  const off = nr * 0.55;
  a.r = nr; a.div = 0.42; a.squash = 1;
  const b = {
    x: a.x + Math.cos(ang) * off, y: a.y + Math.sin(ang) * off,
    vx: Math.cos(ang) * 26, vy: Math.sin(ang) * 26,
    r: nr,
    hue: Math.random() < 0.76 ? a.hue : HUES[Math.floor(Math.random() * HUES.length)] + (Math.random() - 0.5) * 8,
    squash: 1, div: 0.42, seed: Math.random() * 100,
  };
  st.balls.push(b);
}

function step(st, t, dt) {
  // сколько шаров должно быть
  const target = countAt(t);
  st.overflow = t >= T_OVER && t < T_RESET;
  if (t >= T_RESET && st.balls.length > 1 && !st.resetDone) {
    st.balls = [{ x: CX + 20, y: CY - 10, vx: 0, vy: 0, r: 26, hue: HUES[0], squash: 0, div: 0, seed: Math.random() * 100 }];
    st.popped = [];
    st.resetDone = true;
  }

  if (st.overflow) {
    // шары вылетают наружу
    for (const p of st.balls) {
      const dx = p.x - CX, dy = p.y - CY, d = Math.hypot(dx, dy) || 1;
      p.vx += (dx / d) * 1500 * dt + (Math.random() - 0.5) * 300 * dt;
      p.vy += (dy / d) * 1500 * dt + (Math.random() - 0.5) * 300 * dt;
      p.x += p.vx * dt; p.y += p.vy * dt;
      p.r *= 0.997;
    }
    st.balls = st.balls.filter((p) => Math.hypot(p.x - CX, p.y - CY) < 760);
    return;
  }

  const wanted = Math.min(MAXN, Math.max(1, target));
  let guard = 0;
  if (t < T_OVER) {
    while (st.balls.length < wanted && guard++ < 240) split(st);
  }

  const base = ballRadius(st.balls.length);
  const rs = coilRadius(t);
  const band = 15;        // полутолщина пружины

  // пружина: расталкивает шары в обе стороны от своего кольца
  // чем больше шаров, тем слабее — иначе в центре остаётся пустая дырка
  const coilPow = Math.max(0, Math.min(1.15, 1.22 - st.balls.length / 520));
  if (t > 1.2) {
    for (const p of st.balls) {
      const dx = p.x - CX, dy = p.y - CY;
      const d = Math.hypot(dx, dy) || 0.001;
      const gap = d - rs;
      const lim = band + p.r * 0.42;
      if (Math.abs(gap) < lim) {
        const ux = dx / d, uy = dy / d;
        const push = (lim - Math.abs(gap)) * (gap >= 0 ? 1 : -1) * coilPow;
        p.x += ux * push;
        p.y += uy * push;
        p.squash = Math.max(p.squash, 0.65);
        // «сжатие»: пружина подталкивает шары в сторону центра при сжатии
        p.vx += ux * push * 1.2; p.vy += uy * push * 1.2;
      }
    }
  }

  // свободное движение
  const G = 150;   // слабое «притяжение к центру» — иначе в середине остаётся дырка
  for (const p of st.balls) {
    p.r += (base - p.r) * 0.12;
    const ddx = CX - p.x, ddy = CY - p.y;
    const dd = Math.hypot(ddx, ddy) || 1;
    p.vx += (ddx / dd) * G * dt;
    p.vy += (ddy / dd) * G * dt;
    p.div = Math.max(0, p.div - dt);
    p.squash *= 0.90;
    p.x += p.vx * dt; p.y += p.vy * dt;
    p.vx *= 0.90; p.vy *= 0.90;
    // лёгкое «дыхание» позиции
    p.x += Math.sin(t * 1.7 + p.seed) * 0.35;
    p.y += Math.cos(t * 1.3 + p.seed * 1.7) * 0.35;
    // стенка
    const dx = p.x - CX, dy = p.y - CY;
    const d = Math.hypot(dx, dy);
    const lim = R - p.r - 3;
    if (d > lim) {
      const ux = dx / (d || 1), uy = dy / (d || 1);
      p.x = CX + ux * lim; p.y = CY + uy * lim;
      p.vx *= -0.25; p.vy *= -0.25;
      p.squash = Math.max(p.squash, 0.5);
    }
  }

  // расталкивание (пространственная сетка)
  const arr = st.balls;
  const CELL = 26;
  const grid = new Map();
  for (let i = 0; i < arr.length; i++) {
    const a = arr[i];
    const k = Math.floor(a.x / CELL) * 100003 + Math.floor(a.y / CELL);
    let c = grid.get(k);
    if (!c) { c = []; grid.set(k, c); }
    c.push(i);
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
          const rr = (a.r + b.r) * 0.96;
          const d2 = dx * dx + dy * dy;
          if (d2 > 1e-6 && d2 < rr * rr) {
            const d = Math.sqrt(d2);
            const ux = dx / d, uy = dy / d;
            const push = (rr - d) * 0.5;
            a.x -= ux * push; a.y -= uy * push;
            b.x += ux * push; b.y += uy * push;
            a.squash = Math.max(a.squash, 0.5);
            b.squash = Math.max(b.squash, 0.5);
          }
        }
      }
    }
  }
  clampInside(st);
}

function clampInside(st) {
  for (const p of st.balls) {
    const dx = p.x - CX, dy = p.y - CY;
    const d = Math.hypot(dx, dy);
    const lim = R - p.r - 2.5;
    if (d > lim) {
      const ux = dx / (d || 1), uy = dy / (d || 1);
      p.x = CX + ux * lim;
      p.y = CY + uy * lim;
    }
  }
}

function drawBall(ctx, p, simple) {
  const squish = Math.min(0.55, p.squash * 0.5 + p.div * 0.8);
  const lobes = squish > 0.08;
  const rr = p.r * (1 - squish * 0.32);
  const sep = p.r * squish * 0.95;
  const ang = (p.seed || 0) * 1.7;
  if (simple) {
    ctx.fillStyle = `hsl(${p.hue},85%,60%)`;
    if (lobes) {
      ctx.beginPath();
      ctx.arc(p.x - Math.cos(ang) * sep, p.y - Math.sin(ang) * sep, rr, 0, Math.PI * 2);
      ctx.fill();
      ctx.beginPath();
      ctx.arc(p.x + Math.cos(ang) * sep, p.y + Math.sin(ang) * sep, rr, 0, Math.PI * 2);
      ctx.fill();
    } else {
      ctx.beginPath(); ctx.arc(p.x, p.y, p.r, 0, Math.PI * 2); ctx.fill();
    }
    return;
  }
  ctx.save();
  ctx.shadowColor = `hsla(${p.hue},95%,65%,0.9)`;
  ctx.shadowBlur = 16;
  ctx.fillStyle = `hsl(${p.hue},88%,62%)`;
  ctx.beginPath();
  ctx.arc(p.x - Math.cos(ang) * sep, p.y - Math.sin(ang) * sep, rr, 0, Math.PI * 2);
  ctx.fill();
  ctx.beginPath();
  ctx.arc(p.x + Math.cos(ang) * sep, p.y + Math.sin(ang) * sep, rr, 0, Math.PI * 2);
  ctx.fill();
  ctx.restore();
  // блик
  ctx.fillStyle = `hsla(${p.hue},100%,90%,0.75)`;
  ctx.beginPath();
  ctx.arc(p.x - Math.cos(ang) * sep - rr * 0.25, p.y - Math.sin(ang) * sep - rr * 0.3, rr * 0.34, 0, Math.PI * 2);
  ctx.fill();
}

function drawCoil(ctx, t, rs, alpha) {
  const gapHalf = 0.16;
  const start = -Math.PI / 2 + gapHalf + 0.4 * Math.sin(t * 0.9);
  const end = start + Math.PI * 2 - gapHalf * 2;
  ctx.save();
  ctx.globalAlpha = alpha;
  ctx.shadowColor = 'rgba(255,190,40,0.85)';
  ctx.shadowBlur = 14;
  // тело пружины
  ctx.strokeStyle = 'rgba(255,198,44,0.95)';
  ctx.lineWidth = 17;
  ctx.beginPath();
  ctx.arc(CX, CY, rs, start, end);
  ctx.stroke();
  // витки пружины — поперечные насечки
  ctx.shadowBlur = 0;
  const ticks = Math.max(26, Math.round((rs * 4.6) / 6));
  ctx.strokeStyle = 'rgba(120,72,0,0.75)';
  ctx.lineWidth = 2.2;
  ctx.beginPath();
  for (let i = 0; i <= ticks; i++) {
    const a = start + ((end - start) * i) / ticks;
    const c = Math.cos(a), s = Math.sin(a);
    ctx.moveTo(CX + c * (rs - 8), CY + s * (rs - 8));
    ctx.lineTo(CX + c * (rs + 8), CY + s * (rs + 8));
  }
  ctx.stroke();
  // внутренняя светлая обводка
  ctx.strokeStyle = 'rgba(255,238,180,0.55)';
  ctx.lineWidth = 2;
  ctx.beginPath();
  ctx.arc(CX, CY, rs - 8, start, end);
  ctx.stroke();
  ctx.beginPath();
  ctx.arc(CX, CY, rs + 8, start, end);
  ctx.stroke();
  ctx.restore();
}

function drawFrame(ctx, t, st) {
  const S = st || state;
  if (t > S.lastT + 1e-9) {
    const steps = Math.min(6, Math.max(1, Math.round((t - S.lastT) * FPS)));
    const dt = (t - S.lastT) / steps;
    for (let i = 0; i < steps; i++) step(S, S.lastT + dt * (i + 1), dt);
    S.lastT = t;
  }

  ctx.fillStyle = '#050506';
  ctx.fillRect(0, 0, W, H);
  const bg = ctx.createRadialGradient(CX, CY, 60, CX, CY, H * 0.72);
  bg.addColorStop(0, 'rgba(26,26,36,0.95)');
  bg.addColorStop(1, 'rgba(3,3,5,0)');
  ctx.fillStyle = bg;
  ctx.fillRect(0, 0, W, H);

  // контейнер
  ctx.save();
  ctx.shadowColor = 'rgba(200,218,255,0.5)';
  ctx.shadowBlur = 16;
  ctx.strokeStyle = 'rgba(240,246,255,0.92)';
  ctx.lineWidth = 2.2;
  ctx.beginPath(); ctx.arc(CX, CY, R, 0, Math.PI * 2); ctx.stroke();
  ctx.restore();

  // шары
  const n = S.balls.length;
  const simple = n > 420;
  for (const p of S.balls) drawBall(ctx, p, simple);

  // пружина поверх шаров
  const rs = coilRadius(t);
  const coilA = t < 1.2 ? 0 : (t > T_RESET ? Math.min(1, (t - T_RESET) / 0.6) : 1);
  if (coilA > 0) drawCoil(ctx, t, rs, coilA);

  // стержень и ползунок слева
  const rodY = CY;
  ctx.save();
  ctx.globalAlpha = coilA;
  ctx.strokeStyle = 'rgba(255,198,44,0.95)';
  ctx.lineWidth = 12;
  ctx.beginPath();
  ctx.moveTo(2, rodY);
  ctx.lineTo(CX - rs, rodY);
  ctx.stroke();
  // насечки на стержне
  ctx.strokeStyle = 'rgba(120,72,0,0.7)';
  ctx.lineWidth = 2;
  ctx.beginPath();
  for (let x = 10; x < CX - rs; x += 11) {
    ctx.moveTo(x, rodY - 6); ctx.lineTo(x, rodY + 6);
  }
  ctx.stroke();
  // ползунок
  ctx.fillStyle = 'rgba(255,205,55,0.98)';
  ctx.beginPath();
  ctx.roundRect(CX - rs - 34, rodY - 15, 34, 30, 6);
  ctx.fill();
  ctx.strokeStyle = 'rgba(60,40,0,0.8)';
  ctx.lineWidth = 3;
  ctx.beginPath();
  ctx.moveTo(CX - rs - 26, rodY + 9); ctx.lineTo(CX - rs - 8, rodY - 9);
  ctx.stroke();
  ctx.restore();

  // счётчик
  const c = countAt(t);
  const over = c > MAXN;
  const txt = over ? '2,000' : c.toLocaleString('en-US');
  ctx.textAlign = 'center';
  ctx.font = '700 66px Bebas';
  ctx.fillStyle = over ? 'rgba(198,52,52,0.95)'
    : (c >= MAXN ? 'rgba(255,146,44,1)' : 'rgba(246,249,255,0.97)');
  ctx.fillText(txt, CX, 150);
  ctx.font = '600 16px Mont';
  ctx.fillStyle = over ? 'rgba(170,80,80,0.7)' : 'rgba(176,188,210,0.7)';
  ctx.fillText('MAX 1,999', CX, 178);

  // виньетка
  const vg = ctx.createRadialGradient(CX, CY, 250, CX, CY, H * 0.8);
  vg.addColorStop(0, 'rgba(0,0,0,0)');
  vg.addColorStop(1, 'rgba(0,0,0,0.62)');
  ctx.fillStyle = vg;
  ctx.fillRect(0, 0, W, H);

  if (t < 0.5) { ctx.fillStyle = `rgba(0,0,0,${1 - t / 0.5})`; ctx.fillRect(0, 0, W, H); }
  if (t > DUR - 0.9) { ctx.fillStyle = `rgba(0,0,0,${(t - (DUR - 0.9)) / 0.9})`; ctx.fillRect(0, 0, W, H); }
}

module.exports = { drawFrame, initState, W, H, FPS, DUR, manualStep: true, countAt, T_OVER, T_RESET, MAXN };
