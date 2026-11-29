#!/usr/bin/env node
'use strict';
const fs = require('node:fs');
const path = require('node:path');
const http = require('node:http');
const { spawn, spawnSync } = require('node:child_process');
const { once } = require('node:events');
const puppeteer = require('puppeteer-core');
const timeline = require('../video-timeline.js');
const root = path.resolve(__dirname, '..');
const allowed = new Map([
  ['/', ['index.html', 'text/html; charset=utf-8']],
  ...['world.js', 'world-config.js', 'video-timeline.js', 'video-overlay.js', 'vendor/three.min.js'].map(x => ['/' + x, [x, 'text/javascript; charset=utf-8']]),
  ...['assets/nin.png', 'assets/vlad.png'].map(x => ['/' + x, [x, 'image/png']])
]);
function number(name, fallback, min, max) {
  const n = Number(process.env[name] || fallback);
  if (!Number.isFinite(n) || n < min || n > max) throw new Error(`${name} must be between ${min} and ${max}`);
  return n;
}
function executable() {
  if (process.env.CHROME_PATH) return process.env.CHROME_PATH;
  for (const name of ['google-chrome', 'chromium', 'chromium-browser']) {
    const found = spawnSync('which', [name], { encoding: 'utf8' });
    if (found.status === 0) return found.stdout.trim();
  }
  throw new Error('Chromium not found; set CHROME_PATH');
}
async function run() {
  const width = number('VIDEO_WIDTH', 720, 180, 1920);
  const height = number('VIDEO_HEIGHT', 1280, 320, 1920);
  const fps = number('VIDEO_FPS', 24, 1, 60);
  const duration = number('VIDEO_SECONDS', timeline.duration, 0.1, timeline.duration);
  if (![width, height, fps].every(Number.isInteger) || width % 2 || height % 2) throw new Error('Width and height must be even integers; fps must be an integer');
  const output = path.resolve(process.env.VIDEO_OUTPUT || 'output/наш-мир.mp4');
  fs.mkdirSync(path.dirname(output), { recursive: true });
  const server = http.createServer((req, res) => {
    const entry = allowed.get(new URL(req.url, 'http://127.0.0.1').pathname);
    if (!entry) { res.writeHead(404); res.end(); return; }
    res.writeHead(200, { 'content-type': entry[1], 'cache-control': 'no-store' });
    fs.createReadStream(path.join(root, entry[0])).pipe(res);
  });
  await new Promise(resolve => server.listen(0, '127.0.0.1', resolve));
  let browser, encoder;
  try {
    browser = await puppeteer.launch({ executablePath: executable(), headless: true,
      args: ['--no-sandbox', '--disable-setuid-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
    const page = await browser.newPage();
    page.on('pageerror', error => console.error('Browser error:', error));
    await page.evaluateOnNewDocument(() => {
      window.addEventListener('error', event => { window.__videoError = event.message; });
    });
    await page.setViewport({ width, height, deviceScaleFactor: 1 });
    await page.goto(`http://127.0.0.1:${server.address().port}/?video=1`, { waitUntil: 'networkidle0', timeout: 60000 });
    await page.waitForFunction('window.videoReady === true || window.__videoError', { timeout: 60000 });
    const pageError = await page.evaluate(() => window.__videoError);
    if (pageError) throw new Error(`Browser startup: ${pageError}`);
    await page.evaluate(async () => {
      await Promise.all(['assets/nin.png', 'assets/vlad.png'].map(src => new Promise((resolve, reject) => {
        const img = new Image(); img.onload = resolve; img.onerror = () => reject(new Error('Cannot load ' + src)); img.src = src;
      })));
      await document.fonts.ready;
    });
    const args = ['-hide_banner', '-loglevel', 'error', '-y', '-f', 'image2pipe', '-vcodec', 'png', '-framerate', String(fps), '-i', 'pipe:0'];
    if (process.env.VIDEO_AUDIO) args.push('-i', path.resolve(process.env.VIDEO_AUDIO));
    args.push('-c:v', 'libx264', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-movflags', '+faststart');
    if (process.env.VIDEO_AUDIO) args.push('-c:a', 'aac', '-shortest');
    else args.push('-an');
    args.push(output);
    encoder = spawn(process.env.FFMPEG_PATH || 'ffmpeg', args, { stdio: ['pipe', 'inherit', 'inherit'] });
    let encoderError;
    encoder.on('error', error => { encoderError = error; });
    encoder.stdin.on('error', error => { encoderError = error; });
    const finished = new Promise((resolve, reject) => {
      encoder.on('error', reject);
      encoder.on('close', code => code === 0 ? resolve() : reject(new Error(`ffmpeg exited with ${code}`)));
    });
    // Prevent an early encoder error becoming an unhandled rejection while frames are produced.
    finished.catch(() => {});
    const frames = Math.ceil(duration * fps);
    for (let i = 0; i < frames; i++) {
      if (encoderError) throw encoderError;
      if (encoder.exitCode !== null) throw new Error(`ffmpeg exited early: ${encoder.exitCode}`);
      await page.evaluate((time, step) => window.renderVideoFrame(time, step), i / fps, i === 0 ? 0 : 1 / fps);
      const png = await page.screenshot({ type: 'png' });
      if (!encoder.stdin.write(png)) await Promise.race([once(encoder.stdin, 'drain'), finished.then(() => { throw new Error('ffmpeg closed early'); })]);
      if (i % (fps * 5) === 0) console.log(`Rendered ${i}/${frames} frames`);
    }
    encoder.stdin.end();
    await finished;
    console.log(`Video saved: ${output}`);
  } finally {
    if (encoder && encoder.exitCode === null && !encoder.killed) encoder.kill();
    if (browser) await browser.close();
    server.close();
  }
}
run().catch(error => {
  console.error(error);
  // GitHub annotations remain accessible even when the detailed logs cannot be downloaded.
  if (process.env.GITHUB_ACTIONS) console.error('::error::' + String(error.message).replace(/%/g, '%25').replace(/\r/g, '%0D').replace(/\n/g, '%0A'));
  process.exitCode = 1;
});
