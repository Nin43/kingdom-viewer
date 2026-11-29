/* Отдельный слой ролика; обычный сайт остаётся без изменений. */
(function () {
  'use strict';
  if (new URLSearchParams(location.search).get('video') !== '1') return;
  document.body.classList.add('video-mode');
  var overlay = document.createElement('div');
  overlay.id = 'video-overlay';
  overlay.innerHTML = '<div class="video-brand">КОРОЛЕВСТВО НИН</div><div class="video-counter">ПОДПИСЧИКОВ <b></b></div><div class="video-preview">ВИЗУАЛИЗАЦИЯ БУДУЩЕГО</div><div class="video-title"></div><div class="video-subtitle"></div>';
  document.body.appendChild(overlay);
  var counter = overlay.querySelector('.video-counter b');
  var preview = overlay.querySelector('.video-preview');
  var title = overlay.querySelector('.video-title');
  var subtitle = overlay.querySelector('.video-subtitle');
  window.updateVideoOverlay = function (shot, count) {
    counter.textContent = count;
    preview.style.display = shot.previewCount === null ? 'none' : 'block';
    title.textContent = shot.title;
    title.style.display = shot.title ? 'block' : 'none';
    subtitle.textContent = shot.subtitle;
  };
})();
