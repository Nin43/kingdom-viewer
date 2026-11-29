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
    { t: 22, theta: 1.55, phi: 1.05, radius: 37, target: [0, 0.8, 0] },
    { t: 34, theta: 2.25, phi: 0.92, radius: 40, target: [0, 0.4, 0] },
    { t: 41, theta: 2.55, phi: 1.0, radius: 58, target: [-7, 4, -3] },
    { t: 46, theta: 2.80, phi: 1.0, radius: 58, target: [-7, 4, -3] },
    { t: 52, theta: 3.10, phi: 0.9, radius: 49, target: [0, 0, 0] },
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
    if (t < 8) { title = 'НАШ МИР'; subtitle = 'Нас уже тысяча, и у нас появился свой мир. Вот наш остров!'; }
    else if (t < 17) { title = count >= 1010 ? 'ПЕРВАЯ ВЕХА' : 'ПЕРВЫЙ ШАГ'; subtitle = count >= 1010 ? 'На отметке 1010 на острове появился костёр.' : 'На отметке 1010 на острове появится костёр.'; }
    else if (t < 22) { subtitle = 'Нин и Владыка встречают вас в Королевстве. Дома появятся по списку владельца.'; }
    else if (t < 26) { title = '1050'; subtitle = 'Плюс пятьдесят — вдоль дорог засияют фонари.'; }
    else if (t < 31) { title = '1100'; subtitle = 'На этой вехе появится щит.'; }
    else if (t < 36) { title = '1250'; subtitle = 'Плюс двести пятьдесят — слева потечёт река, и встанет мост.'; }
    else if (t < 41) { title = '1500'; subtitle = 'Плюс пятьсот — вокруг вырастет стена с воротами.'; }
    else if (t < 45) { title = '2000'; subtitle = 'А плюс тысяча — над нами появится целый второй остров!'; }
    else if (t < 49) { title = '2000'; subtitle = 'А трон мне там будет?'; }
    else { title = 'ПРОДОЛЖЕНИЕ ВМЕСТЕ'; subtitle = 'Подписывайся, ставь лайк и расскажи в комментариях о своём доме!'; }
    // Only the video displays a hypothetical future; the real counter stays unchanged.
    var previewCount = t < 22 || t >= 49 ? null : t < 26 ? 1050 : t < 31 ? 1100 : t < 36 ? 1250 : t < 41 ? 1500 : 2000;
    return { theta: lerp(a.theta, b.theta), phi: lerp(a.phi, b.phi), radius: lerp(a.radius, b.radius),
      target: a.target.map(function (v, j) { return lerp(v, b.target[j]); }), title: title, subtitle: subtitle, previewCount: previewCount };
  }
  return { frame: frame, duration: 57 };
});
