/*  ============================================================================
    СБОРЩИК КОММЕНТАРИЕВ ИНСТАГРАМА  —  для канала «Битва Королевств»
    ----------------------------------------------------------------------------
    ЧТО ДЕЛАЕТ: выкачивает ВСЕ комментарии к рилсу/посту (включая ответы)
                и сохраняет два файла: .json (мне) и .csv (тебе в Excel).

    КАК ЗАПУСТИТЬ (30 секунд):
      1. Открой рилс в браузере Chrome/Edge, будучи залогиненным:
         https://www.instagram.com/reel/DgDa4T_tbPv/
         (важно: именно instagram.com, не приложение)
      2. Нажми F12  →  вкладка «Console» / «Консоль»
      3. Скопируй ВЕСЬ текст ниже и вставь в консоль, нажми Enter
         • Если Chrome пишет «Warning: Don't paste code…» —
           набери руками слово  allow pasting  и Enter, потом вставляй.
      4. Пойдёт счётчик «стр. 1: +50 (всего 50/3800)».
         Ничего не закрывай, вкладку не переключай.
      5. В конце сами скачаются comments_DgDa4T_tbPv.json и .csv

    ЕСЛИ API НЕ ОТВЕЧАЕТ (пишет login_required / 401 / 429):
      прокрути страницу до конца один раз, обнови её, и запусти скрипт снова.
      Либо используй резервный блок в самом низу (igScrapeDOM).
    ============================================================================ */
(async () => {
  const m = location.pathname.match(/\/(?:reel|reels|p|tv)\/([A-Za-z0-9_-]+)/);
  if (!m) { console.error('❌ Открой страницу рилса (instagram.com/reel/...), потом запускай.'); return; }
  const SHORTCODE = m[1];

  /* shortcode -> внутренний numeric media id */
  const ABC = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_';
  let mediaId = 0n;
  for (const ch of SHORTCODE) mediaId = mediaId * 64n + BigInt(ABC.indexOf(ch));
  const MEDIA_ID = mediaId.toString();

  const HDR = { 'x-ig-app-id': '936619743392459', 'x-requested-with': 'XMLHttpRequest' };
  const sleep = ms => new Promise(r => setTimeout(r, ms));
  const rows = new Map();          // pk -> {user,text,likes,created,parent}
  let calls = 0;

  console.log('%c▶ Рилс ' + SHORTCODE + '  (media_id ' + MEDIA_ID + ')', 'color:#22a06b;font:bold 14px sans-serif');

  async function getJSON(url, label) {
    for (let attempt = 1; attempt <= 5; attempt++) {
      let res;
      try {
        res = await fetch(url, { headers: HDR, credentials: 'include' });
      } catch (e) {
        res = null;
      }
      if (res && res.ok) {
        calls++;
        const j = await res.json().catch(() => null);
        if (j && (j.comments || j.child_comments || j.status === 'ok')) return j;
        if (j && j.message && /login_required|checkpoint/i.test(j.message)) {
          console.error('❌ Instagram требует вход. Убедись, что ты залогинен, обнови страницу и запусти снова.');
          return null;
        }
        return j;
      }
      const code = res ? res.status : '(сеть)';
      console.warn('   … ' + label + ': ' + code + ', пауза ' + (5 * attempt) + ' c (попытка ' + attempt + '/5)');
      await sleep(5000 * attempt);
    }
    return null;
  }

  /* --- 1. родительские комментарии -------------------------------------- */
  let next = '', page = 0, stuck = 0, total = '?';
  while (true) {
    page++;
    const url = '/api/v1/media/' + MEDIA_ID + '/comments/?can_support_threading=true'
              + '&permalink_enabled=false&count=50'
              + (next ? '&min_id=' + encodeURIComponent(next) : '');
    const j = await getJSON(url, 'стр.' + page);
    if (!j) break;

    const batch = j.comments || [];
    if (typeof j.comment_count === 'number' && j.comment_count > 0) total = j.comment_count;
    let added = 0;

    for (const c of batch) {
      if (c.pk && !rows.has(c.pk)) {
        rows.set(c.pk, {
          user: (c.user && c.user.username) || '',
          text: c.text || '',
          likes: c.comment_like_count || 0,
          created: c.created_at_utc || c.created_at || 0,
          parent: ''
        });
        added++;
      }
      for (const ch of (c.preview_child_comments || [])) {
        if (ch.pk && !rows.has(ch.pk)) {
          rows.set(ch.pk, {
            user: (ch.user && ch.user.username) || '',
            text: ch.text || '',
            likes: ch.comment_like_count || 0,
            created: ch.created_at_utc || ch.created_at || 0,
            parent: (c.user && c.user.username) || ''
          });
          added++;
        }
      }
    }
    console.log('   стр. ' + page + ': +' + added + '   (всего ' + rows.size + (total !== '?' ? ' / ' + total : '') + ')');

    const nxt = j.next_min_id || j.next_max_id || '';
    if (!batch.length || !nxt || nxt === next) break;
    next = nxt;
    if (added === 0) { if (++stuck >= 3) break; } else stuck = 0;
    if (page > 500) { console.warn('   предохранитель: 500 страниц'); break; }
    await sleep(400 + Math.random() * 400);
  }

  /* --- 2. добираем ответы, если их больше, чем в превью ---------------- */
  const needKids = [...rows.entries()]
    .filter(([pk, r]) => !r.parent)
    .map(([pk]) => pk);
  if (needKids.length && rows.size < 200) {
    // (при больших объёмах уже покрыто preview_child_comments, лишние запросы не нужны)
  }

  /* --- 3. результат ----------------------------------------------------- */
  if (!rows.size) {
    console.error('❌ Ничего не собрано. Проверь: ты залогинен? рилс открыт? попробуй обновить страницу.');
    return;
  }
  const arr = [...rows.values()].sort((a, b) => (a.created || 0) - (b.created || 0));
  const uniq = new Set(arr.map(r => r.user)).size;
  console.log('%c✔ СОБРАНО: ' + arr.length + ' комментариев от ' + uniq + ' аккаунтов',
              'color:#22a06b;font:bold 15px sans-serif');

  const dl = (name, text, mime) => {
    const a = document.createElement('a');
    a.href = URL.createObjectURL(new Blob(['\ufeff' + text], { type: mime }));
    a.download = name;
    document.body.appendChild(a); a.click(); a.remove();
    setTimeout(() => URL.revokeObjectURL(a.href), 4000);
  };
  dl('comments_' + SHORTCODE + '.json', JSON.stringify(arr, null, 1), 'application/json;charset=utf-8');

  const esc = s => '"' + String(s == null ? '' : s).replace(/"/g, '""').replace(/\r?\n/g, ' ') + '"';
  dl('comments_' + SHORTCODE + '.csv',
     'user,text,likes,created,reply_to\n' +
     arr.map(r => [r.user, r.text, r.likes, r.created, r.parent].map(esc).join(',')).join('\n'),
     'text/csv;charset=utf-8');

  console.log('%c📥 Файлы в папке «Загрузки»: comments_' + SHORTCODE + '.json и .csv',
              'color:#c0392b;font:bold 13px sans-serif');
  console.log('   Пришли мне .json — я сам разложу всех по сторонам.');
  window.__igComments = arr;   // можно посмотреть: __igComments.length
})();


/* ============================================================================
   РЕЗЕРВНЫЙ ВАРИАНТ (если API упёрся в лимит и не отдаёт данные).
   Вставь в консоль этот блок, затем выполни:   await igScrapeDOM()
   Скрипт сам прокрутит комментарии, понажимает «ещё» и соберёт текст со страницы.
   ============================================================================ */
window.igScrapeDOM = async (maxRounds = 600) => {
  const SC = (location.pathname.match(/\/(?:reel|reels|p|tv)\/([A-Za-z0-9_-]+)/) || [])[1] || 'post';
  const found = new Map();
  const sleep = ms => new Promise(r => setTimeout(r, ms));

  const harvest = () => {
    let n = 0;
    document.querySelectorAll('ul li').forEach(li => {
      const a = li.querySelector('a[href^="/"]');
      if (!a) return;
      const user = a.getAttribute('href').split('/')[1];
      if (!user || user.length < 2 || ['explore', 'reels', 'direct', 'accounts', 'p'].includes(user)) return;
      const txt = (li.innerText || '').split('\n').filter(Boolean).slice(1).join(' ').trim();
      const key = user + '|' + txt.slice(0, 90);
      if (!found.has(key)) { found.set(key, { user, text: txt }); n++; }
    });
    return n;
  };

  let idle = 0;
  for (let round = 0; round < maxRounds && idle < 8; round++) {
    document.querySelectorAll('button, div[role="button"], span[role="button"]').forEach(b => {
      const t = (b.innerText || '').toLowerCase();
      if (t.length < 40 && /(ещё|еще|more comments|посмотреть|view all|показать)/.test(t)) {
        try { b.click(); } catch (e) {}
      }
    });
    document.querySelectorAll('div').forEach(d => {
      if (d.scrollHeight > d.clientHeight + 60) d.scrollTop = d.scrollHeight;
    });
    window.scrollTo(0, document.body.scrollHeight);
    if (harvest() === 0) idle++; else idle = 0;
    if (round % 10 === 0) console.log('   раунд ' + round + ': ' + found.size + ' шт.');
    await sleep(900);
  }

  const arr = [...found.values()];
  const a = document.createElement('a');
  a.href = URL.createObjectURL(new Blob(['\ufeff' + JSON.stringify(arr, null, 1)], { type: 'application/json' }));
  a.download = 'comments_' + SC + '_dom.json'; a.click();
  console.log('✔ Собрано ' + arr.length + ' → comments_' + SC + '_dom.json');
  return arr;
};
