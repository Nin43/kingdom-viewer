# -*- coding: utf-8 -*-
"""hist_art3.py — финальные кадры «300 000 ЛЕТ» (крупные планы, титр, путь)."""
import os
from PIL import Image
from hist_art import *

def big_fire(d, cx, cy, s):
    """Крупный костёр: поленья + языки пламени."""
    for ang, ln in ((0.3, 1.6), (-0.3, 1.6), (0.05, 1.8)):
        poly(d, [(cx - s * ln * .6, cy + s * .8), (cx + s * ln * .6, cy + s * .8),
                 (cx + s * ln * .5, cy + s * .55), (cx - s * ln * .5, cy + s * .55)], (120, 84, 52))
    for pts, col in (
        ([(cx, cy - s * 1.5), (cx + s * .8, cy + s * .5), (cx - s * .8, cy + s * .5)], (255, 120, 40)),
        ([(cx + s * .12, cy - s * .95), (cx + s * .55, cy + s * .45), (cx - s * .35, cy + s * .45)], (255, 180, 60)),
        ([(cx - s * .1, cy - s * .5), (cx + s * .28, cy + s * .38), (cx - s * .4, cy + s * .38)], (255, 226, 110))):
        poly(d, pts, col)

def blizzard_fig(d, cx, cy, s):
    """Фигура в бурю: полузасыпанный снегом."""
    poly(d, [(cx - s * .55, cy + s * 1.1), (cx + s * .55, cy + s * 1.1),
             (cx + s * .42, cy - s * .5), (cx - s * .42, cy - s * .5)], FUR2)
    ell(d, (cx - s * .38, cy - s * 1.15, cx + s * .38, cy - s * .35), FUR1)
    face(d, cx, cy - s * .62, s * .52, mouth="flat")

if __name__ == "__main__":
    os.makedirs("work/assets_hist", exist_ok=True)
    # 1. титр «300 000 ЛЕТ» (как в оригинале — плашка поверх склона)
    im, d = bg_valley()
    ancient(im, d, 420 * SS, 520 * SS, 150 * SS, "man", "oh", "stand")
    nin(im, d, 980 * SS, 520 * SS, 150 * SS, "wave")
    d.rectangle((700 * SS, 60 * SS, 1210 * SS, 190 * SS), fill=(255, 255, 255), outline=OUT, width=12)
    if FONT_P:
        d.text((955 * SS, 125 * SS), "300 000 ЛЕТ", font=FONT_P, fill=OUT, anchor="mm")
    else:
        d.text((955 * SS, 110 * SS), "300 000 ЛЕТ", fill=OUT, anchor="mm")
    im.resize((1280, 720)).save("work/assets_hist/sc_title.jpg", quality=92)
    # 2. крупный план рубила
    im, d = new((238, 234, 226))
    it = None
    from hist_art import poly as _p
    poly(d, [(500 * SS, 620 * SS), (420 * SS, 340 * SS), (620 * SS, 160 * SS),
             (900 * SS, 220 * SS), (1000 * SS, 480 * SS), (820 * SS, 660 * SS)], (140, 140, 146))
    poly(d, [(620 * SS, 160 * SS), (900 * SS, 220 * SS), (760 * SS, 320 * SS), (560 * SS, 280 * SS)], (176, 176, 182))
    for i, (x, y) in enumerate(((300, 700), (1050, 680), (420, 760), (1150, 740))):
        poly(d, [((x - 40) * SS, y * SS), ((x + 30) * SS, (y - 50) * SS),
                 ((x + 60) * SS, (y + 30) * SS), (x * SS, (y + 50) * SS)], (120, 120, 126))
    im.resize((1280, 720)).save("work/assets_hist/sc_rubilo.jpg", quality=92)
    # 3. крупный костёр ночью
    im, d = bg_cave()
    big_fire(d, 640 * SS, 560 * SS, 170 * SS)
    ancient(im, d, 300 * SS, 560 * SS, 130 * SS, "man", "flat", "warm")
    ancient(im, d, 1000 * SS, 570 * SS, 125 * SS, "man", "flat", "warm")
    im.resize((1280, 720)).save("work/assets_hist/sc_fire.jpg", quality=92)
    # 4. метель
    im, d = bg_snow()
    import random as r
    rs = r.Random(3)
    for _ in range(140):
        x, y = rs.randint(0, W), rs.randint(0, H)
        line(d, [(x, y), (x + rs.randint(40, 120), y + rs.randint(20, 60))], w=6, col=(255, 255, 255))
    blizzard_fig(d, 460 * SS, 520 * SS, 150 * SS)
    blizzard_fig(d, 760 * SS, 550 * SS, 130 * SS)
    nin(im, d, 1100 * SS, 500 * SS, 145 * SS, "calm", mouth="flat")
    im.resize((1280, 720)).save("work/assets_hist/sc_blizzard.jpg", quality=92)
    # 5. караван в пути (склон)
    im, d = bg_valley()
    for x, s, k in ((300, 110, "man"), (520, 105, "man"), (740, 120, "man")):
        ancient(im, d, x * SS, 560 * SS, s * SS, k, "flat", "hold")
    nin(im, d, 1060 * SS, 520 * SS, 145 * SS, "present")
    im.resize((1280, 720)).save("work/assets_hist/sc_caravan.jpg", quality=92)
    # 6. рынок (стол + обмен)
    im, d = bg_village()
    poly(d, [(360 * SS, 620 * SS), (900 * SS, 620 * SS), (900 * SS, 700 * SS), (360 * SS, 700 * SS)], (150, 112, 74))
    from hist_art2 import it_pot, it_wheat, it_shell
    it_pot(d, 500 * SS, 540 * SS, 70 * SS)
    it_wheat(d, 660 * SS, 520 * SS, 70 * SS)
    it_shell(d, 800 * SS, 560 * SS, 55 * SS)
    ancient(im, d, 320 * SS, 520 * SS, 130 * SS, "man", "smile", "hold")
    ancient(im, d, 1000 * SS, 530 * SS, 135 * SS, "man", "oh", "stand")
    nin(im, d, 1250 * SS // 2, 545 * SS, 120 * SS, "present")
    im.resize((1280, 720)).save("work/assets_hist/sc_market.jpg", quality=92)
    # 7. дом крупно (первые стены)
    im, d = bg_village()
    poly(d, [(330 * SS, 640 * SS), (950 * SS, 640 * SS), (950 * SS, 260 * SS), (330 * SS, 260 * SS)], (222, 205, 172))
    poly(d, [(280 * SS, 260 * SS), (1000 * SS, 260 * SS), (640 * SS, 60 * SS)], (166, 122, 82))
    poly(d, [(560 * SS, 640 * SS), (720 * SS, 640 * SS), (720 * SS, 380 * SS), (560 * SS, 380 * SS)], (110, 82, 58))
    ell(d, (400 * SS, 330 * SS, 520 * SS, 450 * SS), (168, 210, 232))
    ell(d, (760 * SS, 330 * SS, 880 * SS, 450 * SS), (168, 210, 232))
    ancient(im, d, 1130 * SS, 545 * SS, 140 * SS, "man", "smile", "stand")
    nin(im, d, 180 * SS, 520 * SS, 140 * SS, "present")
    im.resize((1280, 720)).save("work/assets_hist/sc_house.jpg", quality=92)
    # 8. ночь: семья в пещере
    im, d = bg_cave()
    fire(d, 640 * SS, 620 * SS, 120 * SS)
    ancient(im, d, 380 * SS, 560 * SS, 140 * SS, "man", "flat", "warm")
    ancient(im, d, 620 * SS, 600 * SS, 110 * SS, "child", "flat", "warm")
    ancient(im, d, 880 * SS, 565 * SS, 135 * SS, "man", "flat", "warm")
    im.resize((1280, 720)).save("work/assets_hist/sc_family.jpg", quality=92)
    names = ["sc_title", "sc_rubilo", "sc_fire", "sc_blizzard", "sc_caravan", "sc_market", "sc_house", "sc_family"]
    g = Image.new("RGB", (640 * 2, 360 * 4), (20, 20, 20))
    for i, n in enumerate(names):
        g.paste(Image.open(f"work/assets_hist/{n}.jpg").resize((640, 360)), ((i % 2) * 640, (i // 2) * 360))
    g.save("work/frames7/analyze/hist/qc_art3.jpg", quality=90)
    print("assets_hist3 ok")
