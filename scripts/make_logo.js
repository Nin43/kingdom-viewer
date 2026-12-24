// make_logo.js — эмблема Nin (бейдж) + водяной знак, Skia
const { createCanvas, GlobalFonts, loadImage } = require('../tools2d/node_modules/@napi-rs/canvas');
const path = require('path');
const FONTS = path.join(__dirname, '..', 'work', 'fonts');
GlobalFonts.registerFromPath(path.join(FONTS, 'RubikBold.ttf'), 'RubikBold');

(async () => {
  const head = await loadImage('work/logo/nin_head.png');
  // --- БЕЙДЖ: круг 512, жёлтое кольцо, голова Нина, лента «НИН» ---
  const S = 512;
  const c = createCanvas(S, S); const x = c.getContext('2d');
  x.clearRect(0, 0, S, S);
  // тень
  x.save(); x.shadowColor = 'rgba(0,0,0,0.45)'; x.shadowBlur = 22; x.shadowOffsetY = 8;
  x.fillStyle = '#1b1e2a';
  x.beginPath(); x.arc(S/2, S/2, S/2 - 14, 0, Math.PI*2); x.fill(); x.restore();
  // жёлтое кольцо
  const rg = x.createLinearGradient(0, 0, S, S);
  rg.addColorStop(0, '#ffd75a'); rg.addColorStop(1, '#f0a020');
  x.lineWidth = 26; x.strokeStyle = rg;
  x.beginPath(); x.arc(S/2, S/2, S/2 - 26, 0, Math.PI*2); x.stroke();
  // голова Нина (влезает в круг)
  const hw = S * 0.78, hh = hw * head.height / head.width;
  x.save();
  x.beginPath(); x.arc(S/2, S/2 - 26, S/2 - 52, 0, Math.PI*2); x.clip();
  x.drawImage(head, (S - hw)/2, S/2 - 26 - hh/2 + 14, hw, hh);
  x.restore();
  // лента «НИН»
  x.fillStyle = '#f0a020';
  x.beginPath(); x.roundRect(S/2 - 150, S - 118, 300, 76, 22); x.fill();
  x.strokeStyle = '#12141c'; x.lineWidth = 6; x.stroke();
  x.fillStyle = '#12141c';
  x.font = '58px RubikBold'; x.textAlign = 'center'; x.textBaseline = 'middle';
  x.fillText('НИН', S/2, S - 78);
  require('fs').writeFileSync('work/logo/badge_nin.png', c.toBuffer('image/png'));
  console.log('badge ok');

  // --- ВОДЯНОЙ ЗНАК: горизонтальный, эмблема + «НИН», полупрозрачный ---
  const W = 560, H = 180;
  const c2 = createCanvas(W, H); const y = c2.getContext('2d');
  y.clearRect(0, 0, W, H);
  y.globalAlpha = 0.85;
  // мини-эмблема
  const bs = 150;
  y.save(); y.shadowColor = 'rgba(0,0,0,0.5)'; y.shadowBlur = 10;
  y.fillStyle = '#1b1e2a';
  y.beginPath(); y.arc(bs/2 + 8, H/2, bs/2 - 4, 0, Math.PI*2); y.fill(); y.restore();
  y.lineWidth = 10; y.strokeStyle = '#f5a623';
  y.beginPath(); y.arc(bs/2 + 8, H/2, bs/2 - 10, 0, Math.PI*2); y.stroke();
  const mw = bs * 0.72, mh = mw * head.height / head.width;
  y.save();
  y.beginPath(); y.arc(bs/2 + 8, H/2, bs/2 - 18, 0, Math.PI*2); y.clip();
  y.drawImage(head, 8 + (bs - mw)/2, H/2 - mh/2 + 4, mw, mh);
  y.restore();
  y.font = '92px RubikBold'; y.textAlign = 'left'; y.textBaseline = 'middle';
  y.strokeStyle = 'rgba(10,12,20,0.9)'; y.lineWidth = 12;
  y.strokeText('НИН', 185, H/2 + 4);
  y.fillStyle = '#ffd75a';
  y.fillText('НИН', 185, H/2 + 4);
  require('fs').writeFileSync('work/logo/watermark_nin.png', c2.toBuffer('image/png'));
  console.log('watermark ok');
})();
