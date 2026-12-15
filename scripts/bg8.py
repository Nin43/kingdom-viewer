#!/usr/bin/env python3
"""bg8.py — flat code-drawn backgrounds (2x supersampled), chibi comic style."""
import math
import random

from PIL import Image, ImageDraw

from chibi8 import OUTLINE, rr, ell, poly, stroke_poly

SS = 2
W, H = 720, 1280


def _new():
    img = Image.new("RGB", (W * SS, H * SS), (255, 255, 255))
    return img, ImageDraw.Draw(img)


def _save(img, path):
    img.resize((W, H), Image.LANCZOS).save(path, quality=92)


def bg_hall(path):
    img, dr = _new()
    k = SS
    dr.rectangle((0, 0, W * k, 0.62 * H * k), fill=(255, 236, 210))      # upper wall
    dr.rectangle((0, 0.62 * H * k, W * k, 0.80 * H * k), fill=(64, 130, 130))  # teal wainscot
    dr.rectangle((0, 0.80 * H * k, W * k, H * k), fill=(222, 168, 108))  # floor
    dr.rectangle((0, 0.62 * H * k - 6 * k, W * k, 0.62 * H * k + 6 * k), fill=OUTLINE)
    dr.rectangle((0, 0.80 * H * k - 6 * k, W * k, 0.80 * H * k + 6 * k), fill=OUTLINE)
    # windows (left wall, perspective)
    for i in range(3):
        x = (20 + i * 130) * k
        y0 = (120 + i * 40) * k
        rr(dr, (x, y0, x + 110 * k, y0 + 300 * k), 8 * k, (185, 228, 245), ow=6 * k)
        for j in range(3):
            dr.rectangle((x + 10 * k, y0 + (20 + j * 95) * k, x + 100 * k, y0 + (60 + j * 95) * k),
                         fill=(255, 255, 255))
    # lockers right
    for i in range(3):
        x = (470 + i * 85) * k
        rr(dr, (x, 300 * k, x + 75 * k, 620 * k), 6 * k, (240, 190, 90), ow=5 * k)
        dr.line((x + 38 * k, 320 * k, x + 38 * k, 600 * k), fill=OUTLINE, width=3 * k)
    # ceiling lamps
    for x in (250, 470):
        dr.rectangle(((x - 3) * k, 0, (x + 3) * k, 70 * k), fill=OUTLINE)
        rr(dr, ((x - 45) * k, 66 * k, (x + 45) * k, 118 * k), 12 * k, (255, 244, 200), ow=5 * k)
    # floor boards
    for i in range(5):
        x = (60 + i * 170) * k
        dr.line((x, 0.80 * H * k, x - 60 * k, H * k), fill=(200, 140, 80), width=4 * k)
    _save(img, path)


def bg_pink(path):
    img, dr = _new()
    k = SS
    dr.rectangle((0, 0, W * k, H * k), fill=(255, 105, 180))
    cx, cy = W / 2 * k, 0.42 * H * k
    for i in range(20):
        a0 = i / 20 * 2 * math.pi
        a1 = (i + 0.55) / 20 * 2 * math.pi
        dr.polygon([(cx, cy),
                    (cx + math.cos(a0) * 2600, cy + math.sin(a0) * 2600),
                    (cx + math.cos(a1) * 2600, cy + math.sin(a1) * 2600)],
                   fill=(255, 160, 205))
    for r in (260, 200, 140):
        dr.ellipse((cx - r * k, cy - r * k, cx + r * k, cy + r * k),
                   outline=(255, 255, 255), width=6 * k)
    _save(img, path)


def bg_cinema(path):
    img, dr = _new()
    k = SS
    dr.rectangle((0, 0, W * k, H * k), fill=(96, 28, 40))
    dr.rectangle((0, 0, W * k, 0.16 * H * k), fill=(60, 16, 28))
    rr(dr, (60 * k, 0.10 * H * k, 660 * k, 0.42 * H * k), 12 * k, (250, 248, 240), ow=8 * k)
    # screen glow
    dr.rectangle((70 * k, 0.11 * H * k, 650 * k, 0.41 * H * k), fill=(255, 252, 235))
    # rows of seats
    for i in range(4):
        y = (0.52 + i * 0.14) * H * k
        rr(dr, (-40 * k, y, 760 * k, y + 120 * k), 26 * k, (150, 42, 58), ow=7 * k)
        for x in range(-20, 760, 130):
            dr.line((x * k, y, x * k, y + 120 * k), fill=(110, 28, 42), width=5 * k)
    # wall lamps
    for x in (40, 680):
        ell(dr, ((x - 18) * k, 0.30 * H * k, (x + 18) * k, 0.36 * H * k), (255, 214, 130), ow=5 * k)
    _save(img, path)


def bg_night_clock(path):
    img, dr = _new()
    k = SS
    dr.rectangle((0, 0, W * k, H * k), fill=(24, 22, 66))
    # stars
    rng = random.Random(7)
    for _ in range(60):
        x, y = rng.uniform(0, W) * k, rng.uniform(0, 0.5 * H) * k
        r = rng.uniform(1.5, 3.5) * k
        dr.ellipse((x - r, y - r, x + r, y + r), fill=(220, 220, 255))
    ell(dr, (500 * k, 90 * k, 640 * k, 230 * k), (255, 244, 200), ow=6 * k)
    # clock tower silhouette
    dr.rectangle((270 * k, 300 * k, 450 * k, 1100 * k), fill=(14, 12, 42))
    poly(dr, [(260 * k, 310 * k), (360 * k, 160 * k), (460 * k, 310 * k)], (14, 12, 42))
    # big clock face on tower
    cx, cy, r = 360 * k, 480 * k, 118 * k
    dr.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(240, 236, 220), outline=OUTLINE, width=8 * k)
    for a in range(12):
        ang = a / 12 * 2 * math.pi
        dr.line((cx + math.sin(ang) * r * 0.8, cy - math.cos(ang) * r * 0.8,
                 cx + math.sin(ang) * r * 0.62, cy - math.cos(ang) * r * 0.62),
                fill=OUTLINE, width=6 * k)
    # hands at 11:55
    dr.line((cx, cy, cx - 0.35 * r, cy - 0.62 * r), fill=OUTLINE, width=10 * k)
    dr.line((cx, cy, cx - 0.12 * r, cy - 0.99 * r), fill=(220, 70, 90), width=8 * k)
    dr.ellipse((cx - 12 * k, cy - 12 * k, cx + 12 * k, cy + 12 * k), fill=OUTLINE)
    # ground
    dr.rectangle((0, 1100 * k, W * k, H * k), fill=(14, 12, 42))
    _save(img, path)


def bg_night_city(path):
    img, dr = _new()
    k = SS
    dr.rectangle((0, 0, W * k, H * k), fill=(26, 24, 72))
    rng = random.Random(11)
    for _ in range(50):
        x, y = rng.uniform(0, W) * k, rng.uniform(0, 0.45 * H) * k
        r = rng.uniform(1.2, 3.0) * k
        dr.ellipse((x - r, y - r, x + r, y + r), fill=(220, 222, 255))
    ell(dr, (70 * k, 70 * k, 190 * k, 190 * k), (255, 246, 205), ow=5 * k)
    # buildings
    rng2 = random.Random(3)
    x = -30
    while x < W + 30:
        bw = rng2.uniform(90, 150)
        bh = rng2.uniform(320, 620)
        col = rng2.choice([(32, 30, 82), (38, 34, 92), (28, 26, 72)])
        dr.rectangle((x * k, (1000 - bh) * k, (x + bw) * k, 1010 * k), fill=col)
        for wy in range(int(1000 - bh) + 30, 990, 60):
            for wx in range(int(x) + 14, int(x + bw) - 18, 34):
                if rng2.random() < 0.55:
                    dr.rectangle((wx * k, wy * k, (wx + 16) * k, (wy + 26) * k),
                                 fill=(255, 214, 130))
        x += bw + rng2.uniform(6, 24)
    # street
    dr.rectangle((0, 1000 * k, W * k, H * k), fill=(20, 18, 58))
    dr.rectangle((0, 1000 * k, W * k, 1012 * k), fill=OUTLINE)
    for x2 in (110, 610):
        dr.rectangle((x2 * k, 780 * k, (x2 + 10) * k, 1005 * k), fill=(12, 10, 40))
        ell(dr, ((x2 - 26) * k, 738 * k, (x2 + 36) * k, 794 * k), (255, 214, 130), ow=5 * k)
    # snow dots
    for _ in range(40):
        x3, y3 = rng.uniform(0, W) * k, rng.uniform(0, H) * k
        r3 = rng.uniform(2, 5) * k
        dr.ellipse((x3 - r3, y3 - r3, x3 + r3, y3 + r3), fill=(235, 238, 255))
    _save(img, path)


def bg_endcard(path):
    img, dr = _new()
    k = SS
    dr.rectangle((0, 0, W * k, H * k), fill=(255, 105, 180))
    dr.polygon([(W * k, 0), (W * k, H * k), (int(0.42 * W) * k, H * k), (int(0.62 * W) * k, 0)],
               fill=(70, 90, 230))
    dr.polygon([(int(0.55 * W) * k, 0), (int(0.36 * W) * k, H * k), (int(0.42 * W) * k, H * k),
                (int(0.62 * W) * k, 0)], fill=(120, 150, 255))
    rng = random.Random(5)
    for _ in range(26):
        x, y = rng.uniform(0, W) * k, rng.uniform(0, H) * k
        s = rng.uniform(6, 16) * k
        dr.polygon([(x, y - s), (x + s * 0.35, y - s * 0.35), (x + s, y),
                    (x + s * 0.35, y + s * 0.35), (x, y + s), (x - s * 0.35, y + s * 0.35),
                    (x - s, y), (x - s * 0.35, y - s * 0.35)], fill=(255, 255, 255))
    _save(img, path)


if __name__ == "__main__":
    import sys
    out = sys.argv[1] if len(sys.argv) > 1 else "work/assets8"
    import os
    os.makedirs(out, exist_ok=True)
    bg_hall(f"{out}/bg_hall.jpg")
    bg_pink(f"{out}/bg_pink.jpg")
    bg_cinema(f"{out}/bg_cinema.jpg")
    bg_night_clock(f"{out}/bg_night_clock.jpg")
    bg_night_city(f"{out}/bg_night_city.jpg")
    bg_endcard(f"{out}/bg_endcard.jpg")
    print("bgs done")
