/* Картинки бесплатно — одна кнопка, два бесплатных сервиса, ноль ключей.
   Сервис 1: Pollinations (анонимный старый endpoint) — быстро, ≤768px, логотип, лимит ~1 кадр/45с
   Сервис 2: AI Horde (анонимный ключ 0000000000) — 512px, очередь, без логотипа
   Всё выполняется в браузере пользователя. */

const $ = s => document.querySelector(s);
const logEl = $('#log');
const logLines = [];
function log(...parts) {
  const t = new Date().toLocaleTimeString('ru-RU');
  logLines.push(`<b>${t}</b> ${parts.join(' ')}`);
  logEl.innerHTML = logLines.slice(-30).join('<br>');
  logEl.classList.add('show');
  console.log('[pic]', ...parts);
}

const state = { busy: false, last: null, made: [], cooldownUntil: 0, timer: null };

/* ---------- мелочи ---------- */
const sizePair = () => { const [w, h] = $('#size').value.split('x').map(Number); return { w, h }; };
const enc = s => encodeURIComponent(s.trim());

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
  el.textContent = msg;
  el.style.color = kind === 'ok' ? 'var(--ok)' : kind === 'bad' ? 'var(--bad)' : 'var(--warn)';
}
function setSpin(on, text = 'Рисую…') {
  $('#spin').hidden = !on;
  $('#spinText').textContent = text;
  if (on) $('#empty').hidden = true;
  else if (!state.last) $('#empty').hidden = false;
}
function setBusy(b) {
  state.busy = b;
  ['#go', '#go-p', '#go-h'].forEach(s => { const el = $(s); if (el) el.disabled = b; });
  if (!b && cooldownLeft() > 0) tickCooldown(); else if (!b) $('#go').textContent = 'Сгенерировать картинку';
}
function loadImage(url, { timeout = 180000 } = {}) {
  return new Promise((resolve, reject) => {
    const img = new Image();
    const t = setTimeout(() => { img.src = ''; reject(new Error('слишком долго')); }, timeout);
    img.onload = () => { clearTimeout(t); resolve(img); };
    img.onerror = () => { clearTimeout(t); reject(new Error('сервис не отдал картинку')); };
    img.src = url;
  });
}
function showResult(url, info) {
  const img = $('#img');
  img.src = url; img.hidden = false;
  $('#empty').hidden = true;
  $('#tools').hidden = false;
  $('#dl').href = url; $('#open').href = url;
  $('#meta').innerHTML = info;
  state.last = { url, info };
}
const cooldownLeft = () => Math.max(0, state.cooldownUntil - Date.now());

/* ---------- сервис 1: Pollinations ---------- */
const POLL_COOLDOWN = 45000;

async function generatePollinations({ silent = false } = {}) {
  const prompt = $('#prompt').value.trim();
  if (!prompt) { setHint('Сначала напиши, что нарисовать.'); return false; }
  const left = cooldownLeft();
  if (left > 0) {
    if (!silent) setHint(`Сервис 1 притормаживает: следующая картинка через ${Math.ceil(left / 1000)} с.`);
    return false;
  }

  const { w, h } = sizePair();
  const seed = Number($('#seed').value) || 7;
  const url = pollinationsUrl({ prompt, w, h, seed, model: $('#model').value });

  setBusy(true); setSpin(true, 'Рисую (сервис 1)…');
  if (!silent) setHint('Отправил запрос. Обычно 5–20 секунд…');
  const t0 = performance.now();
  try {
    await loadImage(url);
    const dt = ((performance.now() - t0) / 1000).toFixed(0);
    showResult(url, `<b>Готово</b> · ${w}×${h} · ${dt} с<br><span class="mtxt">${prompt}</span>`);
    pushHistory({ url, prompt, seed, provider: 'Сервис 1', w, h });
    state.cooldownUntil = Date.now() + POLL_COOLDOWN;
    setHint(`Готово за ${dt} с. Следующую можно через 45 с — так работает бесплатный лимит.`, 'ok');
    log('сервис 1 ок', dt + 'с', w + '×' + h);
    return true;
  } catch (err) {
    log('сервис 1 не смог:', err.message);
    state.cooldownUntil = Date.now() + 15000;
    if (!silent) setHint('Сервис 1 сейчас занят. Переключаюсь на сервис 2…');
    return false;
  } finally {
    setSpin(false);
    setBusy(false);
  }
}

/* ---------- сервис 2: AI Horde ---------- */
const HORDE = 'https://aihorde.net/api/v2';
const HA = { 'Content-Type': 'application/json', apikey: '0000000000', 'Client-Agent': 'free-pic:1.0' };

async function generateHorde({ silent = false } = {}) {
  const prompt = $('#prompt').value.trim();
  if (!prompt) { setHint('Сначала напиши, что нарисовать.'); return false; }

  let { w, h } = sizePair();
  const cap = 576;
  if (w > cap || h > cap) {
    const k = Math.min(cap / w, cap / h);
    w = Math.round(w * k / 8) * 8;
    h = Math.round(h * k / 8) * 8;
  }
  const seed = Number($('#seed').value) || 7;

  setBusy(true); setSpin(true, 'Встаю в очередь (сервис 2)…');
  if (!silent) setHint('Сервис 2 — сеть волонтёров. Обычно 30–120 секунд, надо подождать.');
  let id = null;
  try {
    const body = {
      prompt,
      params: { width: w, height: h, steps: 26, cfg_scale: 7, sampler_name: 'k_euler_a', karras: true, n: 1 },
      nsfw: false, censor_nsfw: true, trusted_workers: false, slow_workers: true, r2: false, shared: false
    };
    const neg = $('#neg').value.trim();
    if (neg) body.params.negative_prompt = neg;
    if (seed > 0) body.params.seed = String(seed);

    const r = await fetch(`${HORDE}/generate/async`, { method: 'POST', headers: HA, body: JSON.stringify(body) });
    const j = await r.json().catch(() => ({}));
    if (!r.ok || !j.id) throw new Error(j.message || ('HTTP ' + r.status));
    id = j.id;
    log('сервис 2: задание', id);

    const started = Date.now();
    while (Date.now() - started < 7 * 60000) {
      await new Promise(res => setTimeout(res, 4000));
      const c = await fetch(`${HORDE}/generate/check/${id}`).then(x => x.json()).catch(() => ({}));
      if (c.faulted) throw new Error(c.message || 'задание отклонено');
      if (c.is_possible === false) throw new Error('нет свободных видеокарт под этот запрос');
      if (c.done) break;
      const wait = c.wait_time ? Math.round(c.wait_time) : null;
      setSpin(true, wait ? `В очереди, осталось ~${wait} с` : 'В очереди…');
    }

    const st = await fetch(`${HORDE}/generate/status/${id}`).then(x => x.json());
    const g = st.generations && st.generations[0];
    if (!g) throw new Error(st.message || 'пустой ответ');
    const dt = ((Date.now() - started) / 1000).toFixed(0);
    showResult(g.img, `<b>Готово</b> · ${w}×${h} · ждал ${dt} с · без логотипа<br><span class="mtxt">${prompt}</span>`);
    pushHistory({ url: g.img, prompt, seed, provider: 'Сервис 2', w, h });
    setHint(`Готово за ${dt} с. У сервиса 2 нет паузы в 45 секунд — можно сразу ещё.`, 'ok');
    log('сервис 2 ок', dt + 'с', g.model || '');
    return true;
  } catch (err) {
    log('сервис 2 не смог:', err.message);
    if (!silent) setHint('Сервис 2 тоже не ответил: ' + err.message + '. Попробуй через минуту.', 'bad');
    return false;
  } finally {
    if (id) fetch(`${HORDE}/generate/status/${id}`, { method: 'DELETE' }).catch(() => {});
    setSpin(false);
    setBusy(false);
  }
}

/* ---------- главная кнопка: сам выбирает сервис ---------- */
async function generateAuto() {
  if (state.busy) return;
  const prompt = $('#prompt').value.trim();
  if (!prompt) { setHint('Сначала напиши, что нарисовать.'); $('#prompt').focus(); return; }

  if (cooldownLeft() <= 0) {
    const ok = await generatePollinations({ silent: true });
    if (ok) return;
    setHint('Сервис 1 не ответил — пробую сервис 2, он медленнее…');
  } else {
    setHint('Сервис 1 на паузе (лимит 45 с) — рисую через сервис 2…');
  }
  const ok2 = await generateHorde({ silent: true });
  if (!ok2) setHint('Оба сервиса сейчас не ответили. Подожди минуту и нажми ещё раз — или проверь, не блокирует ли их VPN/блокировщик рекламы.', 'bad');
}

function tickCooldown() {
  clearInterval(state.timer);
  const btn = $('#go');
  const step = () => {
    const left = cooldownLeft();
    if (left <= 0) {
      clearInterval(state.timer);
      btn.disabled = state.busy;
      btn.textContent = 'Сгенерировать картинку';
      return;
    }
    btn.disabled = true;
    btn.textContent = `Подожди ${Math.ceil(left / 1000)} с (лимит сервиса 1)`;
  };
  step();
  state.timer = setInterval(step, 500);
}

/* ---------- история ---------- */
const HKEY = 'freeai.history.v2';
function loadHistory() {
  try { state.made = JSON.parse(localStorage.getItem(HKEY) || '[]'); } catch { state.made = []; }
  renderHistory();
}
function pushHistory(item) {
  state.made.unshift({ ...item, ts: Date.now() });
  state.made = state.made.slice(0, 36);
  try { localStorage.setItem(HKEY, JSON.stringify(state.made)); } catch {}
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
      showResult(it.url, `<b>${it.provider}</b> · ${it.w}×${it.h}<br><span class="mtxt">${it.prompt}</span>`);
      $('#prompt').value = it.prompt;
      setHint('Загрузил из истории.', 'ok');
    });
    g.appendChild(f);
  });
}

/* ---------- проверка сервисов ---------- */
const chip = n => document.querySelector(`.chip[data-p="${n}"]`);
function setChip(n, status, text) {
  const c = chip(n);
  c.classList.remove('ok', 'bad', 'warn');
  if (status) c.classList.add(status);
  c.querySelector('em').textContent = text;
}
async function testPollinations() {
  setChip('pollinations', '', 'проверяю…');
  const t0 = performance.now();
  try {
    await loadImage(`https://image.pollinations.ai/prompt/test?width=64&height=64&seed=${Date.now() % 99999}&nologo=true`, { timeout: 30000 });
    setChip('pollinations', 'ok', `работает · ${((performance.now() - t0) / 1000).toFixed(1)} с`);
  } catch {
    setChip('pollinations', 'warn', 'молчит (возможно лимит)');
  }
}
async function testHorde() {
  setChip('horde', '', 'проверяю…');
  const t0 = performance.now();
  try {
    const r = await fetch(`${HORDE}/status/heartbeat`, { headers: { 'Client-Agent': HA['Client-Agent'] } });
    if (!r.ok) throw new Error('HTTP ' + r.status);
    await r.json();
    setChip('horde', 'ok', `работает · ${Math.round(performance.now() - t0)} мс`);
  } catch {
    setChip('horde', 'bad', 'нет связи');
  }
}
async function testAll() {
  setHint('Проверяю сервисы…');
  await Promise.all([testPollinations(), testHorde()]);
  const a = chip('pollinations').classList.contains('ok');
  const b = chip('horde').classList.contains('ok');
  setHint(
    a && b ? 'Оба сервиса работают — можно рисовать.'
    : a ? 'Первый работает, второй молчит. Кнопка всё равно справится.'
    : b ? 'Второй работает, первый на паузе. Кнопка всё равно справится.'
    : 'Ни один не ответил. Обычно это VPN, блокировщик рекламы или фильтр в сети.',
    a || b ? 'ok' : 'bad'
  );
}

/* ---------- события ---------- */
$('#go').addEventListener('click', generateAuto);
$('#go-p').addEventListener('click', () => generatePollinations());
$('#go-h').addEventListener('click', () => generateHorde());
$('#test').addEventListener('click', testAll);
$('#dice').addEventListener('click', () => { $('#seed').value = Math.floor(Math.random() * 999999); });
$('#again').addEventListener('click', () => { $('#seed').value = Math.floor(Math.random() * 999999); generateAuto(); });
$('#clear').addEventListener('click', () => {
  if (!confirm('Очистить историю?')) return;
  state.made = []; localStorage.removeItem(HKEY); renderHistory();
});
$('#prompt').addEventListener('keydown', e => {
  if ((e.ctrlKey || e.metaKey) && e.key === 'Enter') generateAuto();
});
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
    a.download = `kartinka_${Date.now()}.${(b.type.split('/')[1] || 'jpg').replace('jpeg', 'jpg')}`;
    a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 5000);
  } catch {
    window.open(url, '_blank', 'noopener');
  }
});

/* старт */
loadHistory();
if (cooldownLeft() > 0) tickCooldown();
setTimeout(testAll, 600);
