"""Office set + props for the coffee-machine skit (ref6 B&W line style, enriched).
All coords in 720-space. Floor band y865-920, ink line y920; hero feet at 920.
Signature details: dotted floor, wall clock fixed 09:00, chart poster, binder shelves."""
import random
from PIL import Image, ImageDraw
from art import *

FLOOR = 920
BAND_Y0 = 865

GRAYS = [(214, 214, 219), (188, 188, 195), (232, 232, 235), (168, 168, 176),
         (242, 242, 244), (200, 200, 206)]

# ---------------------------------------------------------------- base

def base(d):
    d.rectangle([0, S(BAND_Y0), DW, S(FLOOR)], fill=(247, 247, 249))
    d.line([(0, S(FLOOR)), (DW, S(FLOOR))], fill=INK, width=S(4))
    rng = random.Random(42)
    for _ in range(85):                       # dotted floor (ref signature)
        x = rng.randint(14, 706)
        y = rng.randint(FLOOR + 24, 1252)
        r = rng.randint(3, 4)
        d.ellipse([S(x - r), S(y - r), S(x + r), S(y + r)], fill=GRAY)

def shadows(d, xs, w=88):
    for x in xs:
        d.ellipse([S(x - w // 2), S(FLOOR - 10), S(x + w // 2), S(FLOOR + 3)],
                  fill=(226, 226, 231))

def window_grid(d, x0=30, y0=290, w=205, h=300, cols=2, rows=3):
    x1, y1 = x0 + w, y0 + h
    d.rectangle([S(x0), S(y0), S(x1), S(y1)], fill=WHITE, outline=INK, width=S(5))
    cw, ch = w / cols, h / rows
    for c in range(1, cols):
        xx = x0 + c * cw
        d.line([(S(xx), S(y0)), (S(xx), S(y1))], fill=INK, width=S(4))
    for r in range(1, rows):
        yy = y0 + r * ch
        d.line([(S(x0), S(yy)), (S(x1), S(yy))], fill=INK, width=S(4))

def shelf_binders(d, x0=560, y0=290, w=135, rows=3, row_h=98):
    rng = random.Random(11)
    x1 = x0 + w
    y1 = y0 + rows * row_h + 14
    d.rectangle([S(x0), S(y0), S(x1), S(y1)], fill=PROP, outline=INK, width=S(4))
    for r in range(rows):
        sy = y0 + 8 + r * row_h
        d.line([(S(x0), S(sy + row_h - 8)), (S(x1), S(sy + row_h - 8))], fill=INK, width=S(4))
        bx = x0 + 10
        while bx < x1 - 24:
            bwd = rng.randint(13, 19)
            bht = rng.randint(52, row_h - 22)
            col = GRAYS[rng.randrange(len(GRAYS))]
            d.rectangle([S(bx), S(sy + row_h - 8 - bht), S(bx + bwd), S(sy + row_h - 8)],
                        fill=col, outline=INK, width=S(3))
            bx += bwd + rng.randint(3, 7)

def graph_poster(d, cx=335, cy=330, w=125, h=92):
    x0, y0 = cx - w // 2, cy - h // 2
    d.rectangle([S(x0), S(y0), S(x0 + w), S(y0 + h)], fill=WHITE, outline=INK, width=S(4))
    pts = [(x0 + 16, y0 + h - 18), (x0 + 42, y0 + h - 42), (x0 + 64, y0 + h - 30),
           (x0 + 88, y0 + h - 62), (x0 + w - 14, y0 + h - 76)]
    d.line([(S(px), S(py)) for px, py in pts], fill=INK, width=S(4), joint="curve")
    ex, ey = pts[-1]
    d.polygon([(S(ex), S(ey)), (S(ex - 12), S(ey + 2)), (S(ex - 4), S(ey + 12))], fill=INK)

def clock9(d, cx=455, cy=250, r=42):
    """Wall clock fixed at 09:00 with '09:00' label — ref signature."""
    import math as _m
    d.ellipse([S(cx - r), S(cy - r), S(cx + r), S(cy + r)], fill=WHITE, outline=INK, width=S(5))
    for i in range(12):
        a = _m.radians(i * 30)
        x0t = cx + _m.sin(a) * (r - 7); y0t = cy - _m.cos(a) * (r - 7)
        x1t = cx + _m.sin(a) * (r - 2); y1t = cy - _m.cos(a) * (r - 2)
        d.line([(S(x0t), S(y0t)), (S(x1t), S(y1t))], fill=INK, width=S(3))
    # hour hand -> 9 (left), minute hand -> 12 (up): 09:00
    d.line([(S(cx), S(cy)), (S(cx - r * 0.52), S(cy))], fill=INK, width=S(6))
    d.line([(S(cx), S(cy)), (S(cx), S(cy - r * 0.78))], fill=INK, width=S(4))
    d.ellipse([S(cx - 4), S(cy - 4), S(cx + 4), S(cy + 4)], fill=INK)
    ctext(d, S(cx), S(cy + r + 20), "09:00", F(S(18)), INK)

def plant(d, cx, ybase, s=1.0):
    def L(v): return v * s
    leaves = [(-34, 62, -30), (-12, 84, -10), (8, 92, 6), (28, 68, 24), (40, 48, 38)]
    for dx, hgt, ang in leaves:
        leaf = Image.new("RGBA", (S(L(28)), S(L(hgt))), (0, 0, 0, 0))
        ld = ImageDraw.Draw(leaf)
        ld.ellipse([S(L(4)), S(L(2)), S(L(24)), S(L(hgt - 2))],
                   fill=(206, 206, 211) + (255,), outline=INK + (255,), width=S(3))
        leaf = leaf.rotate(-ang, expand=True, resample=Image.BICUBIC)
        cw2, ch2 = leaf.size
        d._image.paste(leaf, (S(cx + L(dx)) - cw2 // 2,
                              S(ybase - L(hgt) * 0.55) - ch2 // 2), leaf)
    pw, ph = L(60), L(54)
    d.polygon([(S(cx - pw // 2), S(ybase - ph)), (S(cx + pw // 2), S(ybase - ph)),
               (S(cx + pw // 2 - L(9)), S(ybase)), (S(cx - pw // 2 + L(9)), S(ybase))],
              fill=WHITE, outline=INK)

def water_cooler(d, cx, ybase=FLOOR, s=1.0):
    def L(v): return v * s
    d.rounded_rectangle([S(cx - L(26)), S(ybase - L(150)), S(cx + L(26)), S(ybase - L(60))],
                        radius=L(12), fill=PROP, outline=INK, width=S(4))
    d.rectangle([S(cx - L(34)), S(ybase - L(60)), S(cx + L(34)), S(ybase)],
                fill=WHITE, outline=INK, width=S(4))
    d.line([(S(cx - L(10)), S(ybase - L(44))), (S(cx - L(10)), S(ybase - L(28)))],
           fill=INK, width=S(4))
    d.line([(S(cx - L(16)), S(ybase - L(28))), (S(cx - L(4)), S(ybase - L(28)))],
           fill=INK, width=S(3))

def steam(d, cx, y0, s=1.0):
    import math as _m
    for k, dx in enumerate((-12, 11)):
        pts = []
        for i in range(13):
            yy = y0 - i * 7 * s
            xx = cx + dx * s + _m.sin(i / 2.4 + k * 1.7) * 7 * s
            pts.append((S(xx), S(yy)))
        d.line(pts, fill=GRAY, width=S(4), joint="curve")

# ---------------------------------------------------------------- furniture

def desk(d, x0=380, x1=690, ytop=790):
    d.rectangle([S(x0), S(ytop), S(x1), S(ytop + 16)], fill=WHITE, outline=INK, width=S(4))
    for lx in (x0 + 26, x1 - 26):
        d.rectangle([S(lx - 8), S(ytop + 16), S(lx + 8), S(FLOOR)], fill=WHITE,
                    outline=INK, width=S(4))

def laptop(d, cx, ybase, label="РАБОТА", s=1.0):
    def L(v): return v * s
    sw, sh = L(150), L(100)
    d.rectangle([S(cx - sw // 2), S(ybase - L(8) - sh), S(cx + sw // 2), S(ybase - L(8))],
                fill=WHITE, outline=INK, width=S(4))
    ctext(d, S(cx), S(ybase - L(8) - sh // 2), label, F(S(int(15 * s))), INK)
    d.rectangle([S(cx - L(88)), S(ybase - L(8)), S(cx + L(88)), S(ybase)],
                fill=PROP, outline=INK, width=S(3))

def mug_on(d, cx, ybase, label="КОФЕ", s=1.0):
    def L(v): return v * s
    mw, mh = L(48), L(44)
    x0, y0 = cx - mw // 2, ybase - mh
    d.rounded_rectangle([S(x0), S(y0), S(x0 + mw), S(y0 + mh)], radius=L(6),
                        fill=WHITE, outline=INK, width=S(3))
    d.arc([S(x0 + mw - L(4)), S(y0 + L(8)), S(x0 + mw + L(16)), S(y0 + mh - L(8))],
          -90, 90, fill=INK, width=S(3))
    if label:
        ctext(d, S(cx), S(y0 + mh // 2), label, F(S(int(10 * s))), INK)
    steam(d, cx, y0 - L(8), s * 0.8)

def table(d, x0=395, x1=685, ytop=780):
    d.rectangle([S(x0), S(ytop), S(x1), S(ytop + 16)], fill=WHITE, outline=INK, width=S(4))
    for lx in (x0 + 24, x1 - 24):
        d.rectangle([S(lx - 8), S(ytop + 16), S(lx + 8), S(FLOOR)], fill=WHITE,
                    outline=INK, width=S(4))

def coffee_machine(d, x0=440, ytop=780, w=200, h=210):
    """PREMIUM coffee machine on a table; table top at ytop."""
    y0 = ytop - h
    d.rectangle([S(x0), S(y0), S(x0 + w), S(ytop)], fill=PROP, outline=INK, width=S(5))
    d.rectangle([S(x0), S(y0), S(x0 + w), S(y0 + 44)], fill=WHITE, outline=INK, width=S(4))
    ctext(d, S(x0 + w // 2), S(y0 + 22), "PREMIUM", F(S(17)), INK)
    # dark front panel with cup slot
    px0, py0, px1, py1 = x0 + 34, y0 + 66, x0 + w - 34, ytop - 26
    d.rectangle([S(px0), S(py0), S(px1), S(py1)], fill=INK)
    # spout
    d.rectangle([S(x0 + w // 2 - 12), S(py0), S(x0 + w // 2 + 12), S(py0 + 18)], fill=INK)
    # cup inside
    cw, chh = 44, 36
    cxm = x0 + w // 2
    d.rounded_rectangle([S(cxm - cw // 2), S(py1 - 8 - chh), S(cxm + cw // 2), S(py1 - 8)],
                        radius=S(6), fill=WHITE)
    steam(d, cxm, py1 - 8 - chh - 6, 0.75)
    # side button
    d.ellipse([S(x0 + w - 22), S(y0 + 56), S(x0 + w - 10), S(y0 + 68)],
              fill=WHITE, outline=INK, width=S(2))

def nameplate(d, cx, y0, text, w=170, h=46):
    d.rounded_rectangle([S(cx - w // 2), S(y0), S(cx + w // 2), S(y0 + h)], radius=S(8),
                        fill=WHITE, outline=INK, width=S(4))
    ctext(d, S(cx), S(y0 + h // 2), text, F(S(20)), INK)

# ---------------------------------------------------------------- props

def big_phone(d, x0=380, y0=425, x1=690, y1=880, header="РАБОЧИЙ ЧАТ"):
    d.rounded_rectangle([S(x0), S(y0), S(x1), S(y1)], radius=S(24), fill=INK)
    d.rounded_rectangle([S(x0 + 10), S(y0 + 10), S(x1 - 10), S(y1 - 10)], radius=S(17),
                        fill=WHITE)
    d.rounded_rectangle([S((x0 + x1) // 2 - 30), S(y0 + 22), S((x0 + x1) // 2 + 30), S(y0 + 31)],
                        radius=S(5), fill=INK)
    ctext(d, S((x0 + x1) // 2), S(y0 + 60), header, F(S(19)), INK)
    d.line([(S(x0 + 24), S(y0 + 84)), (S(x1 - 24), S(y0 + 84))], fill=PROP_EDGE, width=S(3))
    return (x0 + 10, y0 + 10, x1 - 10, y1 - 10)

def chat_rows(d, rect, rows, row_h=54, gap=14):
    """rows: list of (text, mark) — mark 0 plain, 1 accent box, 2 red-x row."""
    x0, y0, x1, y1 = rect
    yy = y0 + 100
    for text, mark in rows:
        fill = PROP if mark != 2 else WHITE
        d.rounded_rectangle([S(x0 + 18), S(yy), S(x1 - 18), S(yy + row_h)], radius=S(10),
                            fill=fill, outline=INK, width=S(3))
        fnt = fit_font(d, text, S((x1 - x0) - 70), 16, floor=11)
        ctext(d, S((x0 + x1) // 2 - (12 if mark else 0)), S(yy + row_h // 2), text, fnt, INK)
        if mark == 1:
            tw = text_w(d, text, fnt)
            cxm = S((x0 + x1) // 2 - 12)
            d.line([(cxm - tw // 2 - S(4), S(yy + row_h - 12)),
                    (cxm + tw // 2 + S(4), S(yy + row_h - 12))], fill=SALMON, width=S(4))
        elif mark == 2:
            cxx = S(x1 - 44); cyy = S(yy + row_h // 2)
            d.line([(cxx - S(10), cyy - S(10)), (cxx + S(10), cyy + S(10))],
                   fill=SALMON, width=S(6))
            d.line([(cxx + S(10), cyy - S(10)), (cxx - S(10), cyy + S(10))],
                   fill=SALMON, width=S(6))
        yy += row_h + gap

def collection_box(d, cx, ybase, w=200, h=120, label="НА ПОДАРОК"):
    x0, y0 = cx - w // 2, ybase - h
    d.rectangle([S(x0), S(y0), S(x0 + w), S(ybase)], fill=WHITE, outline=INK, width=S(5))
    d.line([(S(x0 + 30), S(y0 + 14)), (S(x0 + w - 30), S(y0 + 14))], fill=INK, width=S(4))
    fnt = fit_font(d, label, S(w - 24), 19, floor=12)
    ctext(d, S(cx), S(y0 + h // 2 + 8), label, fnt, INK)
    return (x0, y0, x0 + w, ybase)

def coins(d, cx, ytop, n=3):
    for i in range(n):
        cxx = cx - 34 + i * 34
        cyy = ytop - 58 - (i % 2) * 26
        d.ellipse([S(cxx - 12), S(cyy - 12), S(cxx + 12), S(cyy + 12)],
                  fill=WHITE, outline=INK, width=S(3))
        ctext(d, S(cxx), S(cyy), "₽", F(S(13)), INK)

def balloon(d, cx, cy, s=1.0):
    def L(v): return v * s
    d.ellipse([S(cx - L(55)), S(cy - L(70)), S(cx + L(55)), S(cy + L(52))],
              fill=WHITE, outline=INK, width=S(5))
    d.polygon([(S(cx - L(8)), S(cy + L(56))), (S(cx + L(8)), S(cy + L(56))),
               (S(cx), S(cy + L(70)))], fill=WHITE, outline=INK)
    import math as _m
    pts = []
    for i in range(11):
        pts.append((S(cx + _m.sin(i / 1.8) * L(12)), S(cy + L(74) + i * L(13))))
    d.line(pts, fill=INK, width=S(4), joint="curve")

def rings(d, cx, cy, s=1.0):
    def L(v): return v * s
    d.ellipse([S(cx - L(72)), S(cy - L(46)), S(cx - L(4)), S(cy + L(46))],
              outline=INK, width=S(7))
    d.ellipse([S(cx + L(4)), S(cy - L(46)), S(cx + L(72)), S(cy + L(46))],
              outline=INK, width=S(7))
    d.polygon([(S(cx - L(38)), S(cy - L(58))), (S(cx - L(24)), S(cy - L(80))),
               (S(cx - L(10)), S(cy - L(58)))], outline=INK)

def suitcase(d, cx, ybase, s=1.0):
    def L(v): return v * s
    w, h = L(170), L(115)
    x0 = cx - w // 2
    d.rounded_rectangle([S(x0), S(ybase - h), S(x0 + w), S(ybase)], radius=L(12),
                        fill=WHITE, outline=INK, width=S(5))
    d.arc([S(cx - L(34)), S(ybase - h - L(34)), S(cx + L(34)), S(ybase - h + L(16))],
          180, 360, fill=INK, width=S(6))
    for lx in (x0 + L(38), x0 + w - L(38)):
        d.line([(S(lx), S(ybase - h)), (S(lx), S(ybase))], fill=INK, width=S(3))

def big_x(d, cx=360, cy=600, r=120):
    for a, b in (((-1, -1), (1, 1)), ((1, -1), (-1, 1))):
        d.line([(S(cx + a[0] * r), S(cy + a[1] * r)), (S(cx + b[0] * r), S(cy + b[1] * r))],
               fill=SALMON, width=S(14))

def check_card(d, x0, y0, w=285, h=95, title="", sub_lines=1):
    d.rounded_rectangle([S(x0), S(y0), S(x0 + w), S(y0 + h)], radius=S(10),
                        fill=WHITE, outline=INK, width=S(4))
    fnt = fit_font(d, title, S(w - 80), 17, floor=11)
    ctext(d, S(x0 + 20), S(y0 + 28), title, fnt, INK, anchor="lm")
    for i in range(sub_lines):
        yy = y0 + 52 + i * 18
        d.line([(S(x0 + 20), S(yy)), (S(x0 + w - 90), S(yy))], fill=PROP_EDGE, width=S(3))
    d.line([(S(x0 + w - 66), S(y0 + h // 2)), (S(x0 + w - 24), S(y0 + h // 2))],
           fill=INK, width=S(4))
    d.polygon([(S(x0 + w - 24), S(y0 + h // 2)), (S(x0 + w - 38), S(y0 + h // 2 - 8)),
               (S(x0 + w - 38), S(y0 + h // 2 + 8))], fill=INK)

def poster_zmot(d, x0, y0, w=215, h=265):
    x1, y1 = x0 + w, y0 + h
    d.rectangle([S(x0), S(y0), S(x1), S(y1)], fill=WHITE, outline=INK, width=S(5))
    ctext(d, S((x0 + x1) // 2), S(y0 + 36), "ЖМОТ", F(S(30)), INK)
    d.line([(S(x0 + 40), S(y0 + 62)), (S(x1 - 40), S(y0 + 62))], fill=SALMON, width=S(5))
    # hero face sketch: circle + square glasses + frown
    cxm, cym, r = (x0 + x1) // 2, y0 + 130, 42
    d.ellipse([S(cxm - r), S(cym - r), S(cxm + r), S(cym + r)], outline=INK, width=S(4))
    for sign in (-1, 1):
        gx = cxm + sign * 16
        d.rectangle([S(gx - 13), S(cym - 11), S(gx + 13), S(cym + 7)], outline=INK, width=S(3))
    d.line([(S(cxm - 3), S(cym - 4)), (S(cxm + 3), S(cym - 4))], fill=INK, width=S(3))
    d.arc([S(cxm - 10), S(cym + 16), S(cxm + 10), S(cym + 30)], 195, 345, fill=INK, width=S(3))
    for i in range(2):
        yy = y0 + 200 + i * 20
        d.line([(S(x0 + 26), S(yy)), (S(x1 - 26 - i * 30), S(yy))], fill=PROP_EDGE, width=S(4))

def prohodnaya(d, x0=270, x1=700, ytop=420):
    d.rectangle([S(x0), S(ytop), S(x1), S(ytop + 56)], fill=WHITE, outline=INK, width=S(5))
    ctext(d, S((x0 + x1) // 2), S(ytop + 28), "ПРОХОДНАЯ", F(S(24)), INK)
    for px in (x0 + 24, x1 - 44):
        d.rectangle([S(px), S(ytop + 56), S(px + 20), S(FLOOR)], fill=WHITE,
                    outline=INK, width=S(4))

def occasion_card(d, x0=210, y0=300, w=300, h=110, title="НА ПОДАРОК:", value="2 000 ₽"):
    d.rounded_rectangle([S(x0), S(y0), S(x0 + w), S(y0 + h)], radius=S(14),
                        fill=WHITE, outline=INK, width=S(5))
    ctext(d, S(x0 + w // 2), S(y0 + 34), title, F(S(19)), INK)
    ctext(d, S(x0 + w // 2), S(y0 + 76), value, F(S(30)), SALMON)
