# -*- coding: utf-8 -*-
"""farm9.py — smooth flat-cartoon farm panoramas for the «Ферма деда» reel (v9b).
Style: casual mobile-game art (flat shapes, soft shading, rounded forms) like the original.
Panoramas drawn at 960x1706 logical, stored at x2 (1920x3412) for camera crops."""
import os
from PIL import Image, ImageDraw

SS = 2
LW, LH = 960, 1706
OUT = "work/assets9"
os.makedirs(OUT, exist_ok=True)

def C(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))

P = dict(
    sky_top=C("7ec8f7"), sky_low=C("bfe6fb"), cloud=C("ffffff"),
    hill_far=C("8fd08a"), hill_near=C("6cbf6e"),
    grass=C("7cc86a"), grass_d=C("68b458"), grass_dd=C("57a24a"),
    soil=C("a9764e"), soil_d=C("8f5f3d"),
    weed=C("b7a95e"), weed_d=C("9a8f4c"),
    wall=C("f2e6c8"), wall_d=C("d9c9a4"), roof=C("c9603f"), roof_d=C("a84c31"),
    roof_broken=C("8d6a52"), tarp=C("7fa8c9"),
    wood=C("b98c5c"), wood_d=C("96693f"), wood_dd=C("6f4a2a"),
    barn=C("c9a06e"), barn_d=C("a87f52"),
    tree_dark=C("4f9e52"), tree=C("63b862"), tree_lite=C("7fce78"),
    cherry=C("f2a7c3"), cherry_d=C("e089ab"),
    trunk=C("8a5f3c"),
    red=C("d8503f"), red_d=C("b23e2f"),
    orange=C("e8862f"), orange_d=C("c96f21"),
    win=C("bfe3f2"), win_d=C("9fc9dd"), white=C("ffffff"), cream=C("f7efdd"),
    dark=C("3a3226"),
    fence=C("cfd6dc"), fence_d=C("aab4bd"),
    night_sky=C("1d2a52"), night_low=C("2c3d6e"), moon=C("f7f0c8"),
    fox=C("e07b39"), fox_d=C("c2652a"),
    yellow=C("ffd23f"), green_pill=C("2f9e44"),
)

def rr(d, x, y, w, h, r, fill):
    d.rounded_rectangle([x, y, x+w, y+h], radius=r, fill=fill)

def cloud(d, x, y, s=1.0):
    for dx, dy, w, h in [(0, 10, 120, 34), (26, 0, 66, 40), (66, 4, 60, 36)]:
        rr(d, x+dx*s, y+dy*s, w*s, h*s, int(17*s), P["cloud"])

def tree(d, x, y, s=1.0, bare=False, cherry=False, apple=False):
    rr(d, x+26*s, y+70*s, 18*s, 70*s, 6*s, P["trunk"])
    if bare:
        d.line([x+35*s, y+78*s, x+6*s, y+34*s], fill=P["trunk"], width=int(8*s))
        d.line([x+35*s, y+82*s, x+62*s, y+40*s], fill=P["trunk"], width=int(8*s))
        return
    cols = (P["cherry"], P["cherry_d"]) if cherry else (P["tree"], P["tree_lite"])
    d.ellipse([x-16*s, y+8*s, x+86*s, y+110*s], fill=P["tree_dark"])
    d.ellipse([x-4*s, y, x+74*s, y+90*s], fill=cols[0])
    d.ellipse([x+8*s, y+10*s, x+62*s, y+72*s], fill=cols[1])
    if apple:
        for ax, ay in [(10, 30), (34, 18), (52, 40), (22, 56), (44, 62), (58, 22)]:
            d.ellipse([x+ax*s, y+ay*s, x+(ax+11)*s, y+(ay+11)*s], fill=P["red"])

def house(d, x, y, s=1.0, broken=False):
    if broken:
        rr(d, x, y+40*s, 240*s, 150*s, 8*s, C("d8cbb0"))
        d.polygon([(x-14*s, y+46*s), (x+70*s, y-24*s), (x+120*s, y+28*s), (x+92*s, y+34*s), (x+70*s, y-2*s), (x+40*s, y+20*s), (x+18*s, y+30*s)], fill=P["roof_broken"])
        d.polygon([(x+70*s, y-24*s), (x+254*s, y+46*s), (x+120*s, y+46*s)], fill=P["roof_broken"])
        d.polygon([(x+118*s, y+22*s), (x+168*s, y+22*s), (x+150*s, y+64*s), (x+124*s, y+56*s)], fill=P["tarp"])
        rr(d, x+18*s, y+74*s, 60*s, 54*s, 6*s, P["win_d"])
        d.line([x+20*s, y+76*s, x+76*s, y+126*s], fill=P["wood_dd"], width=int(9*s))
        d.line([x+76*s, y+76*s, x+20*s, y+126*s], fill=P["wood_dd"], width=int(9*s))
        rr(d, x+150*s, y+74*s, 60*s, 54*s, 6*s, P["win_d"])
        d.line([x+152*s, y+76*s, x+208*s, y+126*s], fill=P["wood_dd"], width=int(9*s))
        d.line([x+208*s, y+76*s, x+152*s, y+126*s], fill=P["wood_dd"], width=int(9*s))
        rr(d, x+96*s, y+96*s, 48*s, 94*s, 6*s, P["wood_dd"])
    else:
        rr(d, x, y+40*s, 240*s, 150*s, 8*s, P["wall"])
        d.polygon([(x-14*s, y+48*s), (x+120*s, y-22*s), (x+254*s, y+48*s)], fill=P["roof"])
        d.polygon([(x-14*s, y+48*s), (x+120*s, y-22*s), (x+120*s, y+2*s), (x+10*s, y+52*s)], fill=P["roof_d"])
        rr(d, x+176*s, y-16*s, 26*s, 52*s, 4*s, P["red_d"])
        for wx in (18, 150):
            rr(d, x+wx*s, y+74*s, 60*s, 54*s, 8*s, P["white"])
            rr(d, x+(wx+6)*s, y+80*s, 48*s, 42*s, 6*s, P["win"])
            d.line([x+(wx+30)*s, y+80*s, x+(wx+30)*s, y+122*s], fill=P["white"], width=int(5*s))
            rr(d, x+(wx+2)*s, y+132*s, 56*s, 12*s, 4*s, P["red"])
        rr(d, x+96*s, y+92*s, 48*s, 98*s, 6*s, P["orange"])
        rr(d, x+102*s, y+100*s, 36*s, 82*s, 4*s, P["orange_d"])
        d.ellipse([x+130*s, y+138*s, x+142*s, y+150*s], fill=P["yellow"])

def barn(d, x, y, s=1.0, broken=False):
    rr(d, x, y+56*s, 300*s, 170*s, 10*s, P["barn"])
    d.polygon([(x-18*s, y+64*s), (x+150*s, y-30*s), (x+318*s, y+64*s)], fill=P["roof_broken"] if broken else P["roof"])
    if broken:
        for i, (bx, by, bw) in enumerate([(60, -6, 70), (180, 10, 60), (240, -2, 46)]):
            rr(d, x+bx*s, y+by*s, bw*s, 12*s, 3*s, P["wood_dd"])
    rr(d, x+102*s, y+112*s, 96*s, 114*s, 6*s, P["wood_dd"])
    rr(d, x+110*s, y+120*s, 38*s, 98*s, 3*s, P["wood"])
    rr(d, x+154*s, y+120*s, 38*s, 98*s, 3*s, P["wood"])

def coop(d, x, y, s=1.0):
    rr(d, x, y+30*s, 130*s, 86*s, 8*s, P["barn"])
    d.polygon([(x-10*s, y+36*s), (x+65*s, y-12*s), (x+140*s, y+36*s)], fill=P["roof"])
    rr(d, x+48*s, y+62*s, 36*s, 54*s, 4*s, P["wood_dd"])
    rr(d, x+10*s, y+48*s, 22*s, 20*s, 3*s, P["cream"])

def tractor(d, x, y, s=1.0):
    rr(d, x, y+34*s, 130*s, 52*s, 10*s, P["orange"])
    rr(d, x+80*s, y, 52*s, 50*s, 8*s, P["orange"])
    rr(d, x+88*s, y+8*s, 36*s, 26*s, 5*s, P["win"])
    d.ellipse([x+16*s, y+56*s, x+76*s, y+116*s], fill=P["dark"])
    d.ellipse([x+30*s, y+70*s, x+62*s, y+102*s], fill=P["wood"])
    d.ellipse([x+96*s, y+68*s, x+132*s, y+104*s], fill=P["dark"])
    d.ellipse([x+105*s, y+77*s, x+123*s, y+95*s], fill=P["wood"])
    rr(d, x-16*s, y+50*s, 22*s, 10*s, 4*s, P["wood_dd"])

def chicken(d, x, y, s=1.0):
    d.ellipse([x, y, x+34*s, y+26*s], fill=P["white"])
    d.ellipse([x+22*s, y-16*s, x+44*s, y+6*s], fill=P["white"])
    d.polygon([(x+40*s, y-8*s), (x+52*s, y-3*s), (x+40*s, y+1*s)], fill=P["yellow"])
    d.ellipse([x+28*s, y-18*s, x+36*s, y-12*s], fill=P["red"])
    d.ellipse([x+26*s, y-8*s, x+31*s, y-3*s], fill=P["dark"])

def tires_barrels(d, rng, y0):
    for i in range(6):
        x = 60 + (i * 167) % 840
        y = y0 + (i * 97) % 300
        if i % 2:
            d.ellipse([x, y, x+44, y+30], fill=P["dark"])
            d.ellipse([x+12, y+8, x+32, y+22], fill=P["grass_d"])
        else:
            rr(d, x, y, 30, 42, 8, P["weed_d"] if i % 4 else C("b0603c"))

def sign_board(d, x, y, text, w=210, h=76, col=None, tcol=None):
    col = col or P["cream"]
    tcol = tcol or P["dark"]
    rr(d, x+18, y+h-6, 12, 66, 4, P["wood_dd"])
    rr(d, x, y, w, h, 10, col)
    d.rounded_rectangle([x, y, x+w, y+h], radius=10, outline=P["wood_dd"], width=5)
    return (x + w//2, y + h//2, tcol)

def build(state):
    img = Image.new("RGB", (LW*SS, LH*SS), P["grass"])
    d = ImageDraw.Draw(img)
    s = SS
    night = state == "night"
    overgrown = state == "overgrown"
    # sky
    sky_top = P["night_sky"] if night else P["sky_top"]
    sky_low = P["night_low"] if night else P["sky_low"]
    d.rectangle([0, 0, LW*s, 300*s], fill=sky_top)
    d.rectangle([0, 180*s, LW*s, 300*s], fill=sky_low)
    if night:
        d.ellipse([760*s, 60*s, 850*s, 150*s], fill=P["moon"])
        d.ellipse([742*s, 44*s, 812*s, 114*s], fill=P["moon"])
    else:
        cloud(d, 70*s, 70*s, 1.5*s)
        cloud(d, 500*s, 110*s, 1.1*s)
        cloud(d, 760*s, 60*s, 0.9*s)
    # hills
    d.ellipse([-200*s, 230*s, 500*s, 420*s], fill=P["hill_far"] if not night else C("2c5a48"))
    d.ellipse([420*s, 240*s, 1200*s, 430*s], fill=P["hill_near"] if not night else C("245040"))
    # ground
    g1 = P["grass"] if not night else C("274d3c")
    g2 = P["grass_d"] if not night else C("204234")
    d.rectangle([0, 300*s, LW*s, LH*s], fill=g1)
    for gy in range(320, LH, 130):
        d.rectangle([0, gy*s, LW*s, (gy+22)*s], fill=g2)
    # dirt path (diagonal like original)
    d.polygon([(330*s, 300*s), (470*s, 300*s), (720*s, LH*s), (380*s, LH*s)], fill=C("c99a6c") if not night else C("6b5238"))
    d.polygon([(350*s, 300*s), (400*s, 300*s), (560*s, LH*s), (430*s, LH*s)], fill=C("b98a5e") if not night else C("5c462f"))
    # buildings
    house(d, 80*s, 210*s, 1.6*s, broken=overgrown)
    barn(d, 620*s, 230*s, 1.35*s, broken=overgrown)
    if not overgrown:
        coop(d, 470*s, 420*s, 1.2*s)
    # trees
    tree(d, 30*s, 380*s, 1.1*s, bare=overgrown)
    tree(d, 860*s, 360*s, 1.3*s, bare=overgrown)
    if not overgrown:
        tree(d, 250*s, 250*s, 1.0*s, cherry=(state == "restored"))
        tree(d, 640*s, 420*s, 0.8*s, apple=True)
    # fence row behind field
    for fx in range(0, LW, 46):
        rr(d, fx*s, 300*s, 10*s, 44*s, 4*s, P["fence"] if not night else P["fence_d"])
    d.rectangle([0, 312*s, LW*s, 320*s], fill=P["fence_d"] if not night else C("76808c"))
    # field area
    if overgrown:
        for i in range(9):
            fy = 560 + i*110
            d.rectangle([40*s, fy*s, 560*s, (fy+70)*s], fill=P["weed"])
            for wx in range(60, 540, 36):
                rr(d, wx*s, (fy-14)*s, 10*s, 40*s, 5*s, P["weed_d"])
        tires_barrels(d, None, 700*s)
        # cart wheel
        d.ellipse([60*s, 520*s, 130*s, 590*s], outline=P["wood_dd"], width=8*s)
    else:
        # garden beds + wheat field
        for i in range(4):
            fy = 600 + i*120
            rr(d, 60*s, fy*s, 520*s, 76*s, 12*s, P["soil"])
            rr(d, 60*s, fy*s, 520*s, 16*s, 8*s, P["soil_d"])
        for i in range(5):
            fy = 1120 + i*110
            d.rectangle([40*s, fy*s, 620*s, (fy+72)*s], fill=C("d9c873"))
            for wx in range(60, 600, 26):
                rr(d, wx*s, (fy+4)*s, 8*s, 56*s, 4*s, C("cdb963"))
    # tractor
    tractor(d, 420*s, 1020*s, 1.5*s)
    # chickens (restored)
    if not overgrown:
        for i, (cx, cy) in enumerate([(700, 470), (760, 500), (660, 505), (720, 540)]):
            chicken(d, cx*s, cy*s, 1.1*s)
    # egg stand (restored)
    if not overgrown:
        sx, sy = 120*s, 1520*s
        rr(d, sx+20, sy, 240, 22, 6, P["wood_dd"])
        rr(d, sx+40, sy+22, 12, 90, 4, P["wood_dd"])
        rr(d, sx+228, sy+22, 12, 90, 4, P["wood_dd"])
        for i in range(6):
            rr(d, sx+20+i*40, sy-34, 40, 34, 4, P["red"] if i % 2 == 0 else P["white"])
        rr(d, sx+30, sy-84, 220, 50, 8, P["cream"])
        # eggs on table
        for i in range(5):
            d.ellipse([sx+60+i*32, sy-16, sx+84+i*32, sy+6], fill=P["cream"])
    return img

def title_card():
    img = build("overgrown").resize((LW*SS, LH*SS))
    px = img.load()
    for yy in range(0, img.height, 2):
        for xx in range(0, img.width, 2):
            r, g, b = px[xx, yy]
            sr = min(255, int(r*0.40 + g*0.40 + b*0.12) + 92)
            sg = min(255, int(r*0.34 + g*0.36 + b*0.10) + 62)
            sb = min(255, int(r*0.26 + g*0.28 + b*0.12) + 34)
            for dy in (0, 1):
                for dx in (0, 1):
                    if xx+dx < img.width and yy+dy < img.height:
                        px[xx+dx, yy+dy] = (sr, sg, sb)
    d = ImageDraw.Draw(img)
    m = 26*SS
    d.rectangle([m, m, img.width-m, img.height-m], fill=None, outline=C("8a6f4c"), width=8*SS)
    return img

if __name__ == "__main__":
    for st in ("overgrown", "restored", "night"):
        build(st).save(f"{OUT}/pan_{st}.png")
        print("pan", st)
    title_card().save(f"{OUT}/card_title.png")
    print("title ok")
