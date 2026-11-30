# -*- coding: utf-8 -*-
"""Сцены 2-й серии: рендер кадров-слайдов 720x1280, имена над головами."""
import json
import sys
import os

sys.path.insert(0, os.path.dirname(__file__))
import art
from PIL import Image, ImageDraw, ImageFont


def fix_look(v):
    for k in ("body", "helm_col", "crest", "cape", "shield", "hair", "skin"):
        if isinstance(v.get(k), list):
            v[k] = tuple(v[k])
    return v


def load():
    r = json.load(open("data/roster.json", encoding="utf-8"))
    for f in r["fighters"]:
        fix_look(f["look"])
    return r


def font(size):
    """шрифт проекта (Balsamiq Bold) нужного кегля"""
    return art.font(size)


F_COL = (38, 104, 54)
D_COL = (168, 102, 26)
SIDE_RU = {"FOREST": "ЛЕС", "DESERT": "ПУСТЫНЯ"}


def blank(top=(247, 251, 240), bot=(214, 230, 196)):
    return art.gradient((art.W, art.H), top, bot).convert("RGBA")


def _fit(label, maxw, base, min_size=12):
    size = base
    while size >= min_size:
        im = art.text_img(label, size, fill=art.WHITE, stroke=4,
                          stroke_fill=(46, 32, 24))
        if im.width <= maxw:
            return im
        size -= 1
    return None


def _split(name):
    """разбить длинный ник на 2 строки по разделителю ближе к середине"""
    best, bi = None, None
    for i, ch in enumerate(name):
        if ch in "_." and 3 <= i <= len(name) - 3:
            score = abs(i - len(name) / 2)
            if best is None or score < best:
                best, bi = score, i
    if bi is None:
        bi = len(name) // 2
    a, b = name[:bi + 1], name[bi + 1:]
    return a, b


def name_above(canvas, name, cx, sprite_top, maxw, base=19):
    """ник над головой: 1 строка, а если не влезает — 2 строки"""
    label = "@" + name
    im = _fit(label, maxw, base)
    if im is None:
        a, b = _split(name)
        im1 = _fit(a, maxw, base)
        im2 = _fit(b, maxw - 4, base) or _fit("@" + name, maxw, base, 8)
        if im1 is not None and im2 is not None:
            y2 = sprite_top - im2.height - 1
            canvas.alpha_composite(im2, (int(cx - im2.width / 2), int(y2)))
            y1 = y2 - im1.height - 1
            canvas.alpha_composite(im1, (int(cx - im1.width / 2), int(y1)))
            return im1
        im = im2 or _fit("@" + name, maxw, base, 8)
    canvas.alpha_composite(im, (int(cx - im.width / 2),
                                int(sprite_top - im.height - 1)))
    return im


def name_plate(canvas, name, cx, sprite_top, maxw, base=19):
    """ник на светлой подложке — читается на любом фоне"""
    label = "@" + name
    im = _fit(label, maxw, base)
    lines = [im]
    if im is None:
        a, b = _split(name)
        im1, im2 = _fit(a, maxw, base), _fit(b, maxw - 4, base)
        if im1 is not None and im2 is not None:
            lines = [im1, im2]
        else:
            lines = [_fit("@" + name, maxw, base, 12)]
    d = ImageDraw.Draw(canvas, "RGBA")
    y = sprite_top - sum(l.height for l in lines) - 6
    for l in lines:
        if l is None:
            continue
        x = int(cx - l.width / 2)
        x = max(4, min(canvas.width - l.width - 4, x))
        d.rounded_rectangle([x - 5, y - 2, x + l.width + 5, y + l.height + 1],
                            radius=6, fill=(255, 252, 244, 214),
                            outline=(58, 44, 34, 235), width=2)
        canvas.alpha_composite(l, (x, y))
        y += l.height + 3
    return y


def sprite(f, side, h, walk=0.0, hurt=False):
    """спрайт, обрезанный по видимой части и приведённый к высоте h"""
    sd = "forest" if side == "FOREST" else "desert"
    sp = art.draw_soldier(sd, h, f["armed"], walk=walk, hurt=hurt, look=f["look"])
    bb = sp.getbbox()
    if bb:
        sp = sp.crop(bb)
    if sp.height != h:
        w = max(1, round(sp.width * h / sp.height))
        sp = sp.resize((w, h), art.Image.LANCZOS)
    return sp


def shelf(canvas, people, side, x0, y0, cols, row_h, cell_w, sprite_h,
          show_names=True, anim=0.0, spread=0.88, hurt=False):
    """полка бойцов; возвращает занятую высоту.
    spread — доля row_h, которую занимает фигура (остальное — ник и воздух)."""
    for i, f in enumerate(people):
        r, c = divmod(i, cols)
        cx = x0 + c * cell_w + cell_w // 2
        top = y0 + r * row_h
        walk = anim * (0.7 if side == "FOREST" else -0.7)
        sp = sprite(f, side, sprite_h, walk, hurt=hurt)
        px = int(cx - sp.width / 2)
        py = int(top + sprite_h - sp.height)
        canvas.alpha_composite(sp, (px, py))
        if show_names:
            name_plate(canvas, f["user"], cx, py - 1, cell_w - 14, base=20)
    rows = (len(people) + cols - 1) // cols
    return rows * row_h


def tag(canvas, txt, x, y, size=26, color=art.TXT, stroke_fill=art.WHITE):
    art.draw_text(canvas, txt, x, y, size=size, fill=color, stroke=5,
                  stroke_fill=stroke_fill)


def pill_row(canvas, y, items, size=22, bg=(38, 46, 40), fg=art.WHITE):
    """ряд плашек по центру"""
    widths = []
    for t in items:
        f = art.font(size)
        d = ImageDraw.Draw(Image.new("RGBA", (4, 4)))
        b = d.textbbox((0, 0), t, font=f)
        widths.append((b[2] - b[0]) / art.SS + 26)
    total = sum(widths) + 10 * (len(items) - 1)
    x = art.W // 2 - total / 2
    for t, w in zip(items, widths):
        art.pill(canvas, t, x + w / 2, y, size=size, fg=fg, bg=bg, pad=(13, 7))
        x += w + 10


def watermark(canvas):
    art.draw_text(canvas, "Nin", art.W - 16, art.H - 14, size=30,
                  fill=(255, 255, 255), stroke=5, stroke_fill=(40, 40, 40),
                  anchor="rb")
