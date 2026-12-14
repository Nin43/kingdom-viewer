#!/usr/bin/env python3
"""aura/set.py — backgrounds & UI widgets for the aura video.
World 1440x2560 device (SS=2)."""
import math
from PIL import Image, ImageDraw, ImageFilter
from art import (SS, W, H, layer, font, vgrad_img, radial_img, ellipse_shaded,
                 shade_pass, clamp, lerp, Part)
from chars import OUT

WORLD_W, WORLD_H = 1440, 2560


# ---------------------------------------------------------------- skies
def sky_day(w=WORLD_W, h=WORLD_H):
    img = vgrad_img(w, h, (110, 178, 240, 255), (196, 228, 250, 255))
    d = ImageDraw.Draw(img)
    # sun
    d.ellipse([w - 300, 110, w - 110, 300], fill=(255, 236, 120, 255),
              outline=(240, 200, 70, 255), width=8)
    # clouds
    for (cx, cy, s) in ((220, 260, 1.0), (760, 170, 0.75), (1120, 420, 0.85), (420, 520, 0.6)):
        for dx, dy, r in ((-70, 10, 52), (0, -12, 68), (74, 8, 54), (0, 18, 60)):
            d.ellipse([cx + dx * s - r * s, cy + dy * s - r * s * 0.7,
                       cx + dx * s + r * s, cy + dy * s + r * s * 0.7],
                      fill=(255, 255, 255, 235))
    return img


def sky_sunset(w=WORLD_W, h=WORLD_H):
    img = vgrad_img(w, h, (200, 84, 48, 255), (250, 166, 90, 255))
    d = ImageDraw.Draw(img)
    d.ellipse([w // 2 - 130, h * 0.30, w // 2 + 130, h * 0.30 + 260],
              fill=(255, 220, 130, 255))
    return img


def sky_night(w=WORLD_W, h=WORLD_H):
    img = vgrad_img(w, h, (16, 18, 48, 255), (44, 40, 84, 255))
    d = ImageDraw.Draw(img)
    import random
    rng = random.Random(7)
    for _ in range(70):
        x, y = rng.randint(0, w), rng.randint(0, int(h * 0.55))
        s = rng.randint(2, 5)
        d.ellipse([x - s, y - s, x + s, y + s], fill=(255, 255, 255, rng.randint(120, 220)))
    # crescent moon
    d.ellipse([130, 120, 260, 250], fill=(245, 240, 210, 255))
    d.ellipse([160, 100, 285, 235], fill=(20, 22, 54, 255))
    return img


# ---------------------------------------------------------------- suburb row
def _house(d, x, y, s, body, roof_c):
    w, h = 150 * s, 110 * s
    d.rectangle([x, y - h, x + w, y], fill=body, outline=OUT, width=max(3, int(5 * s)))
    d.polygon([(x - 14 * s, y - h), (x + w / 2, y - h - 66 * s), (x + w + 14 * s, y - h)],
              fill=roof_c, outline=OUT, width=max(3, int(5 * s)))
    d.rectangle([x + w * 0.36, y - h * 0.62, x + w * 0.64, y], fill=(120, 84, 60, 255),
                outline=OUT, width=max(2, int(4 * s)))


def _tree(d, x, y, s, leaf=(66, 170, 80)):
    d.rectangle([x - 10 * s, y - 60 * s, x + 10 * s, y], fill=(110, 76, 50, 255),
                outline=OUT, width=max(2, int(4 * s)))
    d.ellipse([x - 52 * s, y - 150 * s, x + 52 * s, y - 46 * s], fill=leaf, outline=OUT,
              width=max(3, int(5 * s)))


def suburb_row(img, y_base, s=1.0, night=False):
    d = ImageDraw.Draw(img)
    bodies = [(250, 220, 190), (190, 220, 250), (250, 250, 210), (230, 200, 240)] if not night else \
             [(60, 58, 84), (52, 62, 88), (66, 60, 90), (56, 56, 80)]
    roofs = [(230, 110, 90), (90, 140, 230), (240, 200, 90), (160, 120, 200)] if not night else \
            [(36, 34, 52), (40, 38, 58), (44, 40, 60), (38, 36, 54)]
    leaf = (66, 170, 80) if not night else (30, 60, 44)
    x = -40
    i = 0
    while x < WORLD_W + 100:
        _house(d, x, y_base, s, bodies[i % 4], roofs[i % 4])
        _tree(d, x + 185 * s, y_base, s, leaf)
        x += int(300 * s)
        i += 1
    if night:  # lit windows
        for wx in range(60, WORLD_W, 300):
            d.rectangle([wx, y_base - 78 * s, wx + 34 * s, y_base - 44 * s],
                        fill=(255, 220, 130, 220), outline=OUT, width=3)


def ground(img, y_base, road=True, night=False):
    d = ImageDraw.Draw(img)
    g = (150, 220, 120) if not night else (44, 66, 60)
    d.rectangle([0, y_base, WORLD_W, WORLD_H], fill=g)
    if road:
        rc = (210, 205, 200) if not night else (70, 70, 86)
        d.polygon([(WORLD_W * 0.36, y_base), (WORLD_W * 0.64, y_base),
                   (WORLD_W * 0.94, WORLD_H), (WORLD_W * 0.06, WORLD_H)], fill=rc)
        d.line([(WORLD_W * 0.5, y_base), (WORLD_W * 0.5, WORLD_H)],
               fill=(255, 255, 255, 120), width=8)


def bg_suburb_day():
    img = sky_day()
    suburb_row(img, 1420, 1.0)
    ground(img, 1420)
    return img


def bg_suburb_sunset():
    img = sky_sunset()
    suburb_row(img, 1420, 1.0, night=False)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, WORLD_W, WORLD_H], fill=(230, 120, 60, 40))
    ground(img, 1420)
    return img


def bg_suburb_night():
    img = sky_night()
    suburb_row(img, 1420, 1.0, night=True)
    ground(img, 1420, night=True)
    return img


def bg_city_night():
    img = vgrad_img(WORLD_W, WORLD_H, (14, 16, 44, 255), (40, 34, 78, 255))
    d = ImageDraw.Draw(img)
    import random
    rng = random.Random(4)
    for _ in range(60):
        x, y = rng.randint(0, WORLD_W), rng.randint(0, 900)
        s = rng.randint(2, 5)
        d.ellipse([x - s, y - s, x + s, y + s], fill=(255, 255, 255, rng.randint(110, 200)))
    # skyline
    x = -30
    while x < WORLD_W + 60:
        bw = rng.randint(150, 260)
        bh = rng.randint(420, 980)
        d.rectangle([x, 1500 - bh, x + bw, 1500], fill=(22, 24, 44, 255), outline=OUT, width=5)
        for wy in range(1500 - bh + 30, 1480, 64):
            for wx in range(x + 22, x + bw - 30, 54):
                if rng.random() < 0.4:
                    d.rectangle([wx, wy, wx + 26, wy + 36], fill=(255, 214, 120, 200))
        x += bw + 26
    # rooftop floor
    d.rectangle([0, 1500, WORLD_W, WORLD_H], fill=(52, 50, 70, 255))
    d.rectangle([0, 1500, WORLD_W, 1540], fill=(70, 66, 92, 255), outline=OUT, width=5)
    # AC unit
    d.rounded_rectangle([1080, 1690, 1330, 1970], radius=26, fill=(96, 100, 122, 255),
                        outline=OUT, width=7)
    d.ellipse([1120, 1730, 1290, 1900], outline=(30, 30, 40, 255), width=10)
    d.arc([1150, 1760, 1260, 1870], 20, 300, fill=(30, 30, 40, 255), width=8)
    return img


# ---------------------------------------------------------------- UI widgets
def pill(text, fill, fg=(255, 255, 255), fs=52, pad=42, ow=6, sub=None):
    """Rounded pill with centered text. Returns Part."""
    f = font(fs, 800)
    tmp = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    bb = tmp.textbbox((0, 0), text, font=f)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    w, h = tw + pad * 2, th + pad * 1.5
    img = layer(int(w), int(h))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([0, 0, w - 1, h - 1], radius=h / 2, fill=fill + (235,),
                        outline=OUT, width=ow)
    d.text((w / 2, h / 2), text, font=f, fill=fg + (255,), anchor="mm")
    return Part(img, (img.size[0] // 2, img.size[1] // 2))


def label(text, fs=64, weight=850, fill=(255, 255, 255), stroke=OUT, sw=8):
    f = font(fs, weight)
    tmp = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    bb = tmp.textbbox((0, 0), text, font=f, stroke_width=sw)
    img = layer(bb[2] - bb[0] + sw * 4, bb[3] - bb[1] + sw * 4)
    d = ImageDraw.Draw(img)
    d.text((sw * 2 - bb[0], sw * 2 - bb[1]), text, font=f, fill=fill + (255,),
           stroke_width=sw, stroke_fill=stroke)
    return Part(img, (img.size[0] // 2, img.size[1] // 2))


def progress_bar(w, frac, fs=44, label_top=""):
    """Bar image. frac 0..1 fills red (need more aura!)."""
    h = 64
    img = layer(w + 20, h + 20)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([10, 10, 10 + w, 10 + h], radius=h / 2, fill=(238, 238, 246, 255),
                        outline=OUT, width=6)
    if frac > 0.01:
        fw = max(int(w * frac), int(h))
        d.rounded_rectangle([10, 10, 10 + fw, 10 + h], radius=h / 2, fill=(240, 70, 70, 255))
        d.rounded_rectangle([10, 10, 10 + fw, 10 + h * 0.45], radius=h // 2,
                            fill=(255, 140, 140, 255))
    return img


def action_button(text, sub, dot_color):
    """Wide row: colored dot + label left, value right (like ЛАЙК +10 АУРЫ)."""
    w, h = 760, 108
    img = layer(w, h)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([0, 0, w - 1, h - 1], radius=h / 2, fill=(250, 250, 252, 245),
                        outline=OUT, width=6)
    d.ellipse([26, h / 2 - 26, 78, h / 2 + 26], fill=dot_color + (255,), outline=OUT, width=5)
    f1 = font(52, 850)
    f2 = font(48, 850)
    d.text((104, h / 2), text, font=f1, fill=(30, 30, 40, 255), anchor="lm")
    d.text((w - 34, h / 2), sub, font=f2, fill=dot_color + (255,), anchor="rm")
    return img


def billboard():
    """Announcement board, 1000x640."""
    w, h = 1000, 640
    img = layer(w + 40, h + 260)
    d = ImageDraw.Draw(img)
    d.rectangle([w * 0.12, h - 10, w * 0.12 + 34, h + 250], fill=(90, 66, 50, 255), outline=OUT, width=6)
    d.rectangle([w * 0.88 - 14, h - 10, w * 0.88 + 20, h + 250], fill=(90, 66, 50, 255), outline=OUT, width=6)
    d.rounded_rectangle([20, 10, 20 + w, 10 + h], radius=36, fill=(252, 246, 224, 255),
                        outline=OUT, width=10)
    f_big = font(96, 900)
    f_mid = font(72, 850)
    f_sm = font(48, 700)
    d.text((20 + w / 2, 110), "ВНИМАНИЕ!", font=f_big, fill=(220, 40, 40, 255), anchor="mm")
    d.text((20 + w / 2, 240), "БИТВА ЗА АУРУ", font=f_mid, fill=(60, 80, 200, 255), anchor="mm")
    d.text((20 + w / 2, 350), "ЗАВТРА · ГЛАВНАЯ ПЛОЩАДЬ", font=f_sm, fill=(70, 60, 60, 255), anchor="mm")
    f_vs = font(64, 900)
    d.text((20 + w * 0.28, 500), "КОРОЛЬ", font=f_vs, fill=(200, 160, 30, 255), anchor="mm")
    d.text((20 + w * 0.72, 500), "СЕРГЕЙ", font=f_vs, fill=(230, 120, 40, 255), anchor="mm")
    # crossed swords
    cx, cy = 20 + w / 2, 500
    for sgn in (-1, 1):
        d.line([cx - 40 * sgn, cy - 44, cx + 40 * sgn, cy + 36], fill=(120, 124, 140, 255), width=16)
        d.line([cx - 52 * sgn, cy - 20, cx - 24 * sgn, cy - 48], fill=(90, 66, 50, 255), width=12)
    return img
