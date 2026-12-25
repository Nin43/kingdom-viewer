/* Free AI Studio — генерация без ключей и оплаты.
   Два бесплатных бэкенда:
   1) Pollinations (anonymous legacy endpoint) — быстро, 768px, лимит ~1 кадр / 45 c на IP
   2) AI Horde (anonymous key 0000000000) — 512px, очередь, без логотипа
   Всё выполняется в браузере пользователя. */

const $ = s => document.querySelector(s);
const logEl = $('#log');
const logLines = [];
function log(...parts) {
  const t = new Date().toLocaleTimeString('ru-RU');
  logLines.push(`<b>${t}</b> ${parts.join(' ')}`);
  logEl.innerHTML = logLines.slice(-40).join('<br>');
  logEl.classList.add('show');
  console.log('[studio]', ...parts);
}

const state = { busy: false, made: [], last: null, cooldownUntil: 0, timer: null };

/* ---------- утилиты ---------- */
function sizePair() {
  const [w, h] = $('#size').value.split('x').map(Number);
  return { w, h };
}
function enc(s) { return encodeURIComponent(s.trim()); }
function pollinationsUrl({ prompt, w, h, seed, model }) {
  const u = new URL('https://image.pollinations.ai/prompt/' + enc(prompt));
  u.searchParams.set('width', w);
  u.searchParams.set('height', h);
  u.searchParams.set('seed', seed);
  u.searchParams.set('model', model);
  u.searchParams.set('nologo', 'true');
  return u.href;
}
function setHint(msg, kind = '') {
  const el = $('#hint');
  el.textContent = msg || '';
  el.style.color = kind === 'ok' ? 'var(--ok)' : kind === 'bad' ? 'var(--bad)' : 'var(--warn)';
}
function setSpin(on, text = 'Генерирую…') {
  $('#spin').hidden = !on;
  $('#spinText').textContent = text;
  $('#empty').hidden = on || !!state.last;
}
function setBusy(b) {
  state.busy = b;
  $('#go-p').disabled = b;
  $('#go-h').disabled = b;
}

/* ---------- загрузка картинки в <img> (обход CORS: тег img) ---------- */
function loadImage(url, { timeout = 180000 } = {}) {
  return new Promise((resolve, reject) => {
    const img = new Image();
    const t = setTimeout(() => { img.src = ''; reject(new Error('таймаут загрузки')); }, timeout);
    img.onload = () => { clearTimeout(t); resolve(img); };
    img.onerror = () => { clearTimeout(t); reject(new Error('сервер не отдал картинку')); };
    img.src = url;
  });
}

function showResult(url, info) {
  const img = $('#img');
  img.src = url;
  img.hidden = false;
  $('#empty').hidden = true;
  $('#tools').hidden = false;
  $('#dl').href = url;
  $('#open').href = url;
  $('#meta').innerHTML = info;
  state.last = { url, info };
}

/* ---------- скачивание: blob → fallback на новую вкладку ---------- */
$('#dl').addEventListener('click', async e => {
  const url = state.last?.url;
  if (!url) return;
  e.preventDefault();
  try {
    const r = await fetch(url);
    if (!r.ok) throw new Error('HTTP ' + r.status);
    const b = await r.blob();
    const a = document.createElement('a');
    a.href = URL.createObjectURL(b);
    a.download = `ai_${Date.now()}.${(b.type.split('/')[1] || 'jpg').replace('jpeg', 'jpg')}`;
    a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 5000);
  } catch (err) {
    log('скачивание через fetch не вышло —', err.message, '→ открываю в новой вкладке');
    window.open(url, '_blank', 'noopener');
  }
});

/* ---------- Pollinations ---------- */
const POLL_COOLDOWN = 45000;

function cooldownLeft() { return Math.max(0, state.cooldownUntil - Date.now()); }

async function generatePollinations() {
  const prompt = $('#prompt').value.trim();
  if (!prompt) { setHint('Сначала напиши промпт.'); return; }
  if (state.busy) return;
  const left = cooldownLeft();
  if (left > 0) { setHint(`Лимит Pollinations: подожди ещё ${Math.ceil(left / 1000)} с.`); return; }

  const { w, h } = sizePair();
  const seed = Number($('#seed').value) || 7;
  const url = pollinationsUrl({ prompt, w, h, seed, model: $('#model').value });

  setBusy(true); setSpin(true, 'Pollinations рисует…'); setHint('Запрос ушёл на image.pollinations.ai…');
  const t0 = performance.now();
  try {
    await loadImage(url);
    const dt = ((performance.now() - t0) / 1000).toFixed(1);
    showResult(url, `<b>Pollinations</b> · ${w}×${h} · seed ${seed} · ${dt} с<br>${prompt}`);
    pushHistory({ url, prompt, seed, provider: 'Pollinations', w, h });
    state.cooldownUntil = Date.now() + POLL_COOLDOWN;
    tickCooldown();
    setHint(`Готово за ${dt} с. Следующий кадр через 45 с (лимит бесплатного доступа).`, 'ok');
    log('pollinations ok', dt + 's', w + 'x' + h, 'seed', seed);
  } catch (err) {
    setHint('Pollinations не отдал картинку. Чаще всего это лимит 1 кадр / 45 c (ответ 402) или сбой их сервера — попробуй ещё раз чуть позже или переключись на AI Horde.', 'bad');
    log('pollinations fail:', err.message, url.slice(0, 120));
    state.cooldownUntil = Date.now() + 20000;
    tickCooldown();
  } finally {
    setBusy(false); setSpin(false);
  }
}

function tickCooldown() {
  clearInterval(state.timer);
  const btn = $('#go-p');
  const step = () => {
    const left = cooldownLeft();
    if (left <= 0) { clearInterval(state.timer); btn.disabled = state.busy; btn.innerHTML = 'Сгенерировать · Pollinations <span class="k">бесплатно, ~5с</span>'; return; }
    btn.disabled = true;
    btn.innerHTML = `Подожди ${Math.ceil(left / 1000)} с · Pollinations <span class="k">лимит бесплатного доступа</span>`;
  };
  step();
  state.timer = setInterval(step, 500);
}

/* ---------- AI Horde ---------- */
const HORDE = 'https://aihorde.net/api/v2';
const HORDE_HEADERS = {
  'Content-Type': 'application/json',
  apikey: '0000000000',
  'Client-Agent': 'free-ai-studio:1.0:kingdom-viewer'
};

async function generateHorde() {
  const prompt = $('#prompt').value.trim();
  if (!prompt) { setHint('Сначала напиши промпт.'); return; }
  if (state.busy) return;

  let { w, h } = sizePair();
  // анонимный доступ у Horde ограничен ~512-580 px
  const cap = 576;
  if (w > cap || h > cap) {
    const k = Math.min(cap / w, cap / h);
    const nw = Math.round(w * k / 8) * 8, nh = Math.round(h * k / 8) * 8;
    log(`Horde анонимно: ${w}×${h} → ${nw}×${nh}`);
    w = nw; h = nh;
  }
  const seed = Number($('#seed').value) || 7;

  setBusy(true); setSpin(true, 'Встаю в очередь AI Horde…'); setHint('Отправляю задание волонтёрской сети…');
  let id = null;
  try {
    const body = {
      prompt,
      params: {
        width: w, height: h, steps: 26, cfg_scale: 7,
        sampler_name: 'k_euler_a', karras: true, n: 1,
        seed: seed > 0 ? String(seed) : undefined
      },
      nsfw: false, censor_nsfw: true, trusted_workers: false, slow_workers: true,
      r2: false, shared: false
    };
    const neg = $('#neg').value.trim();
    if (neg) body.params.negative_prompt = neg;

    const r = await fetch(`${HORDE}/generate/async`, { method: 'POST', headers: HORDE_HEADERS, body: JSON.stringify(body) });
    const j = await r.json().catch(() => ({}));
    if (!r.ok) throw new Error(j.message || `HTTP ${r.status}`);
    id = j.id;
    if (!id) throw new Error(j.message || 'нет id задания');
    log('horde job', id, w + 'x' + h);

    // опрос
    const started = Date.now();
    let pos = '?';
    while (Date.now() - started < 6 * 60000) {
      await new Promise(res => setTimeout(res, 4000));
      const c = await fetch(`${HORDE}/generate/check/${id}`).then(x => x.json()).catch(() => ({}));
      if (c.faulted) throw new Error('задание отклонено: ' + (c.message || 'faulted'));
      if (c.is_possible === false) throw new Error('нет доступных воркеров под этот запрос');
      if (c.wait_time) pos = Math.round(c.wait_time);
      setSpin(true, `В очереди · осталось ~${pos} с`);
      if (c.done) break;
    }

    const st = await fetch(`${HORDE}/generate/status/${id}`).then(x => x.json());
    if (!st.generations || !st.generations.length) throw new Error(st.message || 'пустой ответ');
    const g = st.generations[0];
    const url = g.img;
    const dt = ((Date.now() - started) / 1000).toFixed(0);
    showResult(url, `<b>AI Horde</b> · ${w}×${h} · ${dt} с в очереди · модель ${g.model || '—'}<br>${prompt}`);
    pushHistory({ url, prompt, seed, provider: 'AI Horde', w, h });
    setHint(`Готово за ${dt} с. Без логотипа и без лимита 45 с — можно запускать следующий.`, 'ok');
    log('horde ok', dt + 's', g.model);
  } catch (err) {
    setHint('AI Horde не справился: ' + err.message + '. Очередь бывает перегружена — попробуй через минуту или сгенерируй через Pollinations.', 'bad');
    log('horde fail:', err.message);
  } finally {
    if (id) fetch(`${HORDE}/generate/status/${id}`, { method: 'DELETE' }).catch(() => {});
    setBusy(false); setSpin(false);
  }
}

/* ---------- история ---------- */
const HKEY = 'freeai.history.v1';
function loadHistory() {
  try { state.made = JSON.parse(localStorage.getItem(HKEY) || '[]'); } catch { state.made = []; }
  renderHistory();
}
function pushHistory(item) {
  state.made.unshift({ ...item, ts: Date.now() });
  state.made = state.made.slice(0, 36);
  try { localStorage.setItem(HKEY, JSON.stringify(state.made)); } catch { /* переполнение — не критично */ }
  renderHistory();
}
function renderHistory() {
  const g = $('#grid');
  $('#hcount').textContent = state.made.length ? `· ${state.made.length}` : '';
  g.innerHTML = '';
  state.made.forEach(it => {
    const f = document.createElement('figure');
    const im = document.createElement('img');
    im.loading = 'lazy'; im.src = it.url; im.alt = it.prompt;
    const cap = document.createElement('figcaption');
    cap.textContent = `${it.provider} · ${it.w}×${it.h}`;
    f.append(im, cap);
    f.title = it.prompt;
    f.addEventListener('click', () => {
      showResult(it.url, `<b>${it.provider}</b> · ${it.w}×${it.h} · seed ${it.seed}<br>${it.prompt}`);
      $('#prompt').value = it.prompt;
      setHint('Загружено из истории.', 'ok');
    });
    g.appendChild(f);
  });
}

/* ---------- самотест провайдеров ---------- */
function chip(name) { return document.querySelector(`.chip[data-p="${name}"]`); }
function setChip(name, status, text) {
  const c = chip(name);
  c.classList.remove('ok', 'bad', 'warn');
  if (status) c.classList.add(status);
  c.querySelector('em').textContent = text;
}

async function testPollinations() {
  setChip('pollinations', '', 'проверяю…');
  const t0 = performance.now();
  const u = `https://image.pollinations.ai/prompt/test?width=64&height=64&seed=${Date.now() % 100000}&nologo=true`;
  try {
    await loadImage(u, { timeout: 30000 });
    setChip('pollinations', 'ok', `жив · ${((performance.now() - t0) / 1000).toFixed(1)} с`);
    log('test pollinations ok');
  } catch (e) {
    setChip('pollinations', 'warn', 'не ответил (лимит 45 с?)');
    log('test pollinations fail', e.message);
  }
}

async function testHorde() {
  setChip('horde', '', 'проверяю…');
  const t0 = performance.now();
  try {
    const r = await fetch(`${HORDE}/status/heartbeat`, { headers: { 'Client-Agent': HORDE_HEADERS['Client-Agent'] } });
    const j = await r.json();
    const ok = r.ok;
    setChip('horde', ok ? 'ok' : 'warn', ok ? `жив · ${((performance.now() - t0)).toFixed(0)} мс` : 'отвечает с ошибкой');
    if (j && j.message) log('horde heartbeat', j.message);
  } catch (e) {
    setChip('horde', 'bad', 'нет связи из браузера');
    log('test horde fail', e.message);
  }
}

async function testAll() {
  logEl.classList.add('show');
  setHint('Тестирую бесплатных провайдеров из твоего браузера…');
  await Promise.all([testPollinations(), testHorde()]);
  const okP = chip('pollinations').classList.contains('ok');
  const okH = chip('horde').classList.contains('ok');
  setHint(
    okP && okH ? 'Оба бесплатных провайдера доступны.' :
    okP ? 'Работает Pollinations; AI Horde сейчас недоступен.' :
    okH ? 'Работает AI Horde; у Pollinations лимит или сбой.' :
          'Оба молчат — проверь блокировщики рекламы/VPN, они часто режут эти домены.',
    okP || okH ? 'ok' : 'bad'
  );
}

/* ---------- события ---------- */
$('#go-p').addEventListener('click', generatePollinations);
$('#go-h').addEventListener('click', generateHorde);
$('#test').addEventListener('click', testAll);
$('#dice').addEventListener('click', () => { $('#seed').value = Math.floor(Math.random() * 999999); });
$('#again').addEventListener('click', () => {
  $('#seed').value = Math.floor(Math.random() * 999999);
  if ((state.last?.info || '').includes('Horde')) generateHorde(); else generatePollinations();
});
$('#clear').addEventListener('click', () => {
  if (!confirm('Очистить историю?')) return;
  state.made = [];
  localStorage.removeItem(HKEY);
  renderHistory();
});
$('#prompt').addEventListener('keydown', e => {
  if ((e.ctrlKey || e.metaKey) && e.key === 'Enter') generatePollinations();
});

/* старт */
loadHistory();
if (cooldownLeft() > 0) tickCooldown();
setTimeout(testAll, 700);
