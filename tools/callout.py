# -*- coding: utf-8 -*-
"""Сцена-призыв: «пополнить ряды, осталось мало солдат» + лайки/оружие."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import art
import scene
from PIL import Image, ImageDraw

OUT = "out/callout"
F_COL = (38, 104, 54)
D_COL = (168, 102, 26)


def center(c, txt, y, size, col, stroke=7, maxw=None):
    if maxw:
        while size > 18 and art.text_img(txt, size).width > maxw:
            size -= 2
    art.draw_text_center(c, txt, y, size=size, fill=col, stroke=stroke)


def panel(c, y0, y1, col=(255, 252, 240), edge=None):
    d = ImageDraw.Draw(c)
    d.rounded_rectangle([22, y0, art.W - 22, y1], radius=30, fill=col,
                        outline=edge, width=5)


def slide_shot(people, side, n=6):
    """крупный план отряда, который держит поле"""
    c = scene.blank((246, 251, 238), (208, 228, 190))
    scene.shelf(c, people[:4], side, 0, 720, 4, 268, 180, 300)
    center(c, "ЛЕС ДЕРЖИТ ПОЛЕ", 300, 44, F_COL, maxw=620)
    center(c, f"{n} бойцов этого отряда остались в строю", 380, 26, (86, 96, 78))
    scene.watermark(c)
    return c.convert("RGB")


def slide_call():
    c = scene.blank((250, 244, 226), (238, 214, 168))
    center(c, "ПОПОЛНИТЬ РЯДЫ", 300, 52, (46, 34, 26), maxw=640)
    center(c, "осталось мало солдат", 390, 34, (176, 96, 30), maxw=620)
    panel(c, 470, 700)
    center(c, "ЛЕС", 500, 30, F_COL)
    center(c, "639 было · 513 осталось", 548, 22, (86, 96, 78))
    center(c, "ПУСТЫНЯ", 610, 30, D_COL)
    center(c, "567 было · 283 осталось", 658, 22, (86, 96, 78))
    center(c, "без половины войска сторона отступает", 760, 25, (96, 84, 66),
           maxw=620)
    center(c, "подпишись — и встанешь в строй", 880, 34, (46, 34, 26), maxw=620)
    center(c, "в следующей серии", 940, 26, (86, 96, 78))
    scene.watermark(c)
    return c.convert("RGB")


def slide_weapons():
    c = scene.blank((250, 248, 236), (226, 216, 190))
    center(c, "ОРУЖИЕ", 280, 54, (46, 34, 26))
    center(c, "598 мечей и копий", 360, 34, (176, 96, 30), maxw=620)
    center(c, "по одному за каждый лайк", 420, 28, (86, 96, 78))
    panel(c, 500, 720)
    center(c, "598 бойцов вышли с оружием", 530, 24, (46, 34, 26), maxw=600)
    center(c, "608 — с пустыми руками", 580, 24, (86, 96, 78), maxw=600)
    center(c, "лайк = ещё один меч", 660, 26, (176, 96, 30), maxw=600)
    center(c, "в следующих сериях оружие", 830, 32, (46, 34, 26), maxw=620)
    center(c, "получат ВСЕ", 890, 38, F_COL, maxw=620)
    center(c, "лайкай — вооружим армию", 980, 30, (96, 84, 66), maxw=620)
    scene.watermark(c)
    return c.convert("RGB")


def main():
    os.makedirs(OUT, exist_ok=True)
    r = scene.load()
    forest = [f for f in r["fighters"] if f["side"] == "FOREST"]
    frames = []
    shots = [
        (slide_shot(forest[300:316], "FOREST", 513), 3.6),
        (slide_call(), 4.2),
        (slide_weapons(), 5.0),
    ]
    n = 0
    for img, dur in shots:
        p = os.path.join(OUT, f"c{n:04d}.png")
        img.save(p)
        frames.append({"file": p, "dur": dur})
        n += 1
    json.dump({"pages": frames}, open("out/callout.json", "w"), ensure_ascii=False)
    print("кадров", len(frames), "секунд", sum(f["dur"] for f in frames))


if __name__ == "__main__":
    main()
