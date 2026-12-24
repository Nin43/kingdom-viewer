// render_horror.js — рендер 2700 кадров 1080x1920@30 через @napi-rs/canvas -> ffmpeg
const { createCanvas, GlobalFonts } = require('../tools2d/node_modules/@napi-rs/canvas');
const { spawn } = require('child_process');
const path = require('path');
const fs = require('fs');

GlobalFonts.registerFromPath(path.join(__dirname, '..', 'work', 'fonts', 'RubikBold.ttf'), 'RubikBold');
const SCENE = require('./horror_scene.js');
const FF = process.env.FFMPEG || 'ffmpeg';

const mode = process.argv[2] || 'stills';
if (mode === 'stills') {
  const times = [1.5, 8, 12, 18, 26, 30, 36, 40, 47, 55, 58, 63, 67, 70, 74, 78, 83, 87.5];
  const outDir = 'work/horror/qc';
  fs.mkdirSync(outDir, { recursive: true });
  const canvas = createCanvas(SCENE.W, SCENE.H);
  const ctx = canvas.getContext('2d');
  for (const tt of times) {
    SCENE.frame(ctx, tt);
    fs.writeFileSync(`${outDir}/t${String(tt).replace('.', '_')}.jpg`, canvas.toBuffer('image/jpeg', 88));
  }
  console.log('stills ok');
} else {
  const FPS = 30, TOTAL = 90;
  const N = FPS * TOTAL;
  const out = process.argv[3] || 'work/horror/video/horror_raw.mp4';
  fs.mkdirSync(path.dirname(out), { recursive: true });
  const canvas = createCanvas(SCENE.W, SCENE.H);
  const ctx = canvas.getContext('2d');
  const ff = spawn(FF, ['-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgba',
    '-s', `${SCENE.W}x${SCENE.H}`, '-r', String(FPS), '-i', '-',
    '-c:v', 'libx264', '-crf', '18', '-preset', 'medium', '-pix_fmt', 'yuv420p', out]);
  let done = 0;
  const write = () => {
    while (done < N) {
      SCENE.frame(ctx, done / FPS);
      const buf = canvas.data(); // RGBA raw
      if (!ff.stdin.write(Buffer.from(buf.buffer || buf))) { done++; ff.stdin.once('drain', write); return; }
      done++;
      if (done % 300 === 0) console.log('frame', done);
    }
    ff.stdin.end();
  };
  ff.on('close', c => console.log('ffmpeg done', c, 'frames', done));
  write();
}
