# -*- coding: utf-8 -*-
"""hist_art2.py — вторая партия сцен «300 000 ЛЕТ» (предметы, ремёсла, финал)."""
import os
from PIL import Image
from hist_art import *  # noqa

def it_bow(d, cx, cy, s):
    d.arc((cx - s * .9, cy - s * 1.1, cx + s * .5, cy + s * 1.1), 280, 80, fill=OUT, width=int(s * .12))
    line(d, [(cx + s * .28, cy - s * 1.02), (cx + s * .28, cy + s * 1.02)], w=int(s * .05), col=(200, 180, 150))

def it_spear(d, cx, cy, s):
    line(d, [(cx - s * .25, cy + s * 1.15), (cx + s * .15, cy - s * .75)], w=int(s * .12), col=(146, 108, 72))
    poly(d, [(cx + s * .15, cy - s * 1.25), (cx + s * .42, cy - s * .62), (cx - s * .08, cy - s * .72)], (130, 130, 134))
    for t in (.25, .45):
        line(d, [(cx - s * .25 + s * .4 * t - s * .1, cy + s * 1.15 - s * 1.9 * t),
                 (cx - s * .25 + s * .4 * t + s * .12, cy + s * 1.15 - s * 1.9 * t + s * .08)], w=int(s * .05), col=(220, 200, 170))

def it_flute(d, cx, cy, s):
    poly(d, [(cx - s * .85, cy - s * .16), (cx + s * .85, cy - s * .16),
             (cx + s * .85, cy + s * .16), (cx - s * .85, cy + s * .16)], (226, 208, 172))
    for i in range(4):
        ell(d, (cx - s * .5 + i * s * .32 - s * .07, cy - s * .07, cx - s * .5 + i * s * .32 + s * .07, cy + s * .07), (60, 48, 36))

def it_necklace(d, cx, cy, s):
    d.arc((cx - s * .75, cy - s * .85, cx + s * .75, cy + s * .85), 15, 165, fill=OUT, width=int(s * .07))
    import math as m
    for i in range(7):
        a = m.pi * (0.18 + 0.64 * i / 6)
        x, y = cx + m.cos(a) * s * .72, cy + s * .06 + m.sin(a) * s * .78
        ell(d, (x - s * .12, y - s * .12, x + s * .12, y + s * .12), (198, 96, 72) if i % 2 else (238, 226, 200))
    poly(d, [(cx - s * .1, cy + s * .72), (cx + s * .1, cy + s * .72), (cx, cy + s * 1.05)], (238, 226, 200))

def it_hut(d, cx, cy, s):
    poly(d, [(cx - s * .8, cy + s * .6), (cx + s * .8, cy + s * .6), (cx, cy - s * .8)], (166, 122, 82))
    poly(d, [(cx - s * .55, cy + s * .6), (cx + s * .55, cy + s * .6),
             (cx + s * .55, cy - s * .05), (cx - s * .55, cy - s * .05)], (120, 88, 58))
    poly(d, [(cx - s * .16, cy + s * .6), (cx + s * .16, cy + s * .6),
             (cx + s * .16, cy + s * .12), (cx - s * .16, cy + s * .12)], (70, 50, 34))

def it_house(d, cx, cy, s):
    poly(d, [(cx - s * .85, cy + s * .65), (cx + s * .85, cy + s * .65),
             (cx + s * .85, cy - s * .12), (cx - s * .85, cy - s * .12)], (222, 205, 172))
    poly(d, [(cx - s * 1.0, cy - s * .12), (cx + s * 1.0, cy - s * .12), (cx, cy - s * .95)], (166, 122, 82))
    poly(d, [(cx - s * .18, cy + s * .65), (cx + s * .18, cy + s * .65),
             (cx + s * .18, cy + s * .1), (cx - s * .18, cy + s * .1)], (110, 82, 58))
    ell(d, (cx + s * .32, cy - s * .02, cx + s * .62, cy + s * .32), (168, 210, 232))
    poly(d, [(cx + s * .5, cy - s * .95), (cx + s * .72, cy - s * .95),
             (cx + s * .72, cy - s * .5), (cx + s * .5, cy - s * .5)], (186, 140, 100))

def it_wheat(d, cx, cy, s):
    line(d, [(cx, cy + s * 1.1), (cx, cy - s * .6)], w=int(s * .09), col=(186, 148, 78))
    for i in range(5):
        y = cy - s * .55 + i * s * .3
        for sx in (-1, 1):
            ell(d, (cx + sx * s * .1 - s * .12, y - s * .16, cx + sx * s * .1 + s * .12, y + s * .16), (214, 178, 96))

def it_pot(d, cx, cy, s):
    d.arc((cx - s * .55, cy - s * 1.05, cx + s * .55, cy - s * .45), 180, 360, fill=OUT, width=int(s * .1))
    poly(d, [(cx - s * .55, cy - s * .75), (cx + s * .55, cy - s * .75),
             (cx + s * .72, cy + s * .55), (cx - s * .72, cy + s * .55)], (196, 130, 88))
    ell(d, (cx - s * .38, cy - s * .25, cx + s * .38, cy + s * .25), (216, 152, 106))
    line(d, [(cx - s * .5, cy + s * .05), (cx + s * .5, cy + s * .05)], w=int(s * .07), col=(150, 92, 60))

def it_flint(d, cx, cy, s):
    poly(d, [(cx - s * .55, cy + s * .9), (cx - s * .75, cy - s * .35), (cx - s * .15, cy - s * 1.0),
             (cx + s * .55, cy - s * .55), (cx + s * .65, cy + s * .5), (cx + s * .1, cy + s * .95)], (62, 62, 68))
    poly(d, [(cx - s * .15, cy - s * 1.0), (cx + s * .55, cy - s * .55), (cx + s * .12, cy - s * .1)], (92, 92, 100))

def it_shell(d, cx, cy, s):
    d.pieslice((cx - s * .85, cy - s * .85, cx + s * .85, cy + s * .85), 180, 360, fill=(238, 222, 196), outline=OUT, width=int(s * .1))
    import math as m
    for i in range(5):
        a = m.pi * (0.15 + 0.7 * i / 4)
        line(d, [(cx, cy), (cx + m.cos(a) * s * .72, cy - m.sin(a) * s * .72)], w=int(s * .06))

def it_copper(d, cx, cy, s):
    poly(d, [(cx - s * .8, cy + s * .5), (cx - s * .6, cy - s * .55), (cx + s * .1, cy - s * .9),
             (cx + s * .8, cy - s * .2), (cx + s * .55, cy + s * .7), (cx - s * .25, cy + s * .85)], (110, 142, 130))
    poly(d, [(cx - s * .25, cy + s * .85), (cx + s * .55, cy + s * .7), (cx + s * .8, cy - s * .2), (cx + s * .15, cy + s * .2)], (160, 100, 70))
    poly(d, [(cx - s * .6, cy - s * .55), (cx + s * .1, cy - s * .9), (cx + s * .2, cy - s * .1)], (140, 172, 158))

def it_scroll(d, cx, cy, s):
    poly(d, [(cx - s * .5, cy - s * .75), (cx + s * .5, cy - s * .75), (cx + s * .5, cy + s * .75), (cx - s * .5, cy + s * .75)], (238, 226, 198))
    for i in range(5):
        line(d, [(cx - s * .32, cy - s * .5 + i * s * .26), (cx + s * .32, cy - s * .5 + i * s * .26)], w=int(s * .05), col=(130, 110, 80))
    for sx in (-1, 1):
        ell(d, (cx + sx * s * .5 - s * .18, cy - s * .95, cx + sx * s * .5 + s * .18, cy - s * .55), (196, 172, 130))
        ell(d, (cx + sx * s * .5 - s * .18, cy + s * .55, cx + sx * s * .5 + s * .18, cy + s * .95), (196, 172, 130))

def it_book(d, cx, cy, s):
    poly(d, [(cx - s * .85, cy - s * .62), (cx, cy - s * .45), (cx, cy + s * .68), (cx - s * .85, cy + s * .5)], (122, 62, 54))
    poly(d, [(cx, cy - s * .45), (cx + s * .85, cy - s * .62), (cx + s * .85, cy + s * .5), (cx, cy + s * .68)], (146, 78, 66))
    for i in range(4):
        line(d, [(cx - s * .72, cy - s * .28 + i * s * .22), (cx - s * .12, cy - s * .18 + i * s * .22)], w=int(s * .045), col=(232, 222, 200))
        line(d, [(cx + s * .12, cy - s * .18 + i * s * .22), (cx + s * .72, cy - s * .28 + i * s * .22)], w=int(s * .045), col=(232, 222, 200))

def it_quill(d, cx, cy, s):
    poly(d, [(cx - s * .12, cy + s * .95), (cx + s * .05, cy + s * .75), (cx + s * .55, cy - s * .95),
             (cx + s * .18, cy - s * .75), (cx - s * .25, cy + s * .55)], (240, 238, 230))
    line(d, [(cx - s * .18, cy + s * 1.05), (cx + s * .02, cy + s * .78)], w=int(s * .08), col=(70, 60, 50))

def it_gear(d, cx, cy, s):
    import math as m
    n = 12
    pts = []
    for i in range(n * 2):
        a = i * m.pi / n
        r = s if i % 2 == 0 else s * .78
        pts.append((cx + m.cos(a) * r, cy + m.sin(a) * r))
    poly(d, pts, (150, 150, 156))
    ell(d, (cx - s * .35, cy - s * .35, cx + s * .35, cy + s * .35), (230, 230, 236))
    ell(d, (cx - s * .18, cy - s * .18, cx + s * .18, cy + s * .18), (120, 120, 126))
    d.pieslice((cx - s * .58, cy - s * .58, cx + s * .58, cy + s * .58), 210, 270, fill=(190, 70, 60))

def it_knife(d, cx, cy, s):
    poly(d, [(cx - s * .1, cy + s * 1.0), (cx + s * .12, cy + s * 1.0),
             (cx + s * .12, cy + s * .25), (cx - s * .1, cy + s * .25)], (110, 78, 52))
    poly(d, [(cx - s * .13, cy + s * .3), (cx + s * .15, cy + s * .3),
             (cx + s * .28, cy - s * 1.0), (cx - s * .18, cy - s * .55)], (182, 186, 196))
    poly(d, [(cx + s * .02, cy + s * .28), (cx + s * .15, cy + s * .3),
             (cx + s * .28, cy - s * 1.0), (cx + s * .1, cy - s * .6)], (216, 220, 228))

def arrow(d, x1, y1, x2, y2, col=(90, 140, 200)):
    line(d, [(x1, y1), (x2, y2)], w=int(abs(y2 - y1) * .06 + 14), col=col)
    import math as m
    a = m.atan2(y2 - y1, x2 - x1)
    poly(d, [(x2, y2), (x2 - 60 * m.cos(a - .5), y2 - 60 * m.sin(a - .5)),
             (x2 - 60 * m.cos(a + .5), y2 - 60 * m.sin(a + .5))], col)

def city_skyline(d, base_y):
    xs = 200
    import random as r
    rs = r.Random(11)
    for i in range(14):
        w = rs.randint(60, 130); h = rs.randint(180, 480)
        x = xs + i * 175
        poly(d, [(x * SS, (base_y - h) * SS), ((x + w) * SS, (base_y - h) * SS),
                 ((x + w) * SS, base_y * SS), (x * SS, base_y * SS)], (148, 176, 202))
        for wy in range(base_y - h + 30, base_y - 40, 46):
            for wx in range(x + 14, x + w - 20, 34):
                d.rectangle((wx * SS, wy * SS, (wx + 16) * SS, (wy + 22) * SS), fill=(196, 220, 240))

if __name__ == "__main__":
    os.makedirs("work/assets_hist", exist_ok=True)
    # слайд «изобретения»
    im, d = new()
    it_bow(d, 330 * SS, 380 * SS, 160 * SS)
    it_spear(d, 620 * SS, 380 * SS, 150 * SS)
    it_flute(d, 900 * SS, 380 * SS, 130 * SS)
    it_necklace(d, 1130 * SS, 370 * SS, 150 * SS)
    im.resize((1280, 720)).save("work/assets_hist/sl_invent.jpg", quality=92)
    # слайд «цепочка: дом+хлеб+горшок»
    im, d = new()
    it_hut(d, 300 * SS, 340 * SS, 150 * SS)
    arrow(d, 470 * SS, 380 * SS, 560 * SS, 380 * SS)
    it_house(d, 720 * SS, 340 * SS, 150 * SS)
    it_wheat(d, 640 * SS, 620 * SS, 120 * SS)
    it_pot(d, 1080 * SS, 380 * SS, 150 * SS)
    im.resize((1280, 720)).save("work/assets_hist/sl_chain.jpg", quality=92)
    # слайд «материалы»
    im, d = new()
    it_flint(d, 380 * SS, 380 * SS, 150 * SS)
    it_shell(d, 700 * SS, 380 * SS, 130 * SS)
    it_copper(d, 1020 * SS, 380 * SS, 150 * SS)
    im.resize((1280, 720)).save("work/assets_hist/sl_materials.jpg", quality=92)
    # слайд «письмо»
    im, d = new()
    it_scroll(d, 380 * SS, 380 * SS, 150 * SS)
    arrow(d, 560 * SS, 380 * SS, 660 * SS, 380 * SS)
    it_book(d, 850 * SS, 380 * SS, 140 * SS)
    it_quill(d, 1120 * SS, 370 * SS, 140 * SS)
    im.resize((1280, 720)).save("work/assets_hist/sl_writing.jpg", quality=92)
    # слайд «механизм»
    im, d = new()
    it_gear(d, 640 * SS, 370 * SS, 210 * SS)
    im.resize((1280, 720)).save("work/assets_hist/sl_gear.jpg", quality=92)
    # мастерская керамики
    im, d = new((150, 118, 90))
    ell(d, (-400 * SS, -300 * SS, 1700 * SS, 1100 * SS), (172, 138, 104))
    poly(d, [(0, H), (0, 520 * SS), (W, 500 * SS), (W, H)], (132, 100, 74))
    # печь
    poly(d, [(560 * SS, 520 * SS), (1040 * SS, 520 * SS), (1040 * SS, 260 * SS), (800 * SS, 140 * SS), (560 * SS, 260 * SS)], (196, 130, 88))
    ell(d, (700 * SS, 320 * SS, 900 * SS, 520 * SS), (60, 40, 28))
    fire(d, 800 * SS, 460 * SS, 60 * SS)
    for px, py, ps in ((420, 520, 40), (380, 460, 32), (1120, 520, 44), (1180, 450, 30)):
        it_pot(d, px * SS, py * SS, ps * SS)
    ancient(im, d, 300 * SS, 500 * SS, 130 * SS, "man", "smile", "hold")
    nin(im, d, 1150 * SS, 460 * SS, 130 * SS, "present")
    im.resize((1280, 720)).save("work/assets_hist/sc_workshop.jpg", quality=92)
    # пещера с росписью + учитель
    im, d = bg_cave()
    # наскальные рисунки
    for x, y, s in ((380, 260, 60), (560, 220, 46), (720, 280, 52), (480, 340, 40)):
        d.arc(((x - s) * SS, (y - s) * SS, (x + s) * SS, (y + s) * SS), 200, 340, fill=(160, 70, 50), width=14)
        line(d, [((x - s * .5) * SS, (y + s * .3) * SS), ((x - s * .8) * SS, (y + s * .8) * SS)], w=12, col=(160, 70, 50))
        line(d, [((x + s * .5) * SS, (y + s * .3) * SS), ((x + s * .8) * SS, (y + s * .8) * SS)], w=12, col=(160, 70, 50))
        line(d, [((x - s * .9) * SS, (y - s * .2) * SS), ((x - s * 1.3) * SS, (y - s * .7) * SS)], w=12, col=(160, 70, 50))
        line(d, [((x + s * .9) * SS, (y - s * .2) * SS), ((x + s * 1.3) * SS, (y - s * .7) * SS)], w=12, col=(160, 70, 50))
    fire(d, 420 * SS, 600 * SS, 100 * SS)
    ancient(im, d, 720 * SS, 520 * SS, 145 * SS, "man", "smile", "hold")
    ancient(im, d, 920 * SS, 590 * SS, 105 * SS, "child", "oh", "stand")
    nin(im, d, 1180 * SS, 500 * SS, 135 * SS, "present", mouth="oh")
    im.resize((1280, 720)).save("work/assets_hist/sc_caveart.jpg", quality=92)
    # финал: кузнец + город
    im, d = bg_village()
    city_skyline(d, 330)
    poly(d, [(0, 300 * SS), (W, 290 * SS), (W, H), (0, H)], (206, 190, 148))
    for hx, hs in ((300, 140), (760, 155)):
        hy = 360
        poly(d, [((hx - hs) * SS, hy * SS), ((hx + hs) * SS, hy * SS),
                 ((hx + hs) * SS, (hy + hs * 1.1) * SS), ((hx - hs) * SS, (hy + hs * 1.1) * SS)], (222, 205, 172))
        poly(d, [((hx - hs * 1.15) * SS, hy * SS), ((hx + hs * 1.15) * SS, hy * SS),
                 (hx * SS, (hy - hs * .95) * SS)], (166, 122, 82))
    ancient(im, d, 380 * SS, 545 * SS, 140 * SS, "man", "smile", "hold")
    it_knife(d, 560 * SS, 480 * SS, 90 * SS)
    nin(im, d, 1020 * SS, 520 * SS, 150 * SS, "present", mouth="open")
    im.resize((1280, 720)).save("work/assets_hist/sc_forgecity.jpg", quality=92)
    # QC
    names = ["sl_invent", "sl_chain", "sl_materials", "sl_writing", "sl_gear",
             "sc_workshop", "sc_caveart", "sc_forgecity"]
    g = Image.new("RGB", (640 * 2, 360 * 4), (20, 20, 20))
    for i, n in enumerate(names):
        g.paste(Image.open(f"work/assets_hist/{n}.jpg").resize((640, 360)), ((i % 2) * 640, (i // 2) * 360))
    g.save("work/frames7/analyze/hist/qc_art2.jpg", quality=90)
    print("assets_hist2 ok")
