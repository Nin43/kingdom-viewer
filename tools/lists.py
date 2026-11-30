# -*- coding: utf-8 -*-
"""Финальные списки 2-й серии: кто пал и кто остался в строю."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import art
import scene
from PIL import Image, ImageDraw

F_COL = (38, 104, 54)
D_COL = (168, 102, 26)
INK = (46, 34, 26)
GREY = (104, 112, 100)
OUT = "out/lists"

COLS = 2
PER_COL = 30
PER_PAGE = COLS * PER_COL      # 60 имён на страницу


def header(c, title, sub, col):
    art.draw_text_center(c, title, 26, size=26, fill=col, stroke=6)
    art.draw_text_center(c, sub, 66, size=19, fill=(84, 94, 78), stroke=4)
    d = ImageDraw.Draw(c)
    d.line([24, 96, art.W - 24, 96], fill=col, width=3)


def page(title, sub, names, col, p, pages, footer=None, dim=False):
    c = scene.blank((250, 251, 244), (216, 230, 200))
    header(c, title, sub, col)
    d = ImageDraw.Draw(c)
    size = 15
    f = art.font(size)
    col_w = (art.W - 60) // COLS
    for i, nm in enumerate(names):
        cx = 30 + (i // PER_COL) * col_w
        cy = 112 + (i % PER_COL) * 36
        txt = "@" + nm
        # подгоняем кегль под колонку
        s = size
        while s > 10 and d.textlength(txt, font=art.font(s)) > col_w - 12:
            s -= 1
        d.text((cx, cy), txt, font=art.font(s), fill=(120, 124, 116) if dim else (56, 62, 52))
    # нумерация страниц
    art.draw_text(c, f"{p}/{pages}", art.W - 20, art.H - 34, size=17,
                  fill=(120, 128, 112), stroke=4, anchor="rt")
    if footer:
        art.draw_text(c, footer, art.W // 2, art.H - 44, size=18,
                      fill=(96, 104, 88), stroke=4, anchor="mt")
    scene.watermark(c)
    return c.convert("RGB")


def cover(title, lines, col, big=None):
    c = scene.blank((248, 246, 234), (222, 228, 200))
    art.draw_text_center(c, title, 400, size=46, fill=col, stroke=7)
    y = 500
    for txt, sz, cl in lines:
        art.draw_text_center(c, txt, y, size=sz, fill=cl, stroke=5)
        y += int(sz * 1.6)
    if big:
        art.draw_text_center(c, big, y + 20, size=25, fill=(96, 104, 88), stroke=4)
    scene.watermark(c)
    return c.convert("RGB")


def main():
    os.makedirs(OUT, exist_ok=True)
    r = scene.load()
    d = json.load(open("data/losses.json", encoding="utf-8"))
    fallen = set(d["fallen"])
    forest = [f["user"] for f in r["fighters"] if f["side"] == "FOREST"]
    desert = [f["user"] for f in r["fighters"] if f["side"] == "DESERT"]

    ff = [n for n in forest if n in fallen]
    fd = [n for n in desert if n in fallen]
    alive_f = [n for n in forest if n not in fallen]
    alive_d = [n for n in desert if n not in fallen]

    pages = []

    def add(img, dur):
        p = os.path.join(OUT, f"l{len(pages):04d}.png")
        img.save(p)
        pages.append({"file": p, "dur": dur})

    add(cover("ИТОГИ БИТВЫ",
              [("ЛЕС · 639 солдат", 30, F_COL),
               ("ПУСТЫНЯ · 567 солдат", 30, D_COL)],
              INK, big="павшие и уцелевшие поимённо"), 3.6)

    # ---- павшие
    add(cover("ПАВШИЕ", [("410 подписчиков", 34, INK),
                         ("положили головы на поле", 24, (96, 104, 88))],
              (60, 48, 40)), 3.4)
    both = [("ЛЕС", ff, F_COL, d["forest_lost"]), ("ПУСТЫНЯ", fd, D_COL, d["desert_lost"])]
    for name, group, col, lost in both:
        n_pages = (len(group) + PER_PAGE - 1) // PER_PAGE
        for i in range(n_pages):
            chunk = group[i * PER_PAGE:(i + 1) * PER_PAGE]
            add(page(f"ПАВШИЕ · {name}",
                     f"{len(group)} из {len(group)} · всего пало {lost}",
                     chunk, col, i + 1, n_pages,
                     footer=None), 3.0)

    # ---- уцелевшие
    add(cover("ОСТАЛИСЬ В СТРОЮ",
              [("ЛЕС · 513", 30, F_COL), ("ПУСТЫНЯ · 283", 30, D_COL)],
              INK), 3.4)
    for name, group, col in (("ЛЕС", alive_f, F_COL), ("ПУСТЫНЯ", alive_d, D_COL)):
        n_pages = (len(group) + PER_PAGE - 1) // PER_PAGE
        for i in range(n_pages):
            chunk = group[i * PER_PAGE:(i + 1) * PER_PAGE]
            add(page(f"В СТРОЮ · {name}", f"{len(group)} бойцов",
                     chunk, col, i + 1, n_pages), 3.0)

    add(cover("ПУСТЫНЯ ОТСТУПАЕТ",
              [("−284 из 567", 34, D_COL),
               ("потеряла больше половины войска", 24, (96, 104, 88))],
              (60, 48, 40), big="бой окончен"), 3.6)

    json.dump({"pages": pages}, open("out/lists.json", "w"), ensure_ascii=False)
    print("страниц", len(pages), "секунд", sum(p["dur"] for p in pages))


if __name__ == "__main__":
    main()
