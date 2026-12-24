# Мои навыки 2D-код-видео (апгрейд 2026-12-24)

Что установлено и проверено в песочнице (рецепт восстановления после сброса — ниже).
Это мой арсенал, чтобы делать 2D-видео кодом лучше и красивее.

## Главный апгрейд: Skia-рендер (Node) — качество ×2 к PIL
Системных libGL/libEGL в песочнице НЕТ (apt заблокирован), поэтому skia-python/pycairo/manim не работают.
Обход: npm-пакеты со встроенным Skia — работают из коробки, чистый CPU:

- **`tools2d/node_modules/@napi-rs/canvas`** — Canvas 2D API (Skia): настоящее сглаживание,
  радиальные/линейные градиенты, `filter='blur(...)'`, `shadowBlur/shadowColor`, `Path2D`,
  `roundRect`, текст с регистрацией TTF (`GlobalFonts.registerFromPath(buf, name)`).
  Пример: `scripts/skia_mannequin.js` — движок манекенов (маски-смайлы, капсульные тела,
  позы stand/walk/type/sit/reach/hold/lift, свечение, мягкие тени). Демо: `node scripts/skia_mannequin.js out.png`.
- **`tools2d/node_modules/skia-canvas`** — альтернативный Skia-Canvas (тоже работает, `Canvas#toBuffer('png')`).

Правило: ВСЮ рисованную 2D-анимацию персонажей делать через Skia (node), а не PIL —
контуры/градиенты/тени/свечения на порядок чище. PIL остаётся для композитинга/монтажа.

## Python-библиотеки (pip --break-system-packages, проверено)
- `opencv-python-headless` (cv2 5.1) — optical flow (DISOpticalFlow/calcOpticalFlowFarneback) для
  плавных перетеканий между кадрами, transforms, морфинг, постобработка.
- `scipy` 1.17 — фильтры и реверб для музыки/SFX (butter+lfilter), интерполяция кривых (PchipInterpolator).
- `numba` 0.68 — JIT-ускорение покадровых эффектов (шумы, виньетки, партиклы) в разы.
- `scikit-image` 0.26 — фильтры, morphology, measure.
- `resvg-py` — рендер SVG→PNG без системных либ: можно рисовать вектор сцены как SVG-строки
  и растеризовать с идеальным качеством (`resvg_py.svg_to_bytes(svg_string=...)`).
- `opensimplex` — органичный шум (камера-тряска, частицы, дыхание свечений).

## Easing-функции
- `vendor/easings/easings.js` — 20 канонических функций (Penner): inOutCubic, outBack, outElastic,
  outBounce... Порт `ai/easings.net` (MIT, исходник `vendor/easings/easingsFunctions.ts`).
  Использовать ВЕЗДЕ вместо голого linear/smoothstep — движение становится «живым».

## Шрифты (google/fonts через api.github.com, инстансинг fontTools)
- `work/fonts/RubikBold.ttf` (700, кириллица) — субтитры, универсал.
- `work/fonts/OswaldBold.ttf` (600, кириллица) — плакатные заголовки, титры.
- `work/fonts/MontserratXBold.ttf` (800, кириллица) — крупные CTA, обложки.
Рецепт: `curl -H "Accept: application/vnd.github.raw" https://api.github.com/repos/google/fonts/contents/ofl/<семейство>/<Файл>%5Bwght%5D.ttf -o Var.ttf`
затем `instantiateVariableFont(f, {'wght': N}).save(dst)`.

## Что НЕ работает в песочнице (не тратить время)
- skia-python (нет libEGL/libGL), pycairo/manim (нет системной cairo/pango), Remotion (нет браузера,
  скачивание chrome блокировано), apt — заблокирован.
- `gh search repos` возвращает в основном форки — каноничные репо брать по известным именам через api.github.com.

## Рецепт восстановления после сброса песочницы
1. `git fetch origin arena/509cd05c-kingdom-viewer && git reset --hard FETCH_HEAD`
2. `pip install pillow imageio imageio-ffmpeg numpy fonttools brotli opencv-python-headless scipy numba scikit-image resvg-py opensimplex --break-system-packages`
3. `cd tools2d && npm install` (ставит @napi-rs/canvas + skia-canvas, package.json в репо)
4. Шрифты: re-download по рецепту выше (work/fonts не в git).
5. Dropbox MEMORY.md: `get_file_content` → работать с локальной копией `dropbox/MEMORY.md`.

## Правила анимации для «живого» видео (выучено)
- Движение = easing (см. easings.js), не linear. Вход кадра: outCubic; акцент: outBack/outElastic.
- Squash & stretch: сплющивание фигуры на приземлении ±8% по вертикали.
- Secondary motion: bob при ходьбе (sin(t*2.2)), дрожание рук при печатании (sin(t*11/13)).
- Слои свечения: радиальный градиент с alpha<0.4 + shadowBlur у лазеров/масок.
- Толпа: индивидуальный phase сдвиг (i*0.13) — движение не синхронное, кроме кадра «конвейер».
- Монтаж: кроссфейд 0.22с; кадр живёт ≤3с; камера всегда медленно движется (zoom 1.0→1.05).
