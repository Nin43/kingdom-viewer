'use strict';
/* Универсальный рендер вертикального ролика:
   node scripts/render_vert.js <scene.js> <out.mp4> [--stills <dir>] [--times 1,5,9] */
const path = require('path');
const fs = require('fs');
const { spawn, execFileSync } = require('child_process');
const { createCanvas } = require('../tools2d/node_modules/@napi-rs/canvas');

const ROOT = path.resolve(__dirname, '..');
const [scenePath, outPath] = process.argv.slice(2);
const FF = process.env.FFMPEG || execFileSync('python3', ['-c', 'from imageio_ffmpeg import get_ffmpeg_exe; print(get_ffmpeg_exe())']).toString().trim();

(async () => {
  const scene = require(path.resolve(scenePath));
  const { W, H, FPS, DUR } = scene;
  const canvas = createCanvas(W, H);
  const ctx = canvas.getContext('2d');
  const state = scene.initState ? scene.initState() : {};

  const stillsIdx = process.argv.indexOf('--stills');
  if (stillsIdx > -1) {
    const dir = process.argv[stillsIdx + 1] || path.join(ROOT, 'work/tmp_qc');
    fs.mkdirSync(dir, { recursive: true });
    const tIdx = process.argv.indexOf('--times');
    const times = tIdx > -1 ? process.argv[tIdx + 1].split(',').map(Number)
      : Array.from({ length: 8 }, (_, i) => (DUR * (i + 0.5)) / 8);
    for (const t of times) {
      if (scene.manualStep) {
        for (let tt = (state.stepped || 0); tt < t - 1e-9; tt += 1 / FPS) scene.drawFrame(ctx, tt, state);
        state.stepped = t;
      }
      scene.drawFrame(ctx, t, state);   // сцены сами догоняют физику до t
      const f = path.join(dir, `t_${t.toFixed(1)}.jpg`);
      fs.writeFileSync(f, await canvas.encode('jpeg', 92));
      console.log('still', f);
    }
    return;
  }

  fs.mkdirSync(path.dirname(outPath), { recursive: true });
  const total = Math.round(DUR * FPS);
  const ff = spawn(FF, ['-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgba',
    '-s', `${W}x${H}`, '-r', String(FPS), '-i', '-',
    '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p',
    '-movflags', '+faststart', outPath], { stdio: ['pipe', 'inherit', 'inherit'] });

  const t0 = Date.now();
  for (let i = 0; i < total; i++) {
    scene.drawFrame(ctx, i / FPS, state);
    const buf = canvas.data();
    if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
    if (i % 90 === 0) process.stdout.write(`\r${i}/${total}  ${(i / ((Date.now() - t0) / 1000)).toFixed(1)} fps  `);
  }
  ff.stdin.end();
  await new Promise((res, rej) => ff.on('close', c => (c === 0 ? res() : rej(new Error('ffmpeg exit ' + c)))));
  console.log(`\nготово: ${outPath} (${((Date.now() - t0) / 1000).toFixed(0)} c)`);
})();
