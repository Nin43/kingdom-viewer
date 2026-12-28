'use strict';
/* Рендер трейлера «Гравити Фолс × Нин».
   node scripts/render_gft.js            → work/gft/video_raw.mp4
   node scripts/render_gft.js --stills   → work/gft/qc/*.jpg (ключевые кадры)  */
const path = require('path');
const fs = require('fs');
const { spawn, execFileSync } = require('child_process');
const { createCanvas } = require('../tools2d/node_modules/@napi-rs/canvas');
const scene = require('./gft_scene');

const ROOT = path.resolve(__dirname, '..');
const OUTDIR = path.join(ROOT, 'work/gft');
const FF = process.env.FFMPEG || execFileSync('python3', ['-c', 'from imageio_ffmpeg import get_ffmpeg_exe; print(get_ffmpeg_exe())']).toString().trim();

(async () => {
  const assets = await scene.init();
  const { W, H, FPS, DUR } = scene;
  const canvas = createCanvas(W, H);
  const ctx = canvas.getContext('2d');

  if (process.argv.includes('--stills')) {
    const dir = path.join(OUTDIR, 'qc');
    fs.mkdirSync(dir, { recursive: true });
    const times = [1.2, 4.0, 6.2, 8.6, 12.0, 13.6, 15.0, 17.4, 19.2, 20.8, 21.5, 22.4, 24.4, 26.4, 28.4, 30.0];
    for (const t of times) {
      scene.drawFrame(ctx, t, assets);
      const f = path.join(dir, `t_${t.toFixed(2)}.jpg`);
      fs.writeFileSync(f, await canvas.encode('jpeg', 92));
      console.log('still', f);
    }
    return;
  }

  const total = Math.round(DUR * FPS);
  const out = path.join(OUTDIR, 'video_raw.mp4');
  const ff = spawn(FF, [
    '-y', '-loglevel', 'error',
    '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', `${W}x${H}`, '-r', String(FPS), '-i', '-',
    '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-movflags', '+faststart',
    out
  ], { stdio: ['pipe', 'inherit', 'inherit'] });

  const t0 = Date.now();
  for (let i = 0; i < total; i++) {
    const t = i / FPS;
    scene.drawFrame(ctx, t, assets);
    const buf = canvas.data();
    if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
    if (i % 60 === 0) {
      const fps = i / ((Date.now() - t0) / 1000);
      process.stdout.write(`\r${i}/${total}  ${fps.toFixed(1)} fps  `);
    }
  }
  ff.stdin.end();
  await new Promise((res, rej) => ff.on('close', c => (c === 0 ? res() : rej(new Error('ffmpeg exit ' + c)))));
  console.log(`\nготово: ${out}  (${((Date.now() - t0) / 1000).toFixed(0)} c)`);
})();
