# -*- coding: utf-8 -*-
"""Ролик «перекличка»: все подписчики по сторонам, с никами над головами.

Собирает страницы-PNG в out/pages и манифест для ffmpeg.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import art
import scene

COLS, ROWS = 4, 5
PER_PAGE = COLS * ROWS
CELL_W = art.W // COLS          # 144
ROW_H = 208
SPRITE_H = 144
TOP = 132

F_COL = (38, 104, 54)
D_COL = (168, 102, 26)


def page_header(c, side, i0, i1, total):
    col = F_COL if side == "FOREST" else D_COL
    title = "ЛЕС" if side == "FOREST" else "ПУСТЫНЯ"
    art.draw_text_center(c, "ПЕРЕКЛИЧКА", 24, size=26, fill=(34, 52, 30), stroke=5)
    art.draw_text(c, title, 14, 62, size=26, fill=col, stroke=5)
    art.draw_text(c, f"{i0}–{i1} из {total}", art.W - 14, 68, size=19,
                  fill=(78, 88, 70), stroke=4, anchor="rt")
    # полоска прогресса под шапкой
    frac = i1 / total
    dr = art.ImageDraw.Draw(c)
    dr.rounded_rectangle([14, 96, art.W - 14, 104], radius=4,
                         fill=(255, 255, 255, 150))
    dr.rounded_rectangle([14, 96, 14 + (art.W - 28) * frac, 104], radius=4,
                         fill=col + (255,))
    scene.watermark(c)


def draw_page(people, side, i0, total):
    c = scene.blank()
    page_header(c, side, i0, i0 + len(people) - 1, total)
    scene.shelf(c, people, side, 0, TOP, COLS, ROW_H, CELL_W, SPRITE_H)
    # неполная последняя страница — по центру экрана и крупнее
    if len(people) < COLS * ROWS:
        c = scene.blank()
        page_header(c, side, i0, i0 + len(people) - 1, total)
        rows = (len(people) + COLS - 1) // COLS
        big = 210
        block_h = rows * 250
        y0 = max(150, (art.H - block_h) // 2 + 40)
        scene.shelf(c, people, side, 0, y0, COLS, 250, CELL_W, big,
                    spread=1.0)
    return c.convert("RGB")


def fit_size(txt, size, maxw=art.W - 60, min_size=18):
    while size > min_size and art.text_img(txt, size).width > maxw:
        size -= 2
    return size


def card(lines, sub=None, big=None):
    c = scene.blank((247, 251, 240), (206, 226, 188))
    y = 380
    for txt, size, col in lines:
        size = fit_size(txt, size)
        art.draw_text_center(c, txt, y, size=size, fill=col, stroke=7)
        y += int(size * 1.45)
    sub_size = fit_size(sub, 24) if sub else 24
    if sub:
        art.draw_text_center(c, sub, y + 26, size=sub_size, fill=(86, 96, 78), stroke=5)
    if big:
        art.draw_text_center(c, big, art.H - 210, size=fit_size(big, 30),
                             fill=(52, 64, 48), stroke=5)
    scene.watermark(c)
    return c.convert("RGB")


def main():
    from pipe import Pipe
    r = scene.load()
    out = "out/pages"
    os.makedirs(out, exist_ok=True)
    forest = [f for f in r["fighters"] if f["side"] == "FOREST"]
    desert = [f for f in r["fighters"] if f["side"] == "DESERT"]

    plan = []
    n = 0

    def emit(img, dur):
        nonlocal n
        path = os.path.join(out, f"p{n:04d}.png")
        img.save(path)
        plan.append({"file": path, "dur": dur})
        n += 1

    emit(card([("БИТВА КОРОЛЕВСТВ", 46, (46, 34, 26)),
               ("2 серия", 34, (176, 96, 30))],
              sub="перекличка подписчиков",
              big="потом — бой и отступление"), 3.4)

    for side, people in (("FOREST", forest), ("DESERT", desert)):
        title = "ЛЕС" if side == "FOREST" else "ПУСТЫНЯ"
        col = F_COL if side == "FOREST" else D_COL
        armed = sum(1 for f in people if f["armed"])
        emit(card([(title, 60, col)],
                  sub=f"{len(people)} солдат · с оружием {armed} · без оружия {len(people)-armed}",
                  big=None), 2.6)
        for i in range(0, len(people), PER_PAGE):
            chunk = people[i:i + PER_PAGE]
            emit(draw_page(chunk, side, i + 1, len(people)), 2.9)

    emit(card([("ПЕРЕКЛИЧКА", 44, (46, 34, 26)),
               ("окончена", 44, (46, 34, 26))],
              sub=f"всего {r['total']} подписчиков на поле",
              big="дальше — сражение"), 3.4)

    json.dump({"pages": plan, "total": r["total"],
               "forest": r["forest"], "desert": r["desert"]},
              open("out/rollcall.json", "w", encoding="utf-8"), ensure_ascii=False)
    secs = sum(p["dur"] for p in plan)
    print(f"страниц: {len(plan)} · длительность {secs/60:.1f} мин")


if __name__ == "__main__":
    main()
