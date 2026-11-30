# -*- coding: utf-8 -*-
"""Сцена с Королём и Королевой: они ведут свои армии."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import art
import scene
from PIL import Image, ImageDraw

OUT = "out/royals"
F_COL = (38, 104, 54)
D_COL = (168, 102, 26)
INK = (46, 34, 26)


def backdrop(left, right):
    """две половины: лес и пустыня, как в заставке"""
    im = Image.new("RGB", (art.W, art.H))
    d = ImageDraw.Draw(im)
    for y in range(art.H):
        t = y / art.H
        if y < art.H * 0.42:
            ll = (198, 226, 180)
            rr = (250, 210, 150)
            c = tuple(int(ll[i] + (rr[i] - ll[i]) * left) for i in range(3))
            c = tuple(int(c[i] + (10 if i == 2 else 0) * t) for i in range(3))
        else:
            ll = (120, 190, 110)
            rr = (226, 168, 96)
            c = tuple(int(ll[i] + (rr[i] - ll[i]) * left) for i in range(3))
            c = tuple(int(c[i] * (1 - 0.10 * t)) for i in range(3))
        d.line([(0, y), (art.W, y)], fill=c)
    # разделительная линия
    d.line([(art.W // 2, art.H * 0.40), (art.W // 2, art.H)], fill=(250, 250, 240), width=3)
    return im.convert("RGBA")


def caption(c, txt, y, col, size=34):
    art.draw_text_center(c, txt, y, size=size, fill=col, stroke=6)


def king_queen_card(queen_img, king_img, show_armies=True, r=None):
    c = backdrop(0.5, 0.5)
    d = ImageDraw.Draw(c, "RGBA")
    # заголовок сверху
    art.draw_text_center(c, "БИТВА КОРОЛЕВСТВ", 64, size=40, fill=INK, stroke=7)
    art.draw_text_center(c, "2 серия", 128, size=28, fill=(176, 96, 30), stroke=6)

    # две карточки: слева королева, справа король
    for sgn, img, col, title, n, sub in (
            (-1, queen_img, F_COL, "КОРОЛЕВА", "639", "солдат леса"),
            (1, king_img, D_COL, "КОРОЛЬ", "567", "солдат пустыни")):
        bx0 = art.W // 2 + sgn * 18 if sgn < 0 else art.W // 2 + 18
        w = art.W // 2 - 28
        x0 = 18 if sgn < 0 else art.W // 2 + 10
        d.rounded_rectangle([x0, 210, x0 + w, 1080], radius=30,
                            fill=(255, 252, 244, 236), outline=col, width=5)
        im = img.resize((int(img.width * 1.05), int(img.height * 1.05)),
                        art.Image.LANCZOS)
        c.alpha_composite(im, (x0 + w // 2 - im.width // 2, 800 - im.height))
        # подпись под фигурой
        art.draw_text(c, title, x0 + w // 2, 818, size=25, fill=col,
                      stroke=5, anchor="mt")
        art.draw_text(c, n, x0 + w // 2, 862, size=44, fill=col,
                      stroke=6, anchor="mt")
        art.draw_text(c, sub, x0 + w // 2, 928, size=20, fill=(96, 104, 88),
                      stroke=4, anchor="mt")

    art.draw_text_center(c, "армии выходят на поле", 1140, size=26,
                         fill=(70, 78, 64), stroke=5)
    scene.watermark(c)
    return c.convert("RGB")


def royal_armies(queen_img, king_img, forest, desert, side):
    """королева/король на фоне своей армии"""
    col = F_COL if side == "FOREST" else D_COL
    c = scene.blank((248, 250, 240), (214, 228, 190) if side == "FOREST"
                    else (240, 210, 160))
    img = queen_img if side == "FOREST" else king_img
    army = forest if side == "FOREST" else desert
    # армия позади, мелкая
    scene.shelf(c, army[:9], side, 0, 150, 3, 250, art.W // 3, 150)
    # тень под правителем
    d = ImageDraw.Draw(c, "RGBA")
    big = img.resize((int(img.width * 1.45), int(img.height * 1.45)),
                     art.Image.LANCZOS)
    x = art.W // 2 - big.width // 2
    y = art.H - big.height - 60
    d.ellipse([x + 20, y + big.height - 34, x + big.width - 20, y + big.height - 6],
              fill=(40, 60, 34, 70))
    c.alpha_composite(big, (x, y))
    # подпись под фигурой
    name = "КОРОЛЕВА ЛЕСА" if side == "FOREST" else "КОРОЛЬ ПУСТЫНИ"
    art.draw_text_center(c, name, art.H - 120, size=32, fill=col, stroke=6)
    art.draw_text_center(c, "ведёт свою армию в бой", art.H - 74, size=22,
                         fill=(86, 96, 78), stroke=4)
    scene.watermark(c)
    return c.convert("RGB")


def main():
    os.makedirs(OUT, exist_ok=True)
    r = scene.load()
    forest = [f for f in r["fighters"] if f["side"] == "FOREST"]
    desert = [f for f in r["fighters"] if f["side"] == "DESERT"]
    queen = art.draw_queen(470)
    king = art.draw_king(470)
    shots = [
        (king_queen_card(queen, king), 4.0),
        (royal_armies(queen, king, forest, desert, "FOREST"), 3.4),
        (royal_armies(queen, king, forest, desert, "DESERT"), 3.4),
    ]
    pages = []
    for i, (img, dur) in enumerate(shots):
        p = os.path.join(OUT, f"r{i:04d}.png")
        img.save(p)
        pages.append({"file": p, "dur": dur})
    json.dump({"pages": pages}, open("out/royals.json", "w"), ensure_ascii=False)
    print("кадров", len(pages))


if __name__ == "__main__":
    main()
