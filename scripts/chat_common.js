'use strict';
/* Общий рендер «скринкаста переписки» в стиле Telegram (тёмная тема).
   Сцена-обёртка передаёт путь к JSON с сообщениями:
   { title, color, messages:[{from:'in'|'out', text, t}] }
   720×1280. */
const fs = require('fs');
const path = require('path');
const { createCanvas, GlobalFonts } = require('../tools2d/node_modules/@napi-rs/canvas');

const W = 720, H = 1280, FPS = 30;
GlobalFonts.registerFromPath(path.resolve(__dirname, '../work/fonts/Montserrat.ttf'), 'Mont');

const HEADER_H = 150;      // фейковый статус-бар + шапка чата
const INPUT_H = 104;
const MAXW = 520;
const PAD_X = 16, PAD_Y = 12;
const FONT = 26, LH = 33;
const T_MSG = 13;

const meas = createCanvas(8, 8).getContext('2d');

function wrap(text, font, maxW) {
  meas.font = font;
  const words = String(text).split(/\s+/);
  const lines = [];
  let cur = '';
  for (const w of words) {
    const test = cur ? cur + ' ' + w : w;
    if (meas.measureText(test).width > maxW && cur) {
      lines.push(cur);
      cur = w;
    } else {
      cur = test;
    }
  }
  if (cur) lines.push(cur);
  return lines;
}

function hashColor(seed) {
  let h = 0;
  for (let i = 0; i < seed.length; i++) h = (h * 31 + seed.charCodeAt(i)) % 360;
  return h;
}

function prepare(file) {
  const data = JSON.parse(fs.readFileSync(path.resolve(__dirname, '..', file), 'utf8'));
  const items = [];
  for (const m of data.messages) {
    const lines = wrap(m.text, `500 ${FONT}px Mont`, MAXW - PAD_X * 2);
    meas.font = `500 ${FONT}px Mont`;
    let tw = 0;
    for (const l of lines) tw = Math.max(tw, meas.measureText(l).width);
    const w = Math.min(MAXW, Math.max(96, tw + PAD_X * 2));
    const h = lines.length * LH + PAD_Y * 2 + 12;
    items.push({ ...m, lines, w, h });
  }
  return { data, items };
}

function buildState(file) {
  const { data, items } = prepare(file);
  let y = 0;
  let prevSide = null;
  for (const it of items) {
    y += prevSide === it.from ? 8 : 16;
    it.y = y;
    y += it.h;
    prevSide = it.from;
  }
  const contentH = y;
  const last = items[items.length - 1];
  const DUR = last.t + 3.2;
  return {
    items, contentH, DUR,
    title: data.title,
    color: data.color,
    hue: hashColor(data.title),
    scroll: 0,
    lastT: 0,
  };
}

function drawStatusBar(ctx, t) {
  ctx.save();
  ctx.fillStyle = 'rgba(255,255,255,0.92)';
  ctx.font = '600 22px Mont';
  ctx.textAlign = 'left';
  const hh = 21, mm = String(11 + Math.floor(t / 60)).padStart(2, '0');
  ctx.fillText(`${hh}:${mm}`, 34, 42);
  ctx.textAlign = 'right';
  // батарейка и сеть
  ctx.strokeStyle = 'rgba(255,255,255,0.85)';
  ctx.lineWidth = 2.4;
  ctx.strokeRect(628, 26, 44, 21);
  ctx.fillStyle = 'rgba(255,255,255,0.85)';
  ctx.fillRect(630, 28, 34, 17);
  ctx.beginPath(); ctx.arc(690, 36, 3, 0, Math.PI * 2); ctx.fill();
  for (let i = 0; i < 4; i++) {
    ctx.fillStyle = `rgba(255,255,255,${0.35 + i * 0.16})`;
    ctx.fillRect(556 + i * 9, 46 - i * 5 - 6, 6, i * 5 + 6);
  }
  ctx.restore();
}

function drawHeader(ctx, st, typing) {
  ctx.save();
  const g = ctx.createLinearGradient(0, 0, 0, HEADER_H);
  g.addColorStop(0, '#17212b');
  g.addColorStop(1, '#1c2733');
  ctx.fillStyle = g;
  ctx.fillRect(0, 0, W, HEADER_H);
  ctx.fillStyle = 'rgba(0,0,0,0.25)';
  ctx.fillRect(0, HEADER_H - 1, W, 1);

  // стрелка назад
  ctx.strokeStyle = 'rgba(210,225,240,0.92)';
  ctx.lineWidth = 3.4;
  ctx.lineCap = 'round';
  ctx.beginPath();
  ctx.moveTo(44, 100); ctx.lineTo(26, 114); ctx.lineTo(44, 128);
  ctx.stroke();

  // аватар
  const ax = 84, ay = 114, ar = 28;
  const ag = ctx.createLinearGradient(ax - ar, ay - ar, ax + ar, ay + ar);
  ag.addColorStop(0, `hsl(${st.hue},45%,58%)`);
  ag.addColorStop(1, `hsl(${(st.hue + 40) % 360},45%,42%)`);
  ctx.fillStyle = ag;
  ctx.beginPath(); ctx.arc(ax, ay, ar, 0, Math.PI * 2); ctx.fill();
  ctx.fillStyle = 'rgba(255,255,255,0.95)';
  ctx.font = '700 26px Mont';
  ctx.textAlign = 'center';
  ctx.fillText(st.title[0].toUpperCase(), ax, ay + 9);

  // имя и статус
  ctx.textAlign = 'left';
  ctx.fillStyle = 'rgba(255,255,255,0.96)';
  ctx.font = '600 27px Mont';
  ctx.fillText(st.title, 126, 110);
  ctx.font = '500 19px Mont';
  ctx.fillStyle = typing ? 'rgba(110,190,255,0.95)' : 'rgba(150,168,186,0.9)';
  ctx.fillText(typing ? 'печатает…' : 'был(а) недавно', 126, 136);

  // три точки
  ctx.fillStyle = 'rgba(210,225,240,0.9)';
  for (let i = 0; i < 3; i++) {
    ctx.beginPath(); ctx.arc(676, 104 + i * 10, 3.2, 0, Math.PI * 2); ctx.fill();
  }
  ctx.restore();
}

function drawInput(ctx) {
  ctx.save();
  ctx.fillStyle = '#17212b';
  ctx.fillRect(0, H - INPUT_H, W, INPUT_H);
  ctx.fillStyle = 'rgba(255,255,255,0.10)';
  ctx.beginPath();
  ctx.roundRect(96, H - INPUT_H + 20, W - 180, 56, 28);
  ctx.fill();
  ctx.fillStyle = 'rgba(150,170,190,0.75)';
  ctx.font = '500 23px Mont';
  ctx.textAlign = 'left';
  ctx.fillText('Сообщение', 116, H - INPUT_H + 56);
  // скрепка и смайлик
  ctx.strokeStyle = 'rgba(150,170,190,0.75)';
  ctx.lineWidth = 2.6;
  ctx.beginPath();
  ctx.arc(52, H - INPUT_H + 48, 11, -0.6, 3.2);
  ctx.stroke();
  ctx.beginPath(); ctx.arc(W - 46, H - INPUT_H + 48, 13, 0, Math.PI * 2); ctx.stroke();
  ctx.beginPath(); ctx.arc(W - 51, H - INPUT_H + 44, 1.8, 0, Math.PI * 2); ctx.fillStyle = 'rgba(150,170,190,0.75)'; ctx.fill();
  ctx.restore();
}

function bubble(ctx, it, x, y, alpha, scale, showCheck, read) {
  ctx.save();
  ctx.globalAlpha = alpha;
  const cx = x + it.w / 2, cy = y + it.h / 2;
  ctx.translate(cx, cy);
  ctx.scale(scale, scale);
  ctx.translate(-cx, -cy);

  const r = 18;
  ctx.shadowColor = 'rgba(0,0,0,0.35)';
  ctx.shadowBlur = 10;
  ctx.shadowOffsetY = 2;
  ctx.beginPath();
  if (it.from === 'out') {
    ctx.roundRect(x, y, it.w, it.h, [r, r, 4, r]);
    ctx.fillStyle = '#2b5278';
  } else {
    ctx.roundRect(x, y, it.w, it.h, [r, r, r, 4]);
    ctx.fillStyle = '#213141';
  }
  ctx.fill();
  ctx.shadowColor = 'transparent';
  ctx.shadowBlur = 0;
  ctx.shadowOffsetY = 0;

  ctx.fillStyle = it.from === 'out' ? 'rgba(255,255,255,0.97)' : 'rgba(232,240,248,0.97)';
  ctx.font = `500 ${FONT}px Mont`;
  ctx.textAlign = 'left';
  for (let i = 0; i < it.lines.length; i++) {
    ctx.fillText(it.lines[i], x + PAD_X, y + PAD_Y + 22 + i * LH);
  }

  // время
  const tw = 54;
  ctx.font = `500 ${T_MSG}px Mont`;
  ctx.fillStyle = it.from === 'out' ? 'rgba(200,225,255,0.62)' : 'rgba(160,180,200,0.62)';
  ctx.textAlign = 'right';
  const time = it.t < 60 ? `21:${String(0 + Math.floor(it.t / 3) % 60).padStart(2, '0')}` : '21:59';
  ctx.fillText(time, x + it.w - PAD_X - (it.from === 'out' ? 20 : 0), y + it.h - 12);
  if (it.from === 'out' && showCheck) {
    ctx.strokeStyle = read ? 'rgba(120,190,255,0.95)' : 'rgba(200,225,255,0.55)';
    ctx.lineWidth = 2;
    const bx = x + it.w - PAD_X - 14, by = y + it.h - 16;
    ctx.beginPath(); ctx.moveTo(bx, by); ctx.lineTo(bx + 4, by + 4); ctx.lineTo(bx + 10, by - 5); ctx.stroke();
    if (read) {
      ctx.beginPath(); ctx.moveTo(bx + 6, by); ctx.lineTo(bx + 10, by + 4); ctx.lineTo(bx + 16, by - 5); ctx.stroke();
    }
  }
  ctx.restore();
}

function typingBubble(ctx, y, side, t) {
  const w = 92, h = 56;
  const x = side === 'out' ? W - 20 - w : 20;
  ctx.save();
  ctx.beginPath();
  if (side === 'out') { ctx.roundRect(x, y, w, h, [16, 16, 4, 16]); ctx.fillStyle = '#2b5278'; }
  else { ctx.roundRect(x, y, w, h, [16, 16, 16, 4]); ctx.fillStyle = '#213141'; }
  ctx.fill();
  for (let i = 0; i < 3; i++) {
    const ph = Math.sin(t * 6 - i * 0.7) * 0.5 + 0.5;
    ctx.fillStyle = `rgba(220,235,250,${0.35 + 0.55 * ph})`;
    ctx.beginPath();
    ctx.arc(x + 24 + i * 22, y + h / 2, 6, 0, Math.PI * 2);
    ctx.fill();
  }
  ctx.restore();
}

function drawFrame(ctx, t) {
  const st = DRAW_STATE;
  ctx.fillStyle = '#0a1119';
  ctx.fillRect(0, 0, W, H);

  // «обои» — мягкие пятна
  const g = ctx.createRadialGradient(W * 0.25, H * 0.3, 40, W * 0.25, H * 0.3, H * 0.9);
  g.addColorStop(0, 'rgba(34,52,72,0.45)');
  g.addColorStop(1, 'rgba(11,20,29,0)');
  ctx.fillStyle = g;
  ctx.fillRect(0, 0, W, H);
  const g2 = ctx.createRadialGradient(W * 0.85, H * 0.78, 30, W * 0.85, H * 0.78, H * 0.7);
  g2.addColorStop(0, 'rgba(24,40,58,0.42)');
  g2.addColorStop(1, 'rgba(11,20,29,0)');
  ctx.fillStyle = g2;
  ctx.fillRect(0, 0, W, H);

  const areaTop = HEADER_H, areaBot = H - INPUT_H;
  const areaH = areaBot - areaTop;

  // что уже видно
  const shown = st.items.filter((m) => m.t <= t);
  const typingNext = st.items.find((m) => m.t > t && m.t - t < 1.35);

  // цель прокрутки
  let target = 0;
  if (shown.length) {
    const lastShown = shown[shown.length - 1];
    const bottom = typingNext ? typingNext.y + 56 : lastShown.y + lastShown.h;
    target = Math.max(0, bottom - (areaH - 34));
  }
  target = Math.min(target, Math.max(0, st.contentH + 60 - areaH));
  st.scroll += (target - st.scroll) * 0.16;

  // лента
  ctx.save();
  ctx.beginPath();
  ctx.rect(0, areaTop, W, areaH);
  ctx.clip();
  const bottomShown = shown.length ? shown[shown.length - 1].y + shown[shown.length - 1].h : 0;
  const padTop = bottomShown + 46 < areaH ? (areaH - 46 - bottomShown) : 30;
  const oy = areaTop - st.scroll + padTop;
  for (const m of shown) {
    const age = t - m.t;
    const k = Math.min(1, age / 0.22);
    const alpha = 0.35 + 0.65 * k;
    const scale = 0.94 + 0.06 * k;
    const x = m.from === 'out' ? W - 20 - m.w : 20;
    const read = age > 1.1;
    bubble(ctx, m, x, oy + m.y, alpha, scale, true, read);
  }
  if (typingNext) typingBubble(ctx, oy + typingNext.y, typingNext.from, t);
  ctx.restore();

  drawHeader(ctx, st, !!typingNext);
  drawInput(ctx);
  drawStatusBar(ctx, t);

  // лёгкая виньетка «как с экрана»
  const vg = ctx.createRadialGradient(W / 2, H / 2, 420, W / 2, H / 2, H * 0.78);
  vg.addColorStop(0, 'rgba(0,0,0,0)');
  vg.addColorStop(1, 'rgba(0,0,0,0.35)');
  ctx.fillStyle = vg;
  ctx.fillRect(0, 0, W, H);

  if (t < 0.4) { ctx.fillStyle = `rgba(0,0,0,${1 - t / 0.4})`; ctx.fillRect(0, 0, W, H); }
}

let DRAW_STATE = null;
const DUR = 0;

function makeScene(file) {
  const st = buildState(file);
  return {
    W, H, FPS,
    DUR: st.DUR,
    manualStep: true,
    initState() {
      DRAW_STATE = buildState(file);
      return DRAW_STATE;
    },
    drawFrame,
  };
}

module.exports = { makeScene };
