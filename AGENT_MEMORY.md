# AGENT_MEMORY — видео-пайплайн Nin (kingdom-viewer)

## Доставленные видео (Dropbox `/исход.Нин/`)
1. **morok_wheel_nin.mp4** — rev `016625a2dc4f42d000000034bf09651` («Морок Одноглазый», v2)
2. **kingdom_battle_nin.mp4** — rev `01662570631c23e000000034bf09651`
3. **underbed_wheel_nin.mp4** — rev `016626d93f257e7000000034bf09651` (46.3 MB, 76.1s)
4. **aura_battle_nin.mp4** — rev `0166294bc93f00b000000034bf09651` (13.3 MB, 37.8s) — «Битва за ауру» v2 (REMAKE RULE): Нин (эmblem «N») vs Король Сияния (фиолетовый), 9 сцен, TTS voice-00, караоке-субтитры, BT.709

## Пайплайн (проверен ×3)
`phrases.json` (t0,text,say) → TTS generate_speech voice-00 (≤10 успешных/ход, лимит считает и падения) → `make_audio.py` (SR_IN=44100! пишет mix.wav + timing.json) → `render.py` (полный рендер в фоне, ~1 кадр/сек) → BT.709: `ffmpeg -c copy -bsf:v h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1` → Dropbox upload_file (≤100MB) → коммит.

## Главные уроки
- **ПРАВИЛО РЕМЕЙКА (явно от пользователя):** главный герой ВСЕГДА переименовывается в **Нин**; остальные персонажи получают ДРУГИЕ имена и ДРУГУЮ внешность (другая палитра/детали), чтобы видео не было простой копией оригинала. Aura v2: Сергей→Нин (эмблема «N» на груди), Король Ауры→Король Сияния (жёлтый→фиолетовый).
- **`Part.draw` пивот**: PIL rotate(+a) — CCW; пивот: npx=cw/2+dx·cos+dy·sin, npy=ch/2−dx·sin+dy·cos (в старой копии был знак минус перепутан — руки «слипались» к лицу). Направление руки=(sinθ,cosθ): вверх-врозь = armL −145/armR +145, скрещены = 62/−62.
- **Руки рисовать ПОСЛЕ головы** (большая чиби-голова их перекрывает).
- TTS клипы 44100 Hz mono s16. Модерация TTS блокирует жестокие формулировки — смягчать.
- Pillow: polygon без joint=; MinFilter только нечётный; градиенты — 4-tuple; RGBA→JPEG только через convert("RGB").
- **Воркспейс может ПОЛНОСТЬЮ сбрасываться между ходами** (14.12.2026 потерян весь aura/ + underbed/ + коммиты). `.venv` не персистентен — пересоздавать: `python3 -m venv .venv && pip install pillow numpy imageio-ffmpeg`. КОММИТИТЬ И ПУШИТЬ после каждого значимого шага.
- Восстановление aura-движка из памяти заняло 1 ход — все файлы переписаны заново (art/chars/set/scenes/render/make_audio), задокументированы в коммите `3b9989f`.

## Aura engine (`aura/`)
- `art.py` SS=2 device 1440×2560, out 720×1280; Camera(crop+zoom), shake_at, damped, vgrad/radial, shade_pass, Part.
- `chars.py` чиби-риг: chibi_parts(head/torso/arm/leg), face_layer (smile/grin/laugh/smug/worried/sad/shout/angry), draw_sergey (бандаж), draw_king (корона+очки), aura_layer, confetti, sparkles.
- `set.py` фоны (suburb day/sunset/night, city night rooftop) + pill/label/progress_bar/action_button/billboard.
- `scenes.py` 9 сцен 0–37.82s + EVENTS для SFX; `render.py --preview t,...` для QA-кадров.

## office/ — ремейк стикмен-мульта «Зарплата» (В РАБОТЕ, 2026-12-14)
- Референс: dropbox/4_5833659000742218923.mp4 (82.6s, 720x1280@24, KIRILLGOES, белый фон, стикмены, офис).
- Механика: рот 5 состояний (улыбка/линия/точка/овал/большой) по огибающей голоса; руки-капсулы с пивотом в плече, сглаживание 7/с; склейки жёсткие, пропсы pop-in; баннер сверху, сабтитры + оранжевый прогресс-лайн снизу.
- Ремейк: Нин (значок N на груди), Шеф (круглые очки, фиолет. галстук, усы), Арендодатель (кепка), акцент оранжевый, вотермарк NIN.
- Ключевое в коде: silhouette() = union белых фигур + MaxFilter для контура; 15 клипов × parts с nsent, make_audio.py делит по тишине; 24fps.
- СДЕЛАНО: движок (art/chars/set/scenes/render/make_audio), phrases.json (15 клипов), voice c01-c10, QA-шоты всех сцен (проверены).
- ОСТАЛОСЬ: TTS c11-c15 (voice-00, тексты в phrases.json say), make_audio, full render (~2040 кадров), upload Dropbox /исход.Нин/salary_nin.mp4, commit.
- ВНИМАНИЕ: --shots рендерит по 1 кадру на part => руки на QA-стиллах mid-transition (не баг; в полном рендере сглаживание по кадрам).
