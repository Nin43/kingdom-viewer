/* Сценарий ролика: текущий общий мир, без вымышленных домов. */
(function (root, factory) {
  if (typeof module === 'object' && module.exports) module.exports = factory();
  else root.VideoTimeline = factory();
})(typeof window === 'undefined' ? globalThis : window, function () {
  'use strict';
  var shots = [
    { t: 0, theta: 0.50, phi: 0.92, radius: 51, target: [0, 0, 0] },
    { t: 8, theta: 0.85, phi: 0.93, radius: 39, target: [0, 0, 0] },
    { t: 16, theta: 1.10, phi: 1.10, radius: 11, target: [0, 0.8, 0] },
    { t: 24, theta: 1.72, phi: 1.13, radius: 10, target: [-1.6, 1.1, 2.7] },
    { t: 34, theta: 2.25, phi: 0.92, radius: 23, target: [0, 0.4, 0] },
    { t: 46, theta: 2.80, phi: 0.91, radius: 44, target: [0, 0, 0] },
    { t: 57, theta: 3.30, phi: 0.90, radius: 49, target: [0, 0, 0] }
  ];
  function frame(seconds, count) {
    var t = Math.max(0, Math.min(57, Number(seconds) || 0));
    var i = 0;
    while (i < shots.length - 2 && t > shots[i + 1].t) i++;
    var a = shots[i], b = shots[i + 1], u = (t - a.t) / (b.t - a.t);
    u = u * u * (3 - 2 * u);
    function lerp(x, y) { return x + (y - x) * u; }
    var title = '', subtitle;
    if (t < 8) { title = 'НАШ МИР'; subtitle = 'Мир родился благодаря 1000 подписчикам.'; }
    else if (t < 17) { title = count >= 1010 ? 'ПЕРВАЯ ВЕХА' : 'ПЕРВЫЙ ШАГ'; subtitle = count >= 1010 ? 'На отметке 1010 на острове появился костёр.' : 'На отметке 1010 на острове появится костёр.'; }
    else if (t < 28) { subtitle = 'Нин и Владыка встречают вас в Королевстве.'; }
    else if (t < 39) { title = 'МИР РАСТЁТ'; subtitle = 'Новые подписчики открывают новые вехи.'; }
    else if (t < 49) { subtitle = 'В «Мой мир» можно построить свой остров на этом устройстве.'; }
    else { title = 'ПРОДОЛЖЕНИЕ ВМЕСТЕ'; subtitle = 'Подписывайся на @ooo_NiN и расскажи, каким ты видишь наш мир.'; }
    return { theta: lerp(a.theta, b.theta), phi: lerp(a.phi, b.phi), radius: lerp(a.radius, b.radius),
      target: a.target.map(function (v, j) { return lerp(v, b.target[j]); }), title: title, subtitle: subtitle };
  }
  return { frame: frame, duration: 57 };
});
