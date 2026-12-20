# -*- coding: utf-8 -*-
"""hist_art.py — арт-библиотека «300 000 ЛЕТ» в стиле утверждённого черновика.
Плоский мультяш: толстые чёрные контуры, белые лица-овалы, жёлтая куртка Нина."""
import math, os
from PIL import Image, ImageDraw, ImageFont

SS = 2
W, H = 1280 * SS, 720 * SS
OUT = (26, 26, 26)
YEL = (246, 185, 59)          # куртка Нина
YEL_D = (222, 152, 32)
PANT = (58, 66, 80)
HAIR_N = (38, 49, 63)         # волосы Нина
FUR1 = (164, 118, 76)         # шкуры
FUR2 = (140, 98, 57)
FUR_L = (196, 152, 106)
SKIN_W = (255, 255, 255)
MOUTH_R = (176, 58, 46)

FONT_P = None
for p in ("work/fonts/RubikBold.ttf",):
    if os.path.exists(p):
        try: FONT_P = ImageFont.truetype(p, 40 * SS)
        except Exception: pass

def new(bg=(255, 255, 255)):
    im = Image.new("RGB", (W, H), bg)
    return im, ImageDraw.Draw(im)

def ell(d, box, fill, w=9):
    d.ellipse(box, fill=OUT, outline=OUT, width=w + 6)
    d.ellipse([box[0] + w * .4, box[1] + w * .4, box[2] - w * .4, box[3] - w * .4],
              fill=fill, outline=fill)

def poly(d, pts, fill, w=9):
    d.polygon(pts, fill=fill, outline=OUT)
    d.line(list(pts) + [pts[0]], fill=OUT, width=w, joint="curve")

def line(d, pts, w=9, col=OUT):
    d.line(pts, fill=col, width=w, joint="curve")

def face(d, cx, cy, s, look=(0, 0), mouth="smile", blush=False):
    """Белое овальное лицо с огромными глазами. s = ширина лица."""
    ell(d, (cx - s * .5, cy - s * .62, cx + s * .5, cy + s * .62), SKIN_W)
    ex, ey = s * .19, s * .16
    for sx in (-1, 1):
        exx = cx + sx * ex + look[0] * s * .04
        exy = cy - s * .12 + look[1] * s * .04
        ell(d, (exx - s * .16, exy - s * .19, exx + s * .16, exy + s * .19), SKIN_W)
        pr = s * .062
        ell(d, (exx + look[0] * s * .05 - pr, exy + look[1] * s * .05 - pr,
                exx + look[0] * s * .05 + pr, exy + look[1] * s * .05 + pr), (20, 20, 24))
        d.ellipse((exx + s * .02, exy - s * .12, exx + s * .09, exy - s * .05), fill=SKIN_W)
    # брови
    for sx in (-1, 1):
        bx = cx + sx * ex
        line(d, [(bx - s * .13, cy - s * .34), (bx + s * .13, cy - s * .37)], w=int(s * .05))
    # нос
    arc = [(cx + s * .015, cy - s * .02), (cx + s * .075, cy + s * .05), (cx + s * .01, cy + s * .07)]
    line(d, arc, w=int(s * .035))
    # рот
    if mouth == "smile":
        d.arc((cx - s * .17, cy + s * .12, cx + s * .17, cy + s * .34), 15, 165, fill=OUT, width=int(s * .05))
    elif mouth == "open":
        ell(d, (cx - s * .12, cy + s * .16, cx + s * .12, cy + s * .36), MOUTH_R, w=int(s * .04))
    elif mouth == "oh":
        ell(d, (cx - s * .07, cy + s * .18, cx + s * .07, cy + s * .32), MOUTH_R, w=int(s * .04))
    elif mouth == "flat":
        line(d, [(cx - s * .12, cy + s * .22), (cx + s * .12, cy + s * .22)], w=int(s * .05))

def hair_nin(d, cx, cy, s):
    """Тёмные всклокоченные волосы Нина."""
    pts = [(cx - s * .52, cy - s * .18), (cx - s * .55, cy - s * .52), (cx - s * .38, cy - s * .78),
           (cx - s * .30, cy - s * .95), (cx - s * .12, cy - s * .72), (cx + s * .02, cy - s * 1.02),
           (cx + s * .18, cy - s * .70), (cx + s * .36, cy - s * .92), (cx + s * .42, cy - s * .60),
           (cx + s * .56, cy - s * .48), (cx + s * .52, cy - s * .12), (cx + s * .38, cy - s * .38),
           (cx + s * .22, cy - s * .52), (cx, cy - s * .58), (cx - s * .24, cy - s * .5),
           (cx - s * .40, cy - s * .34)]
    poly(d, pts, HAIR_N)

def hair_ancient(d, cx, cy, s, col=FUR2):
    pts = []
    n = 14
    for i in range(n):
        a = math.pi * (0.85 + 1.3 * i / (n - 1))
        r = s * (0.62 if i % 2 == 0 else 0.74)
        pts.append((cx + r * math.cos(a), cy - s * .1 + r * math.sin(a)))
    pts += [(cx + s * .55, cy + s * .1), (cx - s * .55, cy + s * .1)]
    poly(d, pts, col)

def fur_body(d, cx, cy, s, kind="man", pose="stand"):
    """Тело в шкуре. cy — центр, s — масштаб (высота ~ 3s)."""
    coat = FUR1 if kind != "child" else FUR_L
    # ноги
    for sx in (-1, 1):
        poly(d, [(cx + sx * s * .12, cy + s * .8), (cx + sx * s * .3, cy + s * .8),
                 (cx + sx * s * .26, cy + s * 1.32), (cx + sx * s * .1, cy + s * 1.32)], coat)
        ell(d, (cx + sx * s * .10 - s * .12, cy + s * 1.24, cx + sx * s * .10 + s * .12, cy + s * 1.4), (60, 46, 36))
    # корпус со «рваным» краем
    pts = []
    n = 10
    for i in range(n):
        t = i / (n - 1)
        x = cx - s * .42 + s * .84 * t
        y = cy + s * .9 + (s * .1 if i % 2 else 0)
        pts.append((x, y))
    pts += [(cx + s * .5, cy - s * .35), (cx + s * .38, cy - s * .62),
            (cx - s * .38, cy - s * .62), (cx - s * .5, cy - s * .35)]
    poly(d, pts, coat)
    # рукава
    if pose == "warm":   # руки к огню
        for sx in (-1, 1):
            poly(d, [(cx + sx * s * .34, cy - s * .3), (cx + sx * s * .52, cy - s * .12),
                     (cx + sx * s * .3, cy + s * .12), (cx + sx * s * .16, cy - s * .06)], coat)
            ell(d, (cx + sx * s * .32 - s * .1, cy + s * .02, cx + sx * s * .32 + s * .1, cy + s * .2), SKIN_W)
    elif pose == "hold":  # держит копьё
        poly(d, [(cx - s * .5, cy - s * .3), (cx - s * .3, cy - s * .38),
                 (cx - s * .05, cy + s * .2), (cx - s * .26, cy + s * .3)], coat)
        ell(d, (cx - s * .16, cy + s * .12, cx + s * .04, cy + s * .32), SKIN_W)
    else:
        for sx in (-1, 1):
            poly(d, [(cx + sx * s * .38, cy - s * .35), (cx + sx * s * .52, cy - s * .1),
                     (cx + sx * s * .42, cy + s * .45), (cx + sx * s * .28, cy + s * .35)], coat)
            ell(d, (cx + sx * s * .36 - s * .09, cy + s * .38, cx + sx * s * .36 + s * .09, cy + s * .54), SKIN_W)

def ancient(img, d, cx, cy, s, kind="man", face_m="smile", pose="stand"):
    fur_body(d, cx, cy, s, kind, pose)
    hair_ancient(d, cx, cy - s * .62, s * .62, FUR2 if kind != "child" else FUR1)
    face(d, cx, cy - s * .55, s * .66, mouth=face_m)
    if kind == "man":
        # борода
        d.polygon([(cx - s * .3, cy - s * .3), (cx + s * .3, cy - s * .3),
                   (cx + s * .18, cy + s * .12), (cx - s * .18, cy + s * .12)], fill=FUR2)

def hand_up(d, x, y, s):
    ell(d, (x - s, y - s * 1.15, x + s, y + s * 1.15), SKIN_W)
    for i in (-1, 0, 1):
        ell(d, (x + i * s * .62 - s * .3, y - s * 1.62, x + i * s * .62 + s * .3, y - s * .72), SKIN_W)

def nin(img, d, cx, cy, s, pose="wave", look=(0, 0), mouth="smile", flip=False):
    """Нин-наблюдатель. s ~ высота головы. cy — центр головы."""
    if flip:
        img2 = Image.new("RGB", (W, H), (255, 0, 255))
        # дорого, лучше без flip — рисуем симметрично через параметр
    hb = s * 1.28   # масштаб тела
    # ноги (брюки)
    for sx in (-1, 1):
        poly(d, [(cx + sx * hb * .12, cy + s * .95), (cx + sx * hb * .34, cy + s * .95),
                 (cx + sx * hb * .3, cy + s * 2.05), (cx + sx * hb * .08, cy + s * 2.05)], PANT)
        ell(d, (cx + sx * hb * .14 - hb * .17, cy + s * 1.92, cx + sx * hb * .14 + hb * .17, cy + s * 2.16), (46, 52, 66))
    # корпус — куртка
    pts = [(cx - hb * .52, cy + s * .95), (cx + hb * .52, cy + s * .95),
           (cx + hb * .48, cy - s * .38), (cx + hb * .26, cy - s * .62),
           (cx - hb * .26, cy - s * .62), (cx - hb * .48, cy - s * .38)]
    poly(d, pts, YEL)
    # молния
    line(d, [(cx, cy - s * .5), (cx, cy + s * .92)], w=int(s * .045))
    # капюшон за головой
    ell(d, (cx - s * .62, cy - s * .3, cx + s * .62, cy + s * .55), YEL_D, w=10)
    face(d, cx, cy - s * .06, s, look=look, mouth=mouth)
    hair_nin(d, cx, cy - s * .06, s)
    # руки
    if pose == "wave":
        poly(d, [(cx + hb * .38, cy - s * .3), (cx + hb * .58, cy - s * .12),
                 (cx + hb * .74, cy - s * .95), (cx + hb * .52, cy - s * 1.05)], YEL)
        hand_up(d, cx + hb * .66, cy - s * 1.18, s * .3)
        poly(d, [(cx - hb * .5, cy - s * .28), (cx - hb * .32, cy - s * .32),
                 (cx - hb * .22, cy + s * .55), (cx - hb * .42, cy + s * .6)], YEL)
        ell(d, (cx - hb * .34 - s * .22, cy + s * .48, cx - hb * .34 + s * .22, cy + s * .9), SKIN_W)
    elif pose == "present":  # ладонь в сторону — «смотри»
        poly(d, [(cx - hb * .5, cy - s * .3), (cx - hb * .72, cy - s * .1),
                 (cx - hb * 1.05, cy - s * .28), (cx - hb * .84, cy - s * .5)], YEL)
        hand_up(d, cx - hb * 1.12, cy - s * .38, s * .3)
        poly(d, [(cx + hb * .38, cy - s * .3), (cx + hb * .56, cy - s * .12),
                 (cx + hb * .46, cy + s * .55), (cx + hb * .26, cy + s * .45)], YEL)
        ell(d, (cx + hb * .38 - s * .22, cy + s * .48, cx + hb * .38 + s * .22, cy + s * .9), SKIN_W)
    else:  # arms crossed / calm
        poly(d, [(cx - hb * .52, cy - s * .12), (cx + hb * .52, cy - s * .12),
                 (cx + hb * .5, cy + s * .12), (cx - hb * .5, cy + s * .12)], YEL_D)
        for sx in (-1, 1):
            poly(d, [(cx + sx * hb * .38, cy - s * .32), (cx + sx * hb * .56, cy - s * .12),
                     (cx + sx * hb * .46, cy + s * .18), (cx + sx * hb * .28, cy + s * .08)], YEL)

# ---------- фоны ----------
def sky(d, top=(214, 234, 248), bot=(238, 247, 252)):
    for y in range(0, H, 8):
        t = y / H
        col = tuple(int(top[i] + (bot[i] - top[i]) * t) for i in range(3))
        d.rectangle((0, y, W, y + 8), fill=col)

def cloud(d, x, y, s):
    for dx, dy, r in ((0, 0, 1.0), (s * .8, -s * .22, .72), (-s * .8, -s * .18, .68), (s * .25, -s * .5, .6)):
        ell(d, (x + dx - s * r, y + dy - s * .55 * r, x + dx + s * r, y + dy + s * .55 * r), (252, 252, 252), w=6)

def mountains(d, base_y, col=(183, 169, 154), snow=(240, 240, 240), amp=340):
    pts = [(0, base_y)]
    xs = [0, 260, 420, 640, 900, 1140, 1420, 1680, 1960, 2260, 2560]
    hs = [.2, .95, .5, 1.05, .45, .9, .35, 1.0, .55, .85, .3]
    for x, h in zip(xs, hs):
        pts.append((x * SS / 1, base_y - amp * h * SS / 1 * .5))
    pts += [(W, base_y), (W, H), (0, H)]
    poly(d, pts, col)
    # снежные шапки
    for x, h in zip(xs[1:-1], hs[1:-1]):
        if h > .7:
            px, py = x * SS, base_y - amp * h * .5 * SS
            poly(d, [(px, py), (px + 90 * SS, py + 120 * SS), (px - 90 * SS, py + 120 * SS)], snow)

def bg_valley():
    im, d = new()
    sky(d)
    cloud(d, 420 * SS, 120 * SS, 70 * SS)
    cloud(d, 1500 * SS, 90 * SS, 55 * SS)
    mountains(d, 330 * SS, (183, 169, 154), amp=280)
    # холм с травой
    poly(d, [(0, 400 * SS), (700 * SS, 330 * SS), (1300 * SS, 420 * SS), (W, 380 * SS), (W, H), (0, H)], (168, 184, 103))
    # река извивается
    river = [(1280 * SS, 380 * SS), (1100 * SS, 520 * SS), (1220 * SS, 660 * SS), (980 * SS, 820 * SS),
             (1120 * SS, 1000 * SS), (860 * SS, 1180 * SS), (1000 * SS, 1440 * SS)]
    for wdt, col in ((120, (127, 179, 213)), (96, (144, 198, 232))):
        for i in range(len(river) - 1):
            line(d, [river[i], river[i + 1]], w=wdt * SS // 2, col=col)
    # обрыв слева
    poly(d, [(0, 380 * SS), (360 * SS, 360 * SS), (420 * SS, 620 * SS), (300 * SS, 900 * SS),
             (360 * SS, 1200 * SS), (240 * SS, 1440 * SS), (0, 1440 * SS)], (140, 122, 100))
    poly(d, [(0, 360 * SS), (380 * SS, 344 * SS), (400 * SS, 420 * SS), (60 * SS, 460 * SS)], (110, 142, 71))
    # деревья и камни
    for x, y, s in ((760, 430, 40), (920, 470, 30), (1500, 420, 44), (1750, 480, 36), (620, 560, 26)):
        ell(d, ((x - s) * SS, (y - s * 1.6) * SS, (x + s) * SS, (y + s * .8) * SS), (120, 150, 76))
        line(d, [(x * SS, y * SS), (x * SS, (y + s * 1.2) * SS)], w=8, col=(90, 70, 50))
    return im, d

def bg_snow():
    im, d = new((234, 242, 248))
    mountains(d, 300 * SS, (201, 205, 212), snow=(250, 250, 252), amp=320)
    poly(d, [(0, 340 * SS), (W, 320 * SS), (W, H), (0, H)], (246, 248, 250))
    # сугробы
    for x, y, s in ((200, 480, 160), (900, 460, 200), (1700, 500, 180), (2300, 470, 150)):
        ell(d, ((x - s) * SS, (y - s * .3) * SS, (x + s) * SS, (y + s * .5) * SS), (252, 253, 255), w=6)
    # снежинки
    rs = __import__("random").Random(7)
    for _ in range(90):
        x, y, r = rs.randint(0, W), rs.randint(0, int(H * .75)), rs.randint(3, 8)
        d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 255))
    return im, d

def tent(d, cx, cy, s):
    poly(d, [(cx, cy - s), (cx + s * .95, cy + s * .6), (cx - s * .95, cy + s * .6)], FUR2)
    poly(d, [(cx, cy - s * .25), (cx + s * .38, cy + s * .6), (cx - s * .38, cy + s * .6)], (60, 40, 30))
    ell(d, (cx - s * .22, cy - s * 1.18, cx + s * .22, cy - s * .78), FUR1)

def fire(d, cx, cy, s):
    for pts, col in (
        ([(cx, cy - s), (cx + s * .55, cy + s * .55), (cx - s * .55, cy + s * .55)], (255, 140, 66)),
        ([(cx, cy - s * .55), (cx + s * .32, cy + s * .5), (cx - s * .32, cy + s * .5)], (255, 209, 102)),
        ([(cx, cy - s * .1), (cx + s * .16, cy + s * .42), (cx - s * .16, cy + s * .42)], (255, 240, 170))):
        poly(d, pts, col)
    for i in range(7):
        a = math.pi * (0.15 + 0.7 * i / 6)
        ell(d, (cx + math.cos(a) * s * .9 - s * .16, cy + s * .45 + math.sin(a) * s * .18 - s * .12,
                cx + math.cos(a) * s * .9 + s * .16, cy + s * .45 + math.sin(a) * s * .18 + s * .12), (150, 140, 132))

def bg_cave():
    im, d = new((92, 72, 58))
    # стены светлее к центру
    ell(d, (-600 * SS, -400 * SS, 1880 * SS, 1200 * SS), (128, 100, 78))
    ell(d, (-300 * SS, -150 * SS, 1580 * SS, 950 * SS), (156, 122, 94))
    poly(d, [(0, H), (0, 560 * SS), (W, 540 * SS), (W, H)], (110, 86, 66))
    # сталактиты
    for x, s in ((260, 60), (700, 44), (1400, 70), (2000, 50), (2380, 64)):
        poly(d, [(x * SS - s * SS // 2, 0), (x * SS + s * SS // 2, 0), (x * SS, (s * 2.2) * SS)], (128, 100, 78))
    return im, d

def bg_village():
    im, d = new()
    sky(d, (196, 222, 242), (226, 240, 250))
    cloud(d, 500 * SS, 110 * SS, 62 * SS)
    mountains(d, 260 * SS, (168, 178, 162), amp=200)
    poly(d, [(0, 300 * SS), (W, 290 * SS), (W, H), (0, H)], (206, 190, 148))
    # дома
    for hx, hs in ((340, 150), (900, 175), (1500, 160), (2100, 185)):
        hy = 340
        poly(d, [((hx - hs) * SS, hy * SS), ((hx + hs) * SS, hy * SS),
                 ((hx + hs) * SS, (hy + hs * 1.1) * SS), ((hx - hs) * SS, (hy + hs * 1.1) * SS)], (222, 205, 172))
        poly(d, [((hx - hs * 1.15) * SS, hy * SS), ((hx + hs * 1.15) * SS, hy * SS),
                 (hx * SS, (hy - hs * .95) * SS)], (166, 122, 82))
        poly(d, [((hx - hs * .22) * SS, (hy + hs * .35) * SS), ((hx + hs * .22) * SS, (hy + hs * .35) * SS),
                 ((hx + hs * .22) * SS, (hy + hs * 1.1) * SS), ((hx - hs * .22) * SS, (hy + hs * 1.1) * SS)], (110, 82, 58))
        ell(d, ((hx - hs * .55) * SS, (hy + hs * .12) * SS, (hx - hs * .22) * SS, (hy + hs * .55) * SS), (168, 210, 232))
        ell(d, ((hx + hs * .22) * SS, (hy + hs * .12) * SS, (hx + hs * .55) * SS, (hy + hs * .55) * SS), (168, 210, 232))
    # забор
    for x in range(60, 2500, 130):
        poly(d, [(x * SS, 470 * SS), ((x + 26) * SS, 470 * SS), ((x + 26) * SS, 560 * SS), (x * SS, 560 * SS)], (150, 112, 74))
    return im, d

# ---------- белые диаграммы ----------
def it_skull(d, cx, cy, s):
    ell(d, (cx - s, cy - s * 1.15, cx + s, cy + s * .75), (244, 239, 224))
    ell(d, (cx - s * .78, cy - s * .95, cx - s * .18, cy - s * .1), (30, 30, 34))
    ell(d, (cx + s * .18, cy - s * .95, cx + s * .78, cy - s * .1), (30, 30, 34))
    poly(d, [(cx - s * .16, cy + s * .05), (cx + s * .16, cy + s * .05), (cx, cy + s * .35)], (30, 30, 34))
    for i in range(5):
        x = cx - s * .5 + i * s * .25
        line(d, [(x, cy + s * .38), (x, cy + s * .72)], w=int(s * .09))
    line(d, [(cx - s * .55, cy + s * .38), (cx + s * .55, cy + s * .38)], w=int(s * .1))

def it_brain(d, cx, cy, s):
    ell(d, (cx - s, cy - s * .95, cx + s, cy + s * .7), (233, 154, 142))
    for dx in (-.5, 0, .5):
        d.arc((cx + dx * s - s * .5, cy - s * .8, cx + dx * s + s * .5, cy + s * .5), 100, 260, fill=(190, 100, 90), width=int(s * .1))
    poly(d, [(cx - s * .18, cy + s * .55), (cx + s * .18, cy + s * .55), (cx + s * .1, cy + s * 1.0), (cx - s * .1, cy + s * 1.0)], (214, 130, 118))

def it_stone(d, cx, cy, s):
    poly(d, [(cx - s, cy - s * .3), (cx - s * .55, cy - s * .85), (cx + s * .3, cy - s * .95),
             (cx + s * .95, cy - s * .35), (cx + s * .6, cy + s * .6), (cx - s * .5, cy + s * .55)], (156, 156, 158))
    poly(d, [(cx - s * .55, cy - s * .85), (cx + s * .3, cy - s * .95), (cx + s * .05, cy - s * .3), (cx - s * .5, cy - s * .18)], (182, 182, 184))
    line(d, [(cx - s * .5, cy - s * .18), (cx + s * .05, cy - s * .3), (cx + s * .4, cy + s * .3)], w=int(s * .07))

def network_scheme(d, cx, cy, s):
    nodes = [(cx - s * .9, cy - s * .3), (cx - s * .25, cy - s * .65), (cx + s * .35, cy - s * .35),
             (cx - s * .55, cy + s * .35), (cx + s * .15, cy + s * .55)]
    for i in range(len(nodes)):
        for j in range(i + 1, len(nodes)):
            if (i + j) % 2 == 0 or abs(i - j) == 1:
                line(d, [nodes[i], nodes[j]], w=int(s * .05), col=(70, 110, 180))
    for x, y in nodes:
        ell(d, (x - s * .17, y - s * .21, x + s * .17, y + s * .21), (88, 138, 200))
        ell(d, (x - s * .06, y - s * .13, x + s * .06, y - s * .005), (235, 244, 252))
        ell(d, (x - s * .1, y + s * .02, x + s * .1, y + s * .17), (235, 244, 252))
    out = (cx + s * .95, cy + s * .05)
    ell(d, (out[0] - s * .17, out[1] - s * .21, out[0] + s * .17, out[1] + s * .21), (170, 170, 170))
    line(d, [(cx + s * .52, cy - s * .3), out], w=int(s * .04), col=(120, 120, 120))
    line(d, [(out[0] - s * .12, out[1] - s * .12), (out[0] + s * .12, out[1] + s * .12)], w=int(s * .07), col=(210, 40, 40))
    line(d, [(out[0] + s * .12, out[1] - s * .12), (out[0] - s * .12, out[1] + s * .12)], w=int(s * .07), col=(210, 40, 40))

def climate_zigzag(d, cx, cy, s):
    pts = [(cx - s * 1.2, cy), (cx - s * .9, cy - s * .55), (cx - s * .6, cy + s * .3),
           (cx - s * .3, cy - s * .6), (cx, cy + s * .25), (cx + s * .3, cy - s * .55),
           (cx + s * .6, cy + s * .3), (cx + s * .9, cy - s * .5), (cx + s * 1.2, cy + s * .1)]
    line(d, pts, w=int(s * .1), col=(44, 62, 96))
    # солнце
    sx, sy = cx + s * .3, cy - s * .95
    ell(d, (sx - s * .18, sy - s * .3, sx + s * .18, sy + s * .3), (255, 190, 40))
    for i in range(8):
        a = i * math.pi / 4
        line(d, [(sx + math.cos(a) * s * .32, sy + math.sin(a) * s * .42),
                 (sx + math.cos(a) * s * .5, sy + math.sin(a) * s * .64)], w=int(s * .05), col=(255, 190, 40))
    # снежинка
    fx, fy = cx - s * .6, cy + s * .75
    for i in range(6):
        a = i * math.pi / 3
        line(d, [(fx, fy), (fx + math.cos(a) * s * .3, fy + math.sin(a) * s * .3)], w=int(s * .05), col=(120, 170, 220))

if __name__ == "__main__":
    os.makedirs("work/assets_hist", exist_ok=True)
    # фон-долина
    im, d = bg_valley()
    ancient(im, d, 420 * SS, 520 * SS, 150 * SS, "man", "oh", "stand")
    nin(im, d, 980 * SS, 520 * SS, 150 * SS, "wave")
    im.resize((1280, 720)).save("work/assets_hist/sc_valley.jpg", quality=92)
    # снежный лагерь
    im, d = bg_snow()
    tent(d, 1150 * SS, 500 * SS, 260 * SS)
    fire(d, 950 * SS, 580 * SS, 90 * SS)
    ancient(im, d, 520 * SS, 560 * SS, 130 * SS, "man", "flat", "warm")
    ancient(im, d, 780 * SS, 570 * SS, 125 * SS, "man", "flat", "warm")
    ancient(im, d, 640 * SS, 610 * SS, 95 * SS, "child", "oh", "warm")
    nin(im, d, 230 * SS, 520 * SS, 145 * SS, "present")
    im.resize((1280, 720)).save("work/assets_hist/sc_snow.jpg", quality=92)
    # пещера
    im, d = bg_cave()
    fire(d, 620 * SS, 600 * SS, 110 * SS)
    ancient(im, d, 380 * SS, 540 * SS, 150 * SS, "man", "smile", "warm")
    nin(im, d, 1020 * SS, 520 * SS, 150 * SS, "present", mouth="open")
    im.resize((1280, 720)).save("work/assets_hist/sc_cave.jpg", quality=92)
    # деревня
    im, d = bg_village()
    ancient(im, d, 380 * SS, 560 * SS, 135 * SS, "man", "smile", "hold")
    ancient(im, d, 760 * SS, 570 * SS, 130 * SS, "man", "oh", "stand")
    nin(im, d, 1050 * SS, 530 * SS, 145 * SS, "wave")
    im.resize((1280, 720)).save("work/assets_hist/sc_village.jpg", quality=92)
    # белые диаграммы
    for name, fn in (("sl_skullbrain", lambda d: (it_skull(d, 430 * SS, 380 * SS, 115 * SS),
                                                  it_brain(d, 680 * SS, 350 * SS, 105 * SS),
                                                  it_stone(d, 930 * SS, 380 * SS, 100 * SS))),
                     ("sl_network", lambda d: network_scheme(d, 640 * SS, 360 * SS, 330 * SS)),
                     ("sl_climate", lambda d: climate_zigzag(d, 640 * SS, 380 * SS, 260 * SS))):
        im, d = new()
        fn(d)
        im.resize((1280, 720)).save(f"work/assets_hist/{name}.jpg", quality=92)
    # QC-контактный лист
    names = ["sc_valley", "sc_snow", "sc_cave", "sc_village", "sl_skullbrain", "sl_network", "sl_climate"]
    g = Image.new("RGB", (1280 // 2 * 2, 720 // 2 * 4), (20, 20, 20))
    for i, n in enumerate(names):
        g.paste(Image.open(f"work/assets_hist/{n}.jpg").resize((640, 360)), ((i % 2) * 640, (i // 2) * 360))
    g.save("work/frames7/analyze/hist/qc_art1.jpg", quality=90) if os.path.isdir("work/frames7/analyze/hist") else (
        os.makedirs("work/frames7/analyze/hist") or g.save("work/frames7/analyze/hist/qc_art1.jpg", quality=90))
    print("assets_hist ok")
