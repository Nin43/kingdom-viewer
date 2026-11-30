# Битва Королевств — 2 серия

2D-мультяшное видео в стиле канала: все подписчики — герои на поле боя.

## Что в серии

| Блок | Что происходит |
|---|---|
| Перекличка | все 1206 подписчиков по сторонам, ник над головой у каждого |
| Сражение | камера плавно едет вдоль фронта, у каждой стычки — своя группа бойцов |
| Отступление | пустыня теряет больше половины (284 из 567) и бежит с поля |
| Призыв | «пополнить ряды, осталось мало солдат», объяснение оружия через лайки |
| Итоги | павшие и уцелевшие поимённо, по сторонам |
| Финал | призыв подписаться и писать в комментариях |

## Цифры

- **1206** подписчиков: Лес **639** (329 с оружием), Пустыня **567** (269)
- оружие у **598** — по одному за каждый лайк; **608** без оружия
- павшие: Лес **−126**, Пустыня **−284** (50,1% — больше половины, поэтому отступление)
- остались в строю: Лес **513**, Пустыня **283**

## Как собрать

```bash
python3 -m venv .venv && .venv/bin/pip install pillow numpy scipy imageio-ffmpeg fonttools brotli
.venv/bin/python tools/roster.py dropbox/followers_1.json   # ростер 1206 человек
.venv/bin/python tools/losses.py                            # потери
.venv/bin/python tools/rollcall.py                          # страницы переклички
.venv/bin/python tools/render.py                            # out/rollcall.mp4
.venv/bin/python tools/battle_ep.py                         # кадры боя
.venv/bin/python tools/retreat.py                           # кадры отступления
.venv/bin/python tools/callout.py                           # призыв
.venv/bin/python tools/lists.py                             # списки павших/живых
.venv/bin/python tools/outro.py                             # финальный кадр
.venv/bin/python tools/final.py                             # out/series2.mp4
```

## Файлы

- `tools/art.py` — движок: король, королева, солдат (выражения, шлемы, оружие), фон
- `tools/looks.py` — уникальная внешность по нику (seed = md5 ника)
- `tools/roster.py` — разбиение на стороны и выдача оружия
- `tools/scene.py` — общие примитивы кадра: спрайт, ник над головой, водяной знак
- `tools/field.py` — поле боя: рельеф, армии, камера
- `tools/rollcall.py`, `battle_ep.py`, `retreat.py`, `callout.py`, `lists.py`,
  `outro.py`, `final.py` — эпизоды и сборка

`out/`, `analysis/` и `dropbox/` — рабочие артефакты, в репозиторий не идут.
