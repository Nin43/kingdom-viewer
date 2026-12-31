'use strict';
/* Рендер ролика «ХАОС»: node scripts/render_chaos.js [--stills] */
const path = require('path');
const fs = require('fs');
const { spawn, execFileSync } = require('child_process');
const { createCanvas, loadImage } = require('../tools2d/node_modules/@napi-rs/canvas');
const scene = require('./chaos_scene');

const ROOT = path.resolve(__dirname, '..');
const OUTDIR = path.join(ROOT, 'work/chaos');
const FF = process.env.FFMPEG || execFileSync('python3', ['-c', 'from imageio_ffmpeg import get_ffmpeg_exe; print(get_ffmpeg_exe())']).toString().trim();

(async () => {
  fs.mkdirSync(OUTDIR, { recursive: true });
  const { W, H, FPS, DUR } = scene;
  const canvas = createCanvas(W, H);
  const ctx = canvas.getContext('2d');
  const state = scene.initState();
  const grain = await loadImage(fs.readFileSync(path.join(ROOT, 'work/gft/ai/grain.png')));
  state.grainPat = ctx.createPattern(grain, 'repeat');

  if (process.argv.includes('--stills')) {
    const dir = path.join(OUTDIR, 'qc');
    fs.mkdirSync(dir, { recursive: true });
    for (const t of [1.0, 3.0, 8.0, 13.0, 18.0, 24.0, 30.0, 36.0, 42.0, 46.0]) {
      // проматываем физику до нужного момента
      while (state.lastT < t - 1e-9) scene.drawFrame(ctx, Math.min(t, state.lastT + 1 / FPS), state);
      scene.drawFrame(ctx, t, state);
      const f = path.join(dir, `t_${t.toFixed(1)}.jpg`);
      fs.writeFileSync(f, await canvas.encode('jpeg', 92));
      console.log('still', f);
    }
    return;
  }

  const total = Math.round(DUR * FPS);
  const out = path.join(OUTDIR, 'chaos_raw.mp4');
  const ff = spawn(FF, ['-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgba',
    '-s', `${W}x${H}`, '-r', String(FPS), '-i', '-',
    '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p',
    '-movflags', '+faststart', out], { stdio: ['pipe', 'inherit', 'inherit'] });

  const t0 = Date.now();
  for (let i = 0; i < total; i++) {
    scene.drawFrame(ctx, i / FPS, state);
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
