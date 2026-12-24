// horror_scene.js — «НЕ ОТКРЫВАЙ ДВЕРЬ» 90с, 1080x1920, Canvas 2D.
// База: код пользователя (room/door/hero/monster/phone/captions), расширено до
// живой непрерывной анимации: дыхание, моргание, походка, параллакс, слои,
// дрожание камеры, дверь, тень монстра независимо от света, твист в финале.
// Работает и в браузере (script), и в Node (@napi-rs/canvas).
(function (root) {
  const W = 1080, H = 1920, DUR = 90;

  const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
  const smooth = v => { v = clamp(v); return v * v * (3 - 2 * v); };
  const lerp = (a, b, k) => a + (b - a) * k;
  const sin = Math.sin, cos = Math.cos;
  let g = null;
  let t = 0;

  // ---------- базовые примитивы (из кода пользователя) ----------
  function rect(x, y, w, h, color) { g.fillStyle = color; g.fillRect(x, y, w, h); }
  function poly(points, color, stroke, lw) {
    g.beginPath(); g.moveTo(...points[0]);
    points.slice(1).forEach(p => g.lineTo(...p));
    g.closePath(); g.fillStyle = color; g.fill();
    if (stroke) { g.strokeStyle = stroke; g.lineWidth = lw || 4; g.stroke(); }
  }
  function oval(x, y, rx, ry, color, stroke, lw) {
    g.beginPath(); g.ellipse(x, y, rx, ry, 0, 0, Math.PI * 2);
    g.fillStyle = color; g.fill();
    if (stroke) { g.strokeStyle = stroke; g.lineWidth = lw || 4; g.stroke(); }
  }
  function glow(x, y, r, color) {
    const a = g.createRadialGradient(x, y, 0, x, y, r);
    a.addColorStop(0, color); a.addColorStop(1, 'transparent');
    rect(x - r, y - r, r * 2, r * 2, a);
  }
  function label(s, x, y, size, color = '#e1e4eb', align = 'center', stroke = '#05070c', lw = 8) {
    g.font = `bold ${size}px RubikBold, Arial`;
    g.textAlign = align; g.textBaseline = 'alphabetic';
    if (stroke) { g.strokeStyle = stroke; g.lineWidth = lw; g.strokeText(s, x, y); }
    g.fillStyle = color; g.fillText(s, x, y);
  }
  function line(x1, y1, x2, y2, color, width = 4) {
    g.beginPath(); g.moveTo(x1, y1); g.lineTo(x2, y2);
    g.strokeStyle = color; g.lineWidth = width; g.lineCap = 'round'; g.stroke();
  }
  function lgrad(x0, y0, x1, y1, stops) {
    const gr = g.createLinearGradient(x0, y0, x1, y1);
    stops.forEach(s => gr.addColorStop(s[0], s[1]));
    return gr;
  }

  // детерминированный шум
  function hash(n) { const s = sin(n * 127.1) * 43758.5453; return s - Math.floor(s); }
  // мерцание света лампы
  function flicker(seed) {
    const v = hash(Math.floor(t * 11) + seed);
    return v < 0.06 ? 0.55 + v * 3 : 0.9 + 0.1 * sin(t * 13 + seed);
  }
  // дрожание камеры
  function shake(amount, speed = 31) {
    return { x: (hash(Math.floor(t * speed)) - 0.5) * 2 * amount, y: (hash(Math.floor(t * speed) + 57) - 0.5) * 2 * amount };
  }

  // частицы пыли в лунном свете
  function dust(x0, y0, x1, y1, n, seed, alpha = 0.25) {
    for (let i = 0; i < n; i++) {
      const px = lerp(x0, x1, hash(i * 3.1 + seed) ) + sin(t * 0.4 + i) * 14;
      const py = lerp(y0, y1, hash(i * 7.7 + seed)) + cos(t * 0.3 + i * 2) * 10 - (t * 6 % 40);
      oval(px, py, 2.2, 2.2, `rgba(200,215,240,${alpha * (0.4 + 0.6 * hash(i + seed))})`);
    }
  }

  // ---------- ЛУНА / ОКНО (слой параллакса) ----------
  function moonWindow(x, y, w, h, glowA = 0.22) {
    g.save();
    // рамка
    rect(x - 18, y - 18, w + 36, h + 36, '#0a0f18');
    // небо
    rect(x, y, w, h, lgrad(x, y, x, y + h, [[0, '#18263e'], [1, '#2c4266']]));
    // луна
    const mx = x + w * 0.62, my = y + h * 0.3;
    glow(mx, my, w * 0.9, `rgba(190,210,255,${glowA})`);
    oval(mx, my, w * 0.16, w * 0.16, '#e8eeff');
    oval(mx - w * 0.05, my - w * 0.03, w * 0.035, w * 0.035, '#c9d4ee');
    oval(mx + w * 0.04, my + w * 0.05, w * 0.025, w * 0.025, '#c9d4ee');
    // облака (параллакс — медленно плывут)
    for (let i = 0; i < 3; i++) {
      const cx = x + ((t * (6 + i * 3) + i * 260) % (w + 240)) - 120;
      const cy = y + h * (0.22 + i * 0.2);
      oval(cx, cy, w * 0.22, w * 0.05, 'rgba(120,145,190,0.35)');
      oval(cx + w * 0.12, cy + 8, w * 0.15, w * 0.04, 'rgba(120,145,190,0.30)');
    }
    // силуэты домов (дальний слой)
    for (let i = 0; i < 5; i++) {
      const bx = x + i * (w / 5);
      const bh = h * (0.18 + hash(i * 5.5) * 0.22);
      rect(bx, y + h - bh, w / 5 - 6, bh, '#0d1526');
      if (hash(i * 9.1) > 0.5) rect(bx + 12, y + h - bh + 12, 10, 14, 'rgba(255,220,150,0.5)');
    }
    // крестовина рамы
    line(x + w / 2, y, x + w / 2, y + h, '#0a0f18', 14);
    line(x, y + h / 2, x + w, y + h / 2, '#0a0f18', 14);
    rect(x - 18, y - 18, w + 36, h + 36, 'rgba(10,15,24,0)');
    g.restore();
  }

  // занавеска (качается)
  function curtain(x, y, w, h, swaySeed = 0) {
    const sw = sin(t * 0.8 + swaySeed) * 8;
    poly([[x, y], [x + w, y], [x + w + sw * 0.4, y + h], [x - sw * 0.4, y + h]],
      lgrad(x, y, x + w, y, [[0, '#232c3d'], [0.5, '#2c3850'], [1, '#1c2433']]), '#0d121c', 6);
    line(x + w * 0.33, y, x + w * 0.33 + sw * 0.3, y + h, 'rgba(10,14,22,0.5)', 5);
    line(x + w * 0.66, y, x + w * 0.66 + sw * 0.2, y + h, 'rgba(10,14,22,0.5)', 5);
  }

  // ---------- КОМНАТА (параллакс-слои) ----------
  function bedroom(par = 0) {
    // задняя стена
    rect(-60, -40, W + 120, H + 80, lgrad(0, 0, 0, H, [[0, '#0c1220'], [0.55, '#141c2c'], [1, '#0a0f1a']]));
    // обои — полосы
    for (let i = 0; i < 9; i++) rect(-60 + i * 140 + par * 0.3, -40, 60, 1400, 'rgba(255,255,255,0.015)');
    // окно с луной (дальний слой, параллакс 0.3)
    const wx = 660 - par * 0.3, wy = 300;
    moonWindow(wx, wy, 300, 430);
    curtain(wx - 110, wy - 60, 130, 560, 0);
    curtain(wx + 285, wy - 60, 130, 560, 2);
    // луч лунного света
    poly([[wx + 40, wy + 430], [wx + 260, wy + 430], [wx + 560, 1460], [wx - 240, 1460]],
      lgrad(0, wy + 430, 0, 1460, [[0, 'rgba(140,170,230,0.16)'], [1, 'rgba(140,170,230,0.02)']]));
    dust(wx - 100, wy + 460, wx + 320, 1300, 26, 3, 0.22);
    // кровать (средний слой, параллакс 0.6)
    const bx = 70 - par * 0.6;
    rect(bx, 1150, 620, 420, lgrad(0, 1150, 0, 1570, [[0, '#2b3648'], [1, '#1a2333']]));
    rect(bx + 20, 1120, 580, 90, '#39465c');          // спинка
    rect(bx + 30, 1210, 560, 130, '#46536b');          // подунка
    rect(bx + 30, 1330, 560, 210, lgrad(0, 1330, 0, 1540, [[0, '#31405c'], [1, '#243049']])); // одеяло
    line(bx + 310, 1330, bx + 310, 1540, 'rgba(10,14,22,0.35)', 5);
    // тумбочка
    const nx = 760 - par * 0.6;
    rect(nx, 1280, 240, 290, lgrad(0, 1280, 0, 1570, [[0, '#242e40'], [1, '#161d2b']]));
    rect(nx + 20, 1320, 200, 90, '#2c3a50', '#0d121c', 5);
    oval(nx + 120, 1365, 12, 12, '#8a7a5c');
    // пол
    poly([[-60, 1570], [W + 60, 1570], [W + 60, H + 40], [-60, H + 40]], lgrad(0, 1570, 0, H, [[0, '#1a2130'], [1, '#0d1119']]));
    for (let i = 0; i < 8; i++) line(-60 + i * 160, 1570, -160 + i * 190, H + 40, 'rgba(5,8,14,0.5)', 6);
    // часы на тумбочке (видны крупно в сцене 15-23)
    clock(nx + 120, 1210, 78, false);
    // передний слой: ковёр
    oval(540, 1750, 500, 130, '#20293a');
    oval(540, 1750, 380, 95, '#283349');
  }

  // часы (стрелки идут, тиканье визуально)
  function clock(cx, cy, r, big) {
    glow(cx, cy, r * 2.2, 'rgba(255,200,120,0.10)');
    oval(cx, cy, r, r, lgrad(cx - r, cy - r, cx + r, cy + r, [[0, '#3a465c'], [1, '#1c2433']]), '#0a0e16', 8);
    oval(cx, cy, r * 0.82, r * 0.82, '#e9e4d8', '#0a0e16', 5);
    for (let i = 0; i < 12; i++) {
      const a = i * Math.PI / 6;
      line(cx + sin(a) * r * 0.68, cy - cos(a) * r * 0.68, cx + sin(a) * r * 0.78, cy - cos(a) * r * 0.78, '#2a2f3a', big ? 8 : 5);
    }
    // 03:00 — часовая на 3, минутная на 12, секундная тикает
    const sa = Math.floor(t) % 60 * Math.PI / 30;
    line(cx, cy, cx + sin(Math.PI / 2) * r * 0.45, cy - cos(Math.PI / 2) * r * 0.45, '#161a24', big ? 12 : 8);
    line(cx, cy, cx, cy - r * 0.62, '#161a24', big ? 8 : 6);
    line(cx, cy, cx + sin(sa) * r * 0.7, cy - cos(sa) * r * 0.7, '#b74343', big ? 4 : 3);
    oval(cx, cy, r * 0.06, r * 0.06, '#161a24');
  }

  // ---------- ГЕРОЙ (дыхание, моргание, глаза, голова, руки, походка) ----------
  // opts: {x,y,s,face(1/-1),walk(0..1 phase),walking,armLift(0..1),headTilt,look(-1..1),sit}
  function hero(x, y, s, o = {}) {
    const face = o.face === -1 ? -1 : 1;
    const breathing = 1 + sin(t * 2.1) * 0.013;             // дыхание
    const walkP = o.walk || 0;
    const walking = !!o.walking;
    const bob = walking ? Math.abs(sin(walkP * Math.PI * 2)) * 14 : sin(t * 2.1) * 3;
    const blink = (Math.floor(t * 10) % 43 === 0) || (Math.floor(t * 10 + 2) % 97 === 0);
    const look = o.look !== undefined ? o.look : sin(t * 0.7) * 0.6;
    const headTilt = (o.headTilt || 0) + sin(t * 1.3) * 0.03;
    const armLift = o.armLift || 0;

    g.save();
    g.translate(x, y - bob);
    g.scale(s * face, s * breathing);

    // тень под ногами
    oval(0, 418 - bob, 150, 34, 'rgba(3,5,10,0.5)');

    // ноги (походка)
    const lsw = walking ? sin(walkP * Math.PI * 2) * 105 : 0;
    const rsw = walking ? -lsw : 0;
    line(-45, 250, -45 + lsw * 0.5, 405 - Math.abs(lsw) * 0.12, '#2c3a4e', 58);
    line(45, 250, 45 + rsw * 0.5, 405 - Math.abs(rsw) * 0.12, '#243247', 58);
    oval(-45 + lsw * 0.5 + 12, 408 - Math.abs(lsw) * 0.12, 52, 22, '#141a26', '#05070c', 5);
    oval(45 + rsw * 0.5 + 12, 408 - Math.abs(rsw) * 0.12, 52, 22, '#141a26', '#05070c', 5);

    // торс (худи) с градиентом
    poly([[-105, 90], [105, 90], [150, 300], [-150, 300]],
      lgrad(-120, 90, 130, 300, [[0, '#4c5c74'], [0.6, '#3a4a60'], [1, '#2b3950']]), '#0b0f17', 7);
    // капюшон
    oval(0, 95, 118, 56, '#42526a', '#0b0f17', 6);
    line(0, 130, 0, 290, 'rgba(11,15,23,0.5)', 5);

    // руки: одна может подниматься (телефон), при ходьбе машут
    const asw = walking ? sin(walkP * Math.PI * 2) * 70 : sin(t * 2.1) * 4;
    // левая рука
    line(-95, 130, -150 - asw * 0.4, 300 - armLift * 120, '#3a4a60', 48);
    oval(-150 - asw * 0.4, 306 - armLift * 120, 30, 30, '#c0a08d', '#0b0f17', 5);
    // правая рука (жест)
    line(95, 130, 150 + asw * 0.4, 300 - (o.gesture || 0) * 130, '#33435a', 48);
    oval(150 + asw * 0.4, 306 - (o.gesture || 0) * 130, 30, 30, '#c0a08d', '#0b0f17', 5);

    // шея + голова
    g.save();
    g.rotate(headTilt);
    rect(-26, 40, 52, 70, '#a98a77');
    oval(0, -30, 92, 110, lgrad(-70, -140, 70, 60, [[0, '#d3b09b'], [1, '#a98873']]), '#0b0f17', 6);
    // уши
    oval(-92, -25, 16, 26, '#bb9a86', '#0b0f17', 5);
    oval(92, -25, 16, 26, '#bb9a86', '#0b0f17', 5);
    // волосы
    poly([[-95, -50], [-112, -125], [-58, -172], [8, -150], [76, -170], [108, -95], [88, -38], [45, -95], [-25, -75]],
      lgrad(0, -180, 0, -40, [[0, '#2b2d3a'], [1, '#191a24']]), '#05070c', 6);
    // глаза (моргание + зрачки следят)
    if (blink) {
      line(-55, -38, -15, -38, '#22232d', 8);
      line(15, -38, 55, -38, '#22232d', 8);
    } else {
      const wide = o.wide || 0;
      oval(-36, -40, 20 + wide * 4, 25 + wide * 6, '#f2ede4', '#22232d', 4);
      oval(38, -40, 20 + wide * 4, 25 + wide * 6, '#f2ede4', '#22232d', 4);
      oval(-36 + look * 9, -40 + (o.lookY || 0) * 8, 9, 12, '#22232d');
      oval(38 + look * 9, -40 + (o.lookY || 0) * 8, 9, 12, '#22232d');
      oval(-38 + look * 9, -45 + (o.lookY || 0) * 8, 3, 4, '#fff');
      oval(36 + look * 9, -45 + (o.lookY || 0) * 8, 3, 4, '#fff');
    }
    // брови (страх)
    const fear = o.fear || 0;
    line(-58, -76 - fear * 8, -16, -84 + fear * 4, '#191a24', 9);
    line(16, -84 + fear * 4, 60, -76 - fear * 8, '#191a24', 9);
    // рот
    if (fear > 0.5) oval(2, 22, 16, 20 + fear * 8, '#4a2f2f', '#22232d', 5);
    else line(-18, 26, 22, 26, '#715651', 6);
    g.restore();
    g.restore();
  }

  // ---------- ДВЕРЬ ----------
  function door(cx, topY, w, h, open = 0, lightFromGap = 1) {
    // косяк
    rect(cx - w / 2 - 26, topY - 26, w + 52, h + 40, lgrad(cx - w/2, topY, cx + w/2, topY, [[0, '#181e2a'], [1, '#10151f']]), '#05070c', 8);
    rect(cx - w / 2, topY, w, h, '#07090f');
    // светящаяся щель (растёт при открытии)
    const gap = open * w * 0.5;
    if (gap > 1) {
      rect(cx - w / 2, topY, gap, h, lgrad(cx - w/2, topY, cx - w/2 + gap, topY, [[0, `rgba(190,205,235,${0.5 * lightFromGap})`], [1, 'rgba(190,205,235,0.05)']]));
    }
    // полотно двери (перспектива при открытии)
    const edge = cx + w / 2 - gap * 2;
    poly([[cx - w / 2 + gap, topY], [edge, topY + open * 60], [edge, topY + h - open * 45], [cx - w / 2 + gap, topY + h]],
      lgrad(cx - w/2, topY, edge, topY + h, [[0, '#4d4143'], [0.5, '#3d3436'], [1, '#2c2529']]), '#0a0c12', 7);
    // филёнки
    if (edge - (cx - w/2 + gap) > 120) {
      line(cx - w/2 + gap + 26, topY + 60, edge - 26, topY + 66 + open * 50, 'rgba(20,16,18,0.6)', 7);
      line(cx - w/2 + gap + 26, topY + h - 60, edge - 26, topY + h - 66 - open * 40, 'rgba(20,16,18,0.6)', 7);
    }
    // ручка
    if (edge - (cx - w/2 + gap) > 60) oval(edge - 42, topY + h * 0.52, 15, 15, lgrad(edge - 55, topY + h * 0.52 - 15, edge - 30, topY + h * 0.52 + 15, [[0, '#d8c294'], [1, '#8a7550']]), '#0a0c12', 5);
    // глазок
    oval(cx + w * 0.12 - gap * 0.8, topY + h * 0.45, 13, 13, '#8a7550', '#0a0c12', 4);
    oval(cx + w * 0.12 - gap * 0.8, topY + h * 0.45, 6, 6, '#1a202e');
    // тень под дверью (двигается независимо от света)
    const shx = cx - w * 0.3 + sin(t * 0.9) * w * 0.18;
    poly([[cx - w / 2 + 14, topY + h - 8], [cx + w / 2 - 14, topY + h - 8], [cx + w / 2 - 30, topY + h + 26], [cx - w / 2 + 30, topY + h + 26]], 'rgba(2,3,7,0.85)');
    oval(shx, topY + h + 6, w * 0.24, 16, 'rgba(2,3,7,0.9)');
  }

  // ---------- КОРИДОР (перспектива, лампа) ----------
  function corridor(par = 0, lampFlick = 1) {
    rect(-60, -40, W + 120, H + 80, '#0b101a');
    // перспективный пол/потолок
    poly([[-60, H + 40], [W + 60, H + 40], [700, 1180], [380, 1180]], lgrad(0, 1180, 0, H, [[0, '#232b3a'], [1, '#0f141f']]));
    poly([[-60, -40], [W + 60, -40], [700, 320], [380, 320]], '#0d1320');
    poly([[-60, -40], [380, 320], [380, 1180], [-60, H + 40]], lgrad(0, 0, 380, 0, [[0, '#161d2b'], [1, '#1d2635']]));
    poly([[W + 60, -40], [700, 320], [700, 1180], [W + 60, H + 40]], lgrad(W, 0, 700, 0, [[0, '#121927'], [1, '#1b2432']]));
    // двери вдоль стен (параллакс)
    for (let i = 0; i < 3; i++) {
      const k = i / 3;
      const yy = lerp(340, 640, k), hh = lerp(500, 330, k);
      const xx = lerp(40, 250, k) - par * (0.4 + k * 0.5);
      rect(xx, yy, 150 - k * 60, hh, '#0d1320', '#05070c', 6);
      rect(W - xx - 150 + k * 60 + par * (0.4 + k * 0.5), yy, 150 - k * 60, hh, '#0d1320', '#05070c', 6);
    }
    // лампа под потолком
    const lf = lampFlick * flicker(7);
    line(540, 320, 540, 430, '#05070c', 10);
    glow(540, 470, 420, `rgba(255,214,150,${0.16 * lf})`);
    oval(540, 445, 70, 34, `rgba(255,226,170,${0.75 * lf})`, '#0a0e16', 6);
    // дверь в конце коридора
    door(540, 560, 250, 640, 0, 0.4);
    // трещины пола
    for (let i = 0; i < 6; i++) line(380 + i * 64, 1180, 300 + i * 96, H + 20, 'rgba(5,8,14,0.55)', 5);
  }

  // ---------- МОНСТР ----------
  function monster(x, y, s, alpha = 1, eyes = 1) {
    g.save(); g.translate(x, y); g.scale(s, s); g.globalAlpha = alpha;
    glow(0, -60, 320, 'rgba(120,150,255,0.10)');
    // тело-тень
    poly([[-80, -100], [-150, 140], [-230, 640], [220, 640], [145, 110], [80, -100]],
      lgrad(0, -100, 0, 640, [[0, '#0a0c13'], [1, '#05060b']]));
    // голова
    oval(0, -95, 105, 145, lgrad(-60, -220, 60, 30, [[0, '#0d1019'], [1, '#06070c']]));
    // глаза (мерцают)
    const ea = eyes * (0.75 + 0.25 * sin(t * 7));
    if (ea > 0.05) {
      glow(-43, -100, 60, `rgba(240,235,220,${0.25 * ea})`);
      glow(43, -100, 60, `rgba(240,235,220,${0.25 * ea})`);
      oval(-43, -100, 17, 8, `rgba(242,231,214,${ea})`);
      oval(43, -100, 17, 8, `rgba(242,231,214,${ea})`);
    }
    // рот (тонкая линия — без жестости)
    line(-30, 5, 30, 5, '#3c343b', 6);
    g.restore();
  }

  // тень монстра, ползущая по стене (независимо от света)
  function wallShadowMonster(x, y, s, alpha) {
    g.save(); g.translate(x, y); g.scale(s, s); g.globalAlpha = alpha;
    poly([[-60, -80], [-120, 100], [-170, 480], [160, 480], [110, 80], [60, -80]], 'rgba(3,4,8,0.85)');
    oval(0, -75, 80, 110, 'rgba(3,4,8,0.9)');
    oval(-33, -80, 12, 6, `rgba(220,225,240,${0.5 + 0.5 * sin(t * 5)})`);
    oval(33, -80, 12, 6, `rgba(220,225,240,${0.5 + 0.5 * sin(t * 5 + 1)})`);
    g.restore();
  }

  // ---------- ТЕЛЕФОН ----------
  function phoneScreen(message, typed) {
    rect(-90, -170, 860, 1240, lgrad(0, -170, 770, 1070, [[0, '#151a26'], [1, '#0a0d14']]));
    rect(-70, -140, 820, 1180, '#05070c');
    rect(-50, -120, 780, 1140, lgrad(0, -120, 730, 1020, [[0, '#1c2941'], [1, '#101a2c']]));
    // время
    label('03:00', 340, 180, 110, '#dfe6f5');
    label('нет сети', 340, 260, 40, '#7c8ba8');
    // сообщение
    rect(-10, 380, 700, 420, 'rgba(52,67,88,0.9)');
    label('НЕИЗВЕСТНЫЙ', 340, 470, 44, '#e8b96a');
    const words = message.split(' ');
    const rows = []; let row = '';
    for (const w of words) {
      if ((row + ' ' + w).length > 20) { rows.push(row); row = w; }
      else row += (row ? ' ' : '') + w;
    }
    rows.push(row);
    const shown = typed === undefined ? 999 : Math.floor(typed);
    let count = 0;
    rows.forEach((s, i) => {
      if (count >= shown) return;
      const part = s.slice(0, shown - count);
      label(part, 340, 570 + i * 66, 46, '#e1e4eb');
      count += s.length;
    });
    // вибрация-линии (когда дрожит)
    const vib = (t > 23.4 && t < 24.6) || (t > 80.2 && t < 81.4);
    if (vib) {
      for (let i = 0; i < 3; i++) {
        const a = 0.5 + 0.5 * sin(t * 40 + i * 2);
        line(-100 - i * 22, 200 + i * 60, -100 - i * 22, 320 + i * 60, `rgba(140,160,200,${a})`, 6);
        line(790 + i * 22, 200 + i * 60, 790 + i * 22, 320 + i * 60, `rgba(140,160,200,${a})`, 6);
      }
    }
  }
  function phoneInHand(message, typed) {
    // рука держит телефон (крупный план)
    g.save();
    g.translate(150, 330);
    g.rotate(sin(t * 0.9) * 0.012);
    // пальцы
    oval(60, 1160, 90, 120, '#c0a08d', '#0b0f17', 6);
    oval(660, 1130, 70, 150, '#b5957f', '#0b0f17', 6);
    phoneScreen(message, typed);
    g.restore();
  }
  // телефон на тумбочке (лежит, вибрирует)
  function phoneOnTable(x, y, s, vib) {
    g.save(); g.translate(x, y); g.scale(s, s);
    const shx = vib ? sin(t * 55) * 8 : 0;
    g.rotate(vib ? sin(t * 55) * 0.05 : 0);
    rect(-150 + shx, -20, 300, 56, '#05070c');
    rect(-135 + shx, -10, 270, 40, '#1c2941');
    if (vib) glow(0, 10, 200, 'rgba(120,160,255,0.25)');
    g.restore();
  }

  // ---------- ГЛАЗОК (рыбий глаз) ----------
  function peephole(monsterVisible, eyeClose) {
    rect(0, 0, W, H, '#05070c');
    const cx = 540, cy = 900, R = 430;
    g.save();
    g.beginPath(); g.arc(cx, cy, R, 0, Math.PI * 2); g.clip();
    // коридор в искажении
    rect(0, 0, W, H, lgrad(0, 0, 0, H, [[0, '#46536e'], [1, '#1a2334']]));
    oval(cx, cy, R, R, lgrad(cx, cy - R, cx, cy + R, [[0, '#5a6a88'], [1, '#232e44']]));
    // перспективный коридор
    poly([[cx - 200, cy - 240], [cx + 200, cy - 240], [cx + 320, cy + 320], [cx - 320, cy + 320]], '#3a4a66');
    poly([[cx - 120, cy - 140], [cx + 120, cy - 140], [cx + 170, cy + 180], [cx - 170, cy + 180]], '#4a5c7c');
    // лампа вверху
    glow(cx, cy - 260, 220, `rgba(255,225,170,${0.8 * flicker(3)})`);
    oval(cx, cy - 260, 46, 22, 'rgba(255,230,180,0.8)');
    if (monsterVisible) {
      const a = smooth(monsterVisible);
      monster(cx, cy + 40, 0.78, a, 1.6);
      if (eyeClose > 0) {
        // глаз приближается вплотную
        oval(cx, cy, 120 * eyeClose, 150 * eyeClose, '#e8e2d4', '#0a0c12', 10);
        oval(cx, cy, 52 * eyeClose, 70 * eyeClose, '#141821');
        oval(cx - 26 * eyeClose, cy - 30 * eyeClose, 16 * eyeClose, 20 * eyeClose, '#fff');
      }
    }
    // искажение рыбьего глаза — тёмный край
    const vg = g.createRadialGradient(cx, cy, R * 0.72, cx, cy, R);
    vg.addColorStop(0, 'transparent'); vg.addColorStop(1, 'rgba(0,0,0,0.55)');
    rect(cx - R, cy - R, R * 2, R * 2, vg);
    g.restore();
    g.beginPath(); g.arc(cx, cy, R + 26, 0, Math.PI * 2);
    g.strokeStyle = '#1d2534'; g.lineWidth = 14; g.stroke();
    g.strokeStyle = '#0a0e16'; g.lineWidth = 30;
    g.beginPath(); g.arc(cx, cy, R + 52, 0, Math.PI * 2); g.stroke();
  }

  // ---------- СУБТИТРЫ ----------
  const captions = [
    [0, 7, 'Не открывай дверь в три часа ночи.'],
    [7, 15, 'Он проснулся от странного звука.'],
    [15, 23, 'На часах было ровно 03:00.'],
    [23, 32, 'Пришло сообщение от неизвестного.'],
    [32, 42, 'Не открывай дверь. Даже если услышишь меня.'],
    [42, 51, 'В коридоре кто-то стоял.'],
    [51, 61, 'И этот кто-то говорил его голосом.'],
    [61, 71, 'Герой посмотрел в глазок.'],
    [71, 80, 'За дверью никого не было.'],
    [80, 86, 'Но сообщение пришло снова.'],
    [86, 90, 'Оно уже внутри.']
  ];
  function drawCaptions() {
    const cap = captions.find(a => t >= a[0] && t < a[1]);
    if (!cap || t <= 2 || t >= 88.6) return;
    const words = cap[2].split(' ');
    const rows = []; let s2 = '';
    for (const w of words) {
      if ((s2 + ' ' + w).length > 30) { rows.push(s2); s2 = w; }
      else s2 += (s2 ? ' ' : '') + w;
    }
    rows.push(s2);
    const hgt = 60 + rows.length * 62;
    rect(40, 1600 - (rows.length - 1) * 20, 1000, hgt, 'rgba(3,5,10,0.66)');
    rows.forEach((r, i) => label(r, 540, 1668 + i * 62, 54));
  }

  // зерно плёнки + виньетка
  function grain() {
    g.save();
    for (let i = 0; i < 60; i++) {
      const gx = hash(i * 13 + Math.floor(t * 20)) * W;
      const gy = hash(i * 29 + Math.floor(t * 20)) * H;
      rect(gx, gy, 3, 3, `rgba(255,255,255,${0.05 * hash(i + t)})`);
    }
    g.restore();
  }
  function vignette(strength = 0.8) {
    const v = g.createRadialGradient(540, 920, 320, 540, 960, 1250);
    v.addColorStop(0, 'transparent');
    v.addColorStop(1, `rgba(0,0,0,${strength})`);
    rect(0, 0, W, H, v);
  }

  // ГЛАВНЫЙ КАДР — режиссёрская сборка 90 секунд
  function frame(ctx, time) {
    g = ctx;
    t = Math.min(Math.max(time, 0), DUR);
    g.setTransform(1, 0, 0, 1, 0, 0);
    rect(0, 0, W, H, '#05070c');

    // ---- камера: зум/пан/тряска по сценам ----
    let zoom = 1.02, px = 0, py = 0, sh = 0;
    if (t < 3) { zoom = 1.0 + 0.02 * t; }
    else if (t < 15) { zoom = 1.04 + 0.05 * smooth((t - 3) / 12); py = 20 * smooth((t - 3) / 12); }
    else if (t < 23) { zoom = 1.25 + 0.1 * smooth((t - 15) / 8); px = -120 * smooth((t - 15) / 8); }
    else if (t < 32) { zoom = 1.05 + 0.04 * smooth((t - 23) / 9); }
    else if (t < 42) { zoom = 1.1 + 0.05 * smooth((t - 32) / 10); sh = t > 33 && t < 36 ? 3 : 0; }
    else if (t < 51) { zoom = 1.12; px = 40 * smooth((t - 42) / 9); sh = 2.5; }
    else if (t < 61) { zoom = 1.15 + 0.1 * smooth((t - 51) / 10); sh = 4 + 2 * sin(t * 2); }
    else if (t < 71) { zoom = 1.02 + 0.22 * smooth((t - 60) / 11); sh = 6; }
    else if (t < 80) { zoom = 1.06 + 0.06 * smooth((t - 71) / 9); sh = 3 + 2 * sin(t * 3); }
    else if (t < 86) { zoom = 1.18; sh = t > 80.2 && t < 81.6 ? 5 : 2; }
    else { zoom = 1.05 + 0.35 * smooth((t - 86) / 2.4); sh = 9; }
    const sk = sh > 0 ? shake(sh) : { x: 0, y: 0 };
    g.save();
    g.translate(W / 2 + sk.x + px, H / 2 + sk.y + py);
    g.scale(zoom, zoom);
    g.translate(-W / 2, -H / 2);

    // ================= СЦЕНЫ =================
    if (t < 15) {
      // СПАЛЬНЯ: герой просыпается
      bedroom(sin(t * 0.3) * 14);
      const wake = smooth((t - 6.5) / 3);
      // герой сидит на кровати
      hero(380, 1180, 1.5, {
        face: 1, look: lerp(-0.4, 0.5, wake), lookY: lerp(0.4, 0, wake),
        headTilt: lerp(0.12, 0, wake), wide: wake * 0.4, fear: wake * 0.5,
        armLift: 0.15 * sin(t * 1.1), gesture: 0
      });
      // телефон на тумбочке
      phoneOnTable(880, 1250, 0.9, false);
      // лунный свет из окна
      glow(810, 520, 500, 'rgba(120,150,220,0.10)');
      if (t > 6.8 && t < 8.2) {
        // звук: половица скрипнула — звуковые волны у двери
        const a = 1 - (t - 6.8) / 1.4;
        for (let i = 0; i < 3; i++) oval(980, 900, 30 + i * 40 * (1 - a), 20 + i * 26 * (1 - a), `rgba(200,210,230,${0.25 * a})`);
      }
    } else if (t < 23) {
      // ЧАСЫ 03:00 крупно
      rect(0, 0, W, H, lgrad(0, 0, 0, H, [[0, '#0a0f1a'], [1, '#141c2c']]));
      bedroom(-30);
      rect(0, 0, W, H, 'rgba(4,6,11,0.72)');
      clock(540, 900, 330, true);
      label('03:00', 540, 1380, 120, '#e8e2d4');
      // тикающие волны
      const beat = (t % 1);
      if (beat < 0.15) glow(540, 900, 500, 'rgba(255,210,150,0.10)');
    } else if (t < 32) {
      // ТЕЛЕФОН ВИБРИРУЕТ на тумбочке, рука тянется
      bedroom(0);
      rect(0, 0, W, H, 'rgba(4,6,11,0.45)');
      const vib = t < 25.2;
      phoneOnTable(880, 1235, 1.5, vib);
      if (t > 25.4) {
        // рука героя поднимает телефон (анимация)
        const k = smooth((t - 25.4) / 3);
        const hx = lerp(420, 640, k), hy = lerp(1500, 1150, k);
        line(hx - 60, hy + 190, hx, hy + 40, '#3a4a60', 60);
        oval(hx, hy, 46, 52, '#c0a08d', '#0b0f17', 6);
        // экран в руке
        g.save(); g.translate(hx + 130, hy - 330); g.scale(0.62, 0.62);
        phoneScreen('Не открывай дверь', undefined);
        g.restore();
        glow(hx + 130, hy - 200, 300, 'rgba(120,160,255,0.18)');
      }
      if (vib) label('вибрация…', 860, 1470, 46, '#8fa3c5');
    } else if (t < 42) {
      // СООБЩЕНИЕ НА ЭКРАНЕ (печатается по буквам)
      rect(0, 0, W, H, '#05070c');
      glow(540, 700, 700, 'rgba(60,90,150,0.12)');
      const msg = t < 33 ? 'Не открывай дверь' : 'Не открывай дверь. Даже если услышишь меня.';
      const typed = clamp((t - 32.2) / 3.2) * msg.length;
      phoneInHand(msg, typed);
      // пальцы подрагивают
      if (sin(t * 30) > 0.9) rect(0, 0, W, H, 'rgba(120,150,220,0.03)');
    } else if (t < 51) {
      // КОРИДОР: герой идёт к двери (походка, параллакс)
      const wk = (t - 42) / 9;
      corridor(wk * 120, 1);
      // герой уходит вглубь (уменьшается)
      const hs = lerp(1.75, 1.2, smooth(wk));
      const hy2 = lerp(1680, 1330, smooth(wk));
      glow(lerp(390, 480, smooth(wk)), hy2 - 200, 380, 'rgba(140,170,230,0.14)');
      hero(lerp(390, 480, smooth(wk)), hy2, hs, {
        face: 1, walking: true, walk: wk * 4.2,
        look: 0.7, fear: 0.35, headTilt: 0.04
      });
      // его тень на стене (искажённая)
      g.save(); g.globalAlpha = 0.35;
      wallShadowMonster(240, 1300, 0.5, 0.35);
      g.restore();
    } else if (t < 61) {
      // У ДВЕРИ: голос за дверью
      corridor(120, 0.8);
      hero(320, 1300, 1.35, { face: 1, look: 0.9, wide: 0.7, fear: 0.8, headTilt: 0.06, gesture: 0.3 });
      // дверь крупнее
      door(700, 480, 420, 900, 0, 0.4);
      // полоса света под дверью + ТЕНЬ МОНСТРА, движущаяся НЕЗАВИСИМО от света
      rect(510, 1370, 380, 22, 'rgba(190,205,235,0.5)');
      const shx = 640 + sin(t * 1.1) * 130, shw = 150 + sin(t * 0.7) * 40;
      oval(shx, 1381, shw, 24, 'rgba(2,3,7,0.98)');
      oval(shx + sin(t * 2.3) * 60, 1378, shw * 0.5, 16, 'rgba(2,3,7,0.98)');
      // «голос его голосом» — субтитр + волны из-за двери
      if (t > 53) {
        const a = 0.5 + 0.5 * sin(t * 6);
        for (let i = 0; i < 3; i++) oval(760 + 200, 950, 40 + i * 46, 26 + i * 30, `rgba(190,200,220,${0.10 * a})`);
      }
    } else if (t < 71) {
      // ГЛАЗОК
      const eyeClose = t > 68.2 ? smooth((t - 68.2) / 1.2) : 0;
      const mv = t > 63.8 ? smooth((t - 63.8) / 1.6) : 0;
      peephole(mv, eyeClose);
      if (t > 69.4) {
        // резкий приближённый глаз — без крови
        rect(0, 0, W, H, 'rgba(3,4,8,0.5)');
      }
    } else if (t < 80) {
      // ДВЕРЬ МЕДЛЕННО ОТКРЫВАЕТСЯ — за дверью никого
      corridor(120, 0.7);
      const open = smooth((t - 72.5) / 6.5);
      door(700, 480, 420, 900, open, 1);
      // световое пятно на стене + тень монстра, ползущая НЕЗАВИСИМО от света
      const wx = 300 + sin((t - 71) * 0.55) * 170;
      glow(360, 900, 420, 'rgba(170,190,230,0.16)');
      wallShadowMonster(wx, 1050, 1.3, 0.72 * smooth((t - 72) / 3));
      hero(240, 1360, 1.3, { face: 1, look: 0.9, wide: 0.5, fear: 0.9, gesture: 0.15 });
      // свет из открытой двери
      if (open > 0.02) {
        g.save(); g.globalAlpha = open * 0.5;
        poly([[500, 520], [560, 520], [220, 1900], [-200, 1900]], lgrad(500, 520, 100, 1900, [[0, 'rgba(200,215,245,0.5)'], [1, 'rgba(200,215,245,0.02)']]));
        g.restore();
      }
    } else if (t < 86) {
      // СНОВА СООБЩЕНИЕ
      rect(0, 0, W, H, '#05070c');
      glow(540, 800, 700, 'rgba(150,40,40,0.10)');
      phoneInHand('Оно уже внутри.', clamp((t - 80.6) / 2.2) * 16);
      // экран мерцает красным
      if (sin(t * 20) > 0.6) rect(0, 0, W, H, 'rgba(150,30,30,0.05)');
    } else {
      // ТВИСТ: монстр УЖЕ В КОМНАТЕ, тень за спиной героя
      bedroom(0);
      rect(0, 0, W, H, 'rgba(3,4,8,0.72)');
      hero(430, 1250, 1.5, { face: 1, look: 0, lookY: -1, wide: 1, fear: 1, headTilt: -0.05 });
      // огромная тень монстра поднимается ЗА героем
      const k2 = smooth((t - 86) / 1.8);
      g.save(); g.globalAlpha = 0.92 * k2;
      monster(560, 600, 2.0, 1, 2.2);
      g.restore();
      // красный контровой свет на герое и комнате
      glow(560, 500, 640, `rgba(190,60,60,${0.22 * k2})`);
      glow(430, 1050, 300, `rgba(190,70,70,${0.18 * k2})`);
      label('ОНО УЖЕ ВНУТРИ.', 540, 1680, 92, '#d05050');
    }
    g.restore();

    // ---- титры / субтитры / финальное затемнение ----
    if (t < 3.2) {
      const a = 1 - smooth((t - 2.2) / 1.0);
      g.save(); g.globalAlpha = a;
      rect(0, 0, W, H, 'rgba(3,5,10,0.55)');
      label('НЕ ОТКРЫВАЙ ДВЕРЬ', 540, 820, 86);
      label('03:00', 540, 980, 130, '#b74343');
      g.restore();
    }
    drawCaptions();
    grain();
    vignette(t > 86 ? 0.92 : 0.8);
    if (t >= 88.6) {
      const a = smooth((t - 88.6) / 1.2);
      rect(0, 0, W, H, `rgba(0,0,0,${a})`);
    }
  }

  const api = { frame, W, H, DUR };
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  root.HORROR_SCENE = api;
})(typeof window !== 'undefined' ? window : globalThis);
