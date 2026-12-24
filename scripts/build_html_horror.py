# -*- coding: utf-8 -*-
"""build_html_horror.py — самодостаточный HTML-плеер: сцена + «С начала» + «Экспорт видео»."""
scene_js = open("scripts/horror_scene.js", encoding="utf-8").read()

html = """<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Не открывай дверь — 2D хоррор, 90 секунд</title>
<style>
*{margin:0;padding:0;box-sizing:border-box}
body{background:#000;display:flex;flex-direction:column;align-items:center;justify-content:center;min-height:100vh;font-family:Arial;color:#e1e4eb}
canvas{height:88vh;max-width:100vw;object-fit:contain;border-radius:8px}
.panel{display:flex;gap:12px;padding:14px;flex-wrap:wrap;justify-content:center}
button{background:#1c2941;color:#ffd75a;border:2px solid #f0a020;border-radius:10px;padding:12px 22px;font-size:17px;font-weight:bold;cursor:pointer}
button:hover{background:#2a3a5c}
button.rec{background:#5c1c1c;border-color:#b74343;color:#ffb0b0}
#status{font-size:14px;color:#8fa3c5;padding-bottom:10px}
</style>
</head>
<body>
<canvas id="film" width="1080" height="1920"></canvas>
<div class="panel">
  <button id="replay">▶ С начала</button>
  <button id="export">⬇ Экспорт видео (webm)</button>
  <button id="exportmp4" style="display:none"></button>
</div>
<div id="status"></div>
<script>
__SCENE_JS__
</script>
<script>
const c = document.getElementById('film');
const g = c.getContext('2d');
const statusEl = document.getElementById('status');
let start = performance.now();
let raf = null;
let playing = true;

function loop(now) {
  const t = (now - start) / 1000;
  HORROR_SCENE.frame(g, Math.min(t, HORROR_SCENE.DUR));
  if (t < HORROR_SCENE.DUR) raf = requestAnimationFrame(loop);
  else { playing = false; statusEl.textContent = 'Фильм закончен. Нажми «С начала».'; }
}
function playFromStart() {
  if (raf) cancelAnimationFrame(raf);
  start = performance.now(); playing = true;
  statusEl.textContent = '';
  raf = requestAnimationFrame(loop);
}
document.getElementById('replay').onclick = playFromStart;

// экспорт: запись canvas-потока через MediaRecorder
let recorder = null, chunks = [];
document.getElementById('export').onclick = function () {
  const btn = this;
  if (recorder && recorder.state === 'recording') { recorder.stop(); return; }
  if (!c.captureStream || typeof MediaRecorder === 'undefined') {
    statusEl.textContent = 'Экспорт не поддерживается этим браузером.'; return;
  }
  chunks = [];
  const stream = c.captureStream(30);
  let mime = 'video/webm;codecs=vp9';
  if (!MediaRecorder.isTypeSupported(mime)) mime = 'video/webm';
  recorder = new MediaRecorder(stream, { mimeType: mime, videoBitsPerSecond: 8000000 });
  recorder.ondataavailable = e => { if (e.data.size) chunks.push(e.data); };
  recorder.onstop = () => {
    const blob = new Blob(chunks, { type: 'video/webm' });
    const a = document.createElement('a');
    a.href = URL.createObjectURL(blob);
    a.download = 'ne_otkryvay_dver_90s.webm';
    a.click();
    btn.textContent = '⬇ Экспорт видео (webm)';
    btn.classList.remove('rec');
    statusEl.textContent = 'Видео сохранено.';
    playing = true;
  };
  btn.textContent = '⏹ Остановить запись';
  btn.classList.add('rec');
  statusEl.textContent = 'Идёт запись 90 секунд… не закрывай вкладку.';
  if (raf) cancelAnimationFrame(raf);
  start = performance.now(); playing = true;
  raf = requestAnimationFrame(loop);
  recorder.start(1000);
  setTimeout(() => { if (recorder && recorder.state === 'recording') recorder.stop(); }, 91000);
};
playFromStart();
</script>
</body>
</html>"""

html = html.replace("__SCENE_JS__", scene_js)
open("work/horror/horror_film.html", "w", encoding="utf-8").write(html)
print("horror_film.html ok", len(html), "bytes")
