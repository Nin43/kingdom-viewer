// nininfo_scene.js — «НИН» моушн-инфографика, 1280x720, 56с, стиль оригинала:
// красный фон, чёрная плоская графика, крупная кинетическая типографика (Oswald).
// Склейки по битам 72 BPM (0.833с). Работает в Node (@napi-rs/canvas) и браузере.
(function (root) {
  const W = 1280, H = 720, DUR = 56.0, BEAT = 60 / 72;
  let g = null;
  let t = 0;

  const RED = '#d9202e', RED_D = '#b01522', BLACK = '#0d0d10', WHITE = '#f4f1ec';
  const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
  const outBack = v => { v = clamp(v); const c1 = 1.70158, c3 = c1 + 1; return 1 + c3 * Math.pow(v - 1, 3) + c1 * Math.pow(v - 1, 2); };
  const outCubic = v => 1 - Math.pow(1 - clamp(v), 3);
  const smooth = v => { v = clamp(v); return v * v * (3 - 2 * v); };
  const sin = Math.sin;

  function rect(x, y, w, h, c) { g.fillStyle = c; g.fillRect(x, y, w, h); }
  function poly(pts, c) {
    g.beginPath(); g.moveTo(...pts[0]);
    pts.slice(1).forEach(p => g.lineTo(...p));
    g.closePath(); g.fillStyle = c; g.fill();
  }
  function oval(x, y, rx, ry, c) {
    g.beginPath(); g.ellipse(x, y, rx, ry, 0, 0, Math.PI * 2); g.fillStyle = c; g.fill();
  }
  function line(x1, y1, x2, y2, c, w) {
    g.beginPath(); g.moveTo(x1, y1); g.lineTo(x2, y2);
    g.strokeStyle = c; g.lineWidth = w; g.lineCap = 'round'; g.stroke();
  }
  // крупный конденсированный текст (как в оригинале)
  function bigText(s, x, y, size, color, align = 'center', scale = 1, alpha = 1) {
    g.save();
    g.translate(x, y); g.scale(scale, scale);
    g.globalAlpha = alpha;
    g.font = `${size}px Oswald, RubikBold, Arial`;
    g.textAlign = align; g.textBaseline = 'middle';
    g.fillStyle = color;
    g.fillText(s, 0, 0);
    g.restore();
  }
  // «въезд» слова: пружина + срез
  function punchText(s, x, y, size, color, tin, dur = 0.45) {
    const k = outBack(clamp(tin / dur));
    const a = clamp(tin / 0.18);
    bigText(s, x, y, size, color, 'center', 0.6 + 0.4 * k, a);
  }

  // фон с лёгкой текстурой (как в оригинале — приглушённый красный с шумом)
  function bg() {
    const gr = g.createRadialGradient(W / 2, H / 2, 100, W / 2, H / 2, 900);
    gr.addColorStop(0, '#e52331'); gr.addColorStop(1, RED_D);
    rect(0, 0, W, H, gr);
    // зерно
    for (let i = 0; i < 90; i++) {
      const gx = (Math.sin(i * 127.1 + Math.floor(t * 12) * 3.7) * 43758.5453) % 1;
      const gy = (Math.sin(i * 311.7 + Math.floor(t * 12) * 1.3) * 12543.2371) % 1;
      rect(Math.abs(gx) * W, Math.abs(gy) * H, 2, 2, 'rgba(0,0,0,0.05)');
    }
    // виньетка
    const v = g.createRadialGradient(W / 2, H / 2, 260, W / 2, H / 2, 860);
    v.addColorStop(0, 'rgba(0,0,0,0)'); v.addColorStop(1, 'rgba(60,0,5,0.35)');
    rect(0, 0, W, H, v);
  }
  // ударная волна на бите
  function beatPulse() {
    const ph = (t % BEAT) / BEAT;
    if (ph < 0.22) rect(0, 0, W, H, `rgba(255,255,255,${0.05 * (1 - ph / 0.22)})`);
  }

  // ---------- ПЛОСКИЕ ИКОНКИ (чёрные, как в оригинале) ----------
  function iconStar(x, y, r, c = BLACK) {
    const pts = [];
    for (let i = 0; i < 10; i++) {
      const a = -Math.PI / 2 + i * Math.PI / 5;
      const rr = i % 2 === 0 ? r : r * 0.45;
      pts.push([x + Math.cos(a) * rr, y + Math.sin(a) * rr]);
    }
    poly(pts, c);
  }
  function iconBook(x, y, s, c = BLACK) {
    rect(x - s, y - s * 0.75, s * 2, s * 1.5, c);
    rect(x - s * 0.82, y - s * 0.55, s * 0.7, s * 1.1, RED);
    rect(x + s * 0.12, y - s * 0.55, s * 0.7, s * 1.1, RED);
    line(x, y - s * 0.55, x, y + s * 0.55, c, s * 0.12);
  }
  function iconPlay(x, y, s, c = BLACK) {
    oval(x, y, s, s, c);
    poly([[x - s * 0.3, y - s * 0.42], [x - s * 0.3, y + s * 0.42], [x + s * 0.48, y]], RED);
  }
  function iconFriends(x, y, s, c = BLACK) {
    oval(x - s * 0.55, y - s * 0.35, s * 0.34, s * 0.34, c);
    poly([[x - s * 1.05, y + s * 0.75], [x - s * 0.55, y - s * 0.02], [x - s * 0.05, y + s * 0.75]], c);
    oval(x + s * 0.55, y - s * 0.35, s * 0.34, s * 0.34, c);
    poly([[x + s * 0.05, y + s * 0.75], [x + s * 0.55, y - s * 0.02], [x + s * 1.05, y + s * 0.75]], c);
  }
  function iconJacket(x, y, s, c = BLACK) {
    // бомбер: корпус + рукава + ворот + тонкая молния
    rect(x - s * 0.62, y - s * 0.7, s * 1.24, s * 1.45, c);           // корпус
    poly([[x - s * 0.62, y - s * 0.7], [x - s * 1.05, y - s * 0.15],  // левый рукав
          [x - s * 0.85, y + s * 0.65], [x - s * 0.55, y + s * 0.4]], c);
    poly([[x + s * 0.62, y - s * 0.7], [x + s * 1.05, y - s * 0.15],  // правый рукав
          [x + s * 0.85, y + s * 0.65], [x + s * 0.55, y + s * 0.4]], c);
    poly([[x - s * 0.34, y - s * 0.7], [x, y - s * 1.0], [x + s * 0.34, y - s * 0.7]], c); // ворот
    rect(x - s * 0.045, y - s * 0.7, s * 0.09, s * 1.45, RED);       // молния
    rect(x - s * 0.62, y + s * 0.55, s * 1.24, s * 0.22, c);         // резинка снизу
  }
  function iconSmile(x, y, s, c = BLACK) {
    oval(x, y, s, s, c);
    oval(x - s * 0.35, y - s * 0.25, s * 0.13, s * 0.2, RED);
    oval(x + s * 0.35, y - s * 0.25, s * 0.13, s * 0.2, RED);
    g.beginPath(); g.arc(x, y + s * 0.1, s * 0.52, 0.15 * Math.PI, 0.85 * Math.PI);
    g.strokeStyle = RED; g.lineWidth = s * 0.16; g.lineCap = 'round'; g.stroke();
  }
  function iconBolt(x, y, s, c = BLACK) {
    poly([[x + s * 0.15, y - s], [x - s * 0.55, y + s * 0.15], [x - s * 0.05, y + s * 0.15],
          [x - s * 0.25, y + s], [x + s * 0.55, y - s * 0.1], [x + s * 0.05, y - s * 0.1]], c);
  }
  function iconShield(x, y, s, c = BLACK) {
    poly([[x, y - s], [x + s * 0.85, y - s * 0.55], [x + s * 0.7, y + s * 0.45], [x, y + s],
          [x - s * 0.7, y + s * 0.45], [x - s * 0.85, y - s * 0.55]], c);
    g.save(); g.translate(x, y); g.rotate(0.78);
    rect(-s * 0.1, -s * 0.5, s * 0.2, s, RED); rect(-s * 0.5, -s * 0.1, s, s * 0.2, RED);
    g.restore();
  }
  function iconFlag(x, y, s, c = BLACK) {
    line(x - s * 0.5, y - s, x - s * 0.5, y + s, c, s * 0.16);
    poly([[x - s * 0.42, y - s * 0.95], [x + s * 0.85, y - s * 0.55], [x - s * 0.42, y - s * 0.1]], c);
  }
  function iconDuo(x, y, s, c = BLACK) {
    // ты + нин: две фигуры
    oval(x - s * 0.75, y - s * 0.45, s * 0.36, s * 0.4, c);
    poly([[x - s * 1.3, y + s * 0.85], [x - s * 0.75, y + s * 0.02], [x - s * 0.2, y + s * 0.85]], c);
    oval(x + s * 0.75, y - s * 0.45, s * 0.36, s * 0.4, c);
    poly([[x + s * 0.2, y + s * 0.85], [x + s * 0.75, y + s * 0.02], [x + s * 1.3, y + s * 0.85]], c);
    bigText('+', x, y + s * 0.1, s * 0.8, RED);
  }
  // «шипастый» круг (как мозг в шипах в оригинале)
  function spikeCircle(x, y, r, rot = 0) {
    g.save(); g.translate(x, y); g.rotate(rot);
    for (let i = 0; i < 16; i++) {
      const a = i * Math.PI / 8;
      poly([[Math.cos(a) * r * 1.28, Math.sin(a) * r * 1.28],
            [Math.cos(a + 0.11) * r, Math.sin(a + 0.11) * r],
            [Math.cos(a - 0.11) * r, Math.sin(a - 0.11) * r]], BLACK);
    }
    oval(0, 0, r, r, BLACK);
    oval(0, 0, r * 0.82, r * 0.82, RED);
    g.restore();
  }

  // голова Нина — плоский силуэт (из официального рига, загружается как картинка)
  let ninHead = null;
  function setNinHead(img) { ninHead = img; }
  let makeCanvas = (w, h) => { const cv = document.createElement('canvas'); cv.width = w; cv.height = h; return cv; };
  function setCanvasFactory(fn) { makeCanvas = fn; }
  function drawNinHead(x, y, s, mode = 'black') {
    // mode: 'black' — чёрный силуэт как иллюстрации оригинала; 'color' — как есть
    if (!ninHead) return;
    const w = s, h = s * ninHead.height / ninHead.width;
    if (mode === 'black') {
      // силуэт через временный canvas
      if (!drawNinHead._c || drawNinHead._w !== Math.round(w)) {
        const tmp = makeCanvas(Math.round(w), Math.round(h));
        const tc = tmp.getContext('2d');
        tc.drawImage(ninHead, 0, 0, tmp.width, tmp.height);
        tc.globalCompositeOperation = 'source-in';
        tc.fillStyle = BLACK;
        tc.fillRect(0, 0, tmp.width, tmp.height);
        drawNinHead._c = tmp; drawNinHead._w = Math.round(w);
      }
      g.drawImage(drawNinHead._c, x - w / 2, y - h / 2);
    } else {
      g.drawImage(ninHead, x - w / 2, y - h / 2, w, h);
    }
  }

  // ---------- СЦЕНЫ ----------
  function grid4(tin) {
    // сетка 2x2 как в оригинале: 4 карточки с иконками и подписями
    const cells = [
      ['ГЕРОЙ', iconStar], ['ИСТОРИИ', iconBook],
      ['ВИДЕО', iconPlay], ['ДРУЗЬЯ', iconFriends]
    ];
    const cw = W / 2, ch = H / 2;
    for (let i = 0; i < 4; i++) {
      const [label, icon] = cells[i];
      const x0 = (i % 2) * cw, y0 = Math.floor(i / 2) * ch;
      const k = outCubic(clamp((tin - i * 0.22) / 0.5));
      if (k <= 0) continue;
      g.save();
      g.globalAlpha = k;
      g.translate(0, (1 - k) * 60);
      // рамка ячейки
      g.strokeStyle = 'rgba(244,241,236,0.85)'; g.lineWidth = 5;
      g.strokeRect(x0 + 14, y0 + 14, cw - 28, ch - 28);
      icon(x0 + cw / 2, y0 + ch * 0.42, 74);
      bigText(label, x0 + cw / 2, y0 + ch * 0.78, 64, WHITE);
      g.restore();
    }
    // центральный крест как в оригинале
    line(W / 2, 30, W / 2, H - 30, 'rgba(244,241,236,0.85)', 5);
    line(30, H / 2, W - 30, H / 2, 'rgba(244,241,236,0.85)', 5);
  }

  function wordWithIcon(word, iconFn, tin, opts = {}) {
    // крупное слово + иллюстрация справа/снизу (как «ДЕПРЕССАНТЫ» + мозг)
    const wy = opts.wy || 250;
    punchText(word, W / 2, wy, opts.size || 150, WHITE, tin);
    if (iconFn) {
      const k = outBack(clamp((tin - 0.25) / 0.55));
      g.save();
      g.globalAlpha = clamp((tin - 0.25) / 0.2);
      const ix = opts.ix || W / 2, iy = opts.iy || 470;
      iconFn(ix, iy, (opts.iconS || 120) * (0.5 + 0.5 * k));
      g.restore();
    }
  }

  function splitCard(left, right, tin) {
    // разделённый экран со стрелкой (как «ТРЕВОГА → СПОКОЙСТВИЕ»)
    const k1 = outBack(clamp(tin / 0.5));
    const k2 = outBack(clamp((tin - 0.35) / 0.5));
    bigText(left, W * 0.25, H * 0.36, 88, WHITE, 'center', 0.7 + 0.3 * k1, clamp(tin / 0.2));
    bigText(right, W * 0.75, H * 0.36, 88, WHITE, 'center', 0.7 + 0.3 * k2, clamp((tin - 0.35) / 0.2));
    // стрелка ниже слов
    const ka = outCubic(clamp((tin - 0.55) / 0.4));
    g.save(); g.globalAlpha = ka;
    const ax = W / 2, ay = H * 0.62;
    line(ax - 90, ay, ax + 30, ay, BLACK, 18);
    poly([[ax + 30, ay - 40], [ax + 115, ay], [ax + 30, ay + 40]], BLACK);
    g.restore();
  }

  // таймлайн карточек (с, заголовок)
  const CARDS = [
    { t0: 0.0, fn: (tin) => grid4(tin) },
    { t0: 4.2, fn: (tin) => wordWithIcon('НИН', null, tin, { wy: 210, size: 230 }) },
    { t0: 4.2, keep: true, fn: (tin) => { // голова Нина под словом «НИН»
        const k = outBack(clamp((tin - 0.3) / 0.6));
        g.save(); g.globalAlpha = clamp((tin - 0.3) / 0.25);
        drawNinHead(W / 2, 500, 300 * (0.5 + 0.5 * k), 'black');
        g.restore(); } },
    { t0: 7.5, fn: (tin) => wordWithIcon('ЖЁЛТАЯ КУРТКА', iconJacket, tin, { size: 110, iconS: 130 }) },
    { t0: 10.8, fn: (tin) => wordWithIcon('ОН ВСЕГДА УЛЫБАЕТСЯ', iconSmile, tin, { size: 92, iconS: 120 }) },
    { t0: 14.2, fn: (tin) => splitCard('СКУКА', 'ПРИКЛЮЧЕНИЕ', tin) },
    { t0: 17.5, fn: (tin) => wordWithIcon('ОН НЕ СДАЁТСЯ', iconBolt, tin, { size: 110, iconS: 130 }) },
    { t0: 20.8, fn: (tin) => wordWithIcon('ОН ЗАЩИЩАЕТ ДРУЗЕЙ', iconShield, tin, { size: 100, iconS: 125 }) },
    { t0: 24.2, fn: (tin) => wordWithIcon('ОН ВЕДЁТ ЗА СОБОЙ', iconFlag, tin, { size: 104, iconS: 125 }) },
    { t0: 27.5, fn: (tin) => { // ТЫ + НИН
        punchText('ТЫ + НИН', W / 2, 240, 170, WHITE, tin);
        const k = outBack(clamp((tin - 0.3) / 0.6));
        g.save(); g.globalAlpha = clamp((tin - 0.3) / 0.25);
        iconDuo(W / 2, 450, 118 * (0.5 + 0.5 * k));
        g.restore();
        punchText('КОМАНДА', W / 2, 648, 84, BLACK, tin - 0.6); } },
    { t0: 30.8, fn: (tin) => { // Нин в шипастом круге (как мозг в оригинале)
        const k = outBack(clamp(tin / 0.55));
        spikeCircle(W / 2, H / 2, 190 * (0.4 + 0.6 * k), tin * 0.35);
        g.save(); g.globalAlpha = clamp((tin - 0.2) / 0.3);
        drawNinHead(W / 2, H / 2, 250 * (0.5 + 0.5 * k), 'black');
        g.restore(); } },
    { t0: 34.2, fn: (tin) => punchText('ТВОЙ ГЕРОЙ', W / 2, H / 2, 170, WHITE, tin) },
    { t0: 38.0, fn: (tin) => punchText('УЖЕ ЖДЁТ', W / 2, H / 2, 190, WHITE, tin) },
    { t0: 41.5, fn: (tin) => { // финальный логотип
        punchText('НИН', W / 2, 260, 250, WHITE, tin);
        const k = outBack(clamp((tin - 0.3) / 0.6));
        g.save(); g.globalAlpha = clamp((tin - 0.3) / 0.25);
        drawNinHead(W / 2, 520, 260 * (0.5 + 0.5 * k), 'black');
        g.restore(); } },
    { t0: 46.0, fn: (tin) => { // финальный hold (как «УГРОЗА ЖИЗНИ…» в оригинале)
        const a = clamp(tin / 0.5);
        const pulse = 1 + 0.015 * sin(t * 4);
        bigText('НИН — ТВОЙ ГЕРОЙ', W / 2, 300, 120, WHITE, 'center', pulse, a);
        bigText('ПИШИ В КОММЕНТАРИЯХ', W / 2, 480, 74, BLACK, 'center', 1, clamp((tin - 0.4) / 0.4));
        // маленькая голова сверху
        g.save(); g.globalAlpha = a;
        drawNinHead(W / 2, 130, 130, 'black');
        g.restore(); } },
  ];

  function frame(ctx, time) {
    g = ctx;
    t = clamp(time, 0, DUR);
    g.setTransform(1, 0, 0, 1, 0, 0);
    rect(0, 0, W, H, RED);
    bg();
    // активные карточки
    for (let i = 0; i < CARDS.length; i++) {
      const c = CARDS[i];
      const t1 = (i + 1 < CARDS.length) ? CARDS[i + 1].t0 : DUR;
      if (t >= c.t0 && t < t1) c.fn(t - c.t0);
    }
    beatPulse();
    if (t < 0.4) rect(0, 0, W, H, `rgba(0,0,0,${1 - t / 0.4})`);
  }

  const api = { frame, W, H, DUR, setNinHead, setCanvasFactory, BEAT };
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  root.NININFO_SCENE = api;
})(typeof window !== 'undefined' ? window : globalThis);
