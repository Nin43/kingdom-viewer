// render_nininfo.js — рендер инфографики «НИН» 1280x720@30 -> ffmpeg
const { createCanvas, GlobalFonts, loadImage } = require('../tools2d/node_modules/@napi-rs/canvas');
const { spawn } = require('child_process');
const path = require('path');
const fs = require('fs');

const FONTS = path.join(__dirname, '..', 'work', 'fonts');
GlobalFonts.registerFromPath(path.join(FONTS, 'OswaldBold.ttf'), 'Oswald');
GlobalFonts.registerFromPath(path.join(FONTS, 'RubikBold.ttf'), 'RubikBold');
const SCENE = require('./nininfo_scene.js');

(async () => {
  const head = await loadImage('work/logo/nin_head.png');
  SCENE.setNinHead(head);
  SCENE.setCanvasFactory((w, h) => createCanvas(w, h));
  const mode = process.argv[2] || 'stills';
  if (mode === 'stills') {
    const times = [1.5, 5.5, 8.8, 12, 15.5, 18.8, 22, 25.5, 29, 32.5, 36, 39.5, 43, 50];
    const canvas = createCanvas(SCENE.W, SCENE.H);
    const ctx = canvas.getContext('2d');
    for (const tt of times) {
      SCENE.frame(ctx, tt);
      fs.writeFileSync(`work/nininfo/qc/t${String(tt).replace('.', '_')}.jpg`, canvas.toBuffer('image/jpeg', 88));
    }
    console.log('stills ok');
  } else {
    const FPS = 30, TOTAL = SCENE.DUR;
    const N = Math.round(FPS * TOTAL);
    const out = process.argv[3] || 'work/nininfo/video/nininfo_raw.mp4';
    const canvas = createCanvas(SCENE.W, SCENE.H);
    const ctx = canvas.getContext('2d');
    const ff = spawn(process.env.FFMPEG || 'ffmpeg', ['-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgba',
      '-s', `${SCENE.W}x${SCENE.H}`, '-r', String(FPS), '-i', '-',
      '-c:v', 'libx264', '-crf', '18', '-preset', 'medium', '-pix_fmt', 'yuv420p', out]);
    let done = 0;
    const write = () => {
      while (done < N) {
        SCENE.frame(ctx, done / FPS);
        const buf = canvas.data();
        if (!ff.stdin.write(buf)) { done++; ff.stdin.once('drain', write); return; }
        done++;
        if (done % 300 === 0) console.log('frame', done);
      }
      ff.stdin.end();
    };
    ff.on('close', c => console.log('ffmpeg done', c, 'frames', done));
    write();
  }
})();
