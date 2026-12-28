"""Office set + generic props for the series (refs 7-13, KIRILLGOES-style framing).
All coords in 720-space. Floor band y865-920, ink line y920; hero feet at 920.
Reusable: clock with arbitrary time+label, big board with lines, A4 form,
big phone (rows: chat messages / big button), door ДОМОЙ, desk with paper piles,
calendar(s), gift box + handwritten link card, puddle, bucket."""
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
    for _ in range(85):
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

def graph_poster(d, cx=335, cy=330, w=125, h=92, label="ОФИС"):
    x0, y0 = cx - w // 2, cy - h // 2
    d.rectangle([S(x0), S(y0), S(x0 + w), S(y0 + h)], fill=WHITE, outline=INK, width=S(4))
    pts = [(x0 + 16, y0 + h - 18), (x0 + 42, y0 + h - 42), (x0 + 64, y0 + h - 30),
           (x0 + 88, y0 + h - 62), (x0 + w - 14, y0 + h - 76)]
    d.line([(S(px), S(py)) for px, py in pts], fill=INK, width=S(4), joint="curve")
    ex, ey = pts[-1]
    d.polygon([(S(ex), S(ey)), (S(ex - 12), S(ey + 2)), (S(ex - 4), S(ey + 12))], fill=INK)

def clockt(d, cx=480, cy=250, r=42, hh=9, mm=0, label=None):
    """Wall clock at arbitrary time with optional label below."""
    import math as _m
    d.ellipse([S(cx - r), S(cy - r), S(cx + r), S(cy + r)], fill=WHITE, outline=INK, width=S(5))
    for i in range(12):
        a = _m.radians(i * 30)
        x0t = cx + _m.sin(a) * (r - 7); y0t = cy - _m.cos(a) * (r - 7)
        x1t = cx + _m.sin(a) * (r - 2); y1t = cy - _m.cos(a) * (r - 2)
        d.line([(S(x0t), S(y0t)), (S(x1t), S(y1t))], fill=INK, width=S(3))
    a_m = _m.radians(mm * 6)
    d.line([(S(cx), S(cy)), (S(cx + _m.sin(a_m) * r * 0.78), S(cy - _m.cos(a_m) * r * 0.78))],
           fill=INK, width=S(4))
    a_h = _m.radians((hh % 12) * 30 + mm * 0.5)
    d.line([(S(cx), S(cy)), (S(cx + _m.sin(a_h) * r * 0.52), S(cy - _m.cos(a_h) * r * 0.52))],
           fill=INK, width=S(6))
    d.ellipse([S(cx - 4), S(cy - 4), S(cx + 4), S(cy + 4)], fill=INK)
    if label is None:
        label = f"{hh:02d}:{mm:02d}"
    ctext(d, S(cx), S(cy + r + 20), label, F(S(18)), INK)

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

def paper_pile(d, cx, ybase, n=6, s=1.0, orange_top=True):
    """Stack of paper sheets on a desk."""
    def L(v): return v * s
    w = L(92)
    for i in range(n):
        yy = ybase - i * L(9)
        fill = PROP if not (orange_top and i == n - 1) else ORANGE
        d.rectangle([S(cx - w // 2 + (i % 2) * L(3)), S(yy - L(6)),
                     S(cx + w // 2 + (i % 2) * L(3)), S(yy)], fill=fill,
                    outline=INK, width=S(3))

def nameplate(d, cx, y0, text, w=170, h=46):
    d.rounded_rectangle([S(cx - w // 2), S(y0), S(cx + w // 2), S(y0 + h)], radius=S(8),
                        fill=WHITE, outline=INK, width=S(4))
    fnt = fit_font(d, text, S(w - 20), 20, floor=13)
    ctext(d, S(cx), S(y0 + h // 2), text, fnt, INK)

def door(d, x0=490, y1=FLOOR, w=150, h=470, label="ДОМОЙ", ajar=True):
    """Door with orange sign; ajar = small dark gap on the right edge."""
    y0 = y1 - h
    d.rectangle([S(x0), S(y0), S(x0 + w), S(y1)], fill=PROP, outline=INK, width=S(5))
    if label:
        bw = w - 40
        d.rounded_rectangle([S(x0 + 20), S(y0 + 40), S(x0 + 20 + bw), S(y0 + 92)],
                            radius=S(8), fill=ORANGE, outline=INK, width=S(3))
        fnt = fit_font(d, label, S(bw - 16), 20, floor=12)
        ctext(d, S(x0 + 20 + bw // 2), S(y0 + 66), label, fnt, WHITE)
    kx, ky = x0 + w - 34, y0 + h // 2 + 30
    d.ellipse([S(kx - 7), S(ky - 7), S(kx + 7), S(ky + 7)], fill=INK)
    if ajar:
        d.rectangle([S(x0 + w - 12), S(y0 + 6), S(x0 + w), S(y1)], fill=INK)

# ---------------------------------------------------------------- boards & papers

def big_board(d, x0=250, y0=350, x1=690, y1=690, lines=(), title=None, sub=None,
              check_rows=None):
    """Generic big white board/poster. lines: list of (text, style) where
    style: 'plain' | 'big' | 'orange' | 'orangebox' | 'scratch' | 'small'.
    check_rows: list of (text, mark) mark: 'check'|'x'|None — checklist rows."""
    d.rectangle([S(x0), S(y0), S(x1), S(y1)], fill=WHITE, outline=INK, width=S(5))
    cx = (x0 + x1) // 2
    yy = y0 + 34
    if title:
        ctext(d, S(cx), S(yy), title, F(S(22)), INK)
        yy += 44
        d.line([(S(x0 + 24), S(yy - 10)), (S(x1 - 24), S(yy - 10))], fill=PROP_EDGE,
               width=S(3))
    for text, style in lines:
        if style == "big":
            fnt = fit_font(d, text, S(x1 - x0 - 48), 34, floor=18)
            ctext(d, S(cx), S(yy + 18), text, fnt, INK)
            yy += 64
        elif style == "orange":
            fnt = fit_font(d, text, S(x1 - x0 - 48), 30, floor=16)
            ctext(d, S(cx), S(yy + 16), text, fnt, ORANGE)
            yy += 58
        elif style == "orangebox":
            fnt = fit_font(d, text, S(x1 - x0 - 96), 22, floor=13)
            tw = text_w(d, text, fnt)
            bw = tw + S(56)
            d.rounded_rectangle([S(cx) - bw // 2, S(yy), S(cx) + bw // 2, S(yy + 52)],
                                radius=S(10), fill=ORANGE)
            ctext(d, S(cx), S(yy + 26), text, fnt, WHITE)
            yy += 76
        elif style == "scratch":
            fnt = fit_font(d, text, S(x1 - x0 - 48), 22, floor=13)
            ctext(d, S(cx), S(yy + 12), text, fnt, GRAY)
            tw = text_w(d, text, fnt)
            d.line([(S(cx) - tw // 2 - S(6), S(yy + 14)), (S(cx) + tw // 2 + S(6), S(yy + 10))],
                   fill=ORANGE, width=S(5))
            yy += 46
        elif style == "small":
            fnt = fit_font(d, text, S(x1 - x0 - 48), 16, floor=11)
            ctext(d, S(cx), S(yy + 8), text, fnt, GRAY)
            yy += 34
        else:
            fnt = fit_font(d, text, S(x1 - x0 - 48), 20, floor=12)
            ctext(d, S(cx), S(yy + 12), text, fnt, INK)
            yy += 44
    if check_rows:
        for text, mark in check_rows:
            d.rounded_rectangle([S(x0 + 22), S(yy), S(x1 - 22), S(yy + 50)], radius=S(8),
                                fill=PROP, outline=INK, width=S(3))
            fnt = fit_font(d, text, S(x1 - x0 - 110), 17, floor=11)
            ctext(d, S(x0 + 40), S(yy + 25), text, fnt, INK, anchor="lm")
            if mark == "check":
                px, py = x1 - 56, yy + 25
                d.line([(S(px - 12), S(py)), (S(px - 2), S(py + 10))], fill=INK, width=S(5))
                d.line([(S(px - 2), S(py + 10)), (S(px + 12), S(py - 12))], fill=INK, width=S(5))
            elif mark == "x":
                px, py = x1 - 56, yy + 25
                d.line([(S(px - 10), S(py - 10)), (S(px + 10), S(py + 10))], fill=ORANGE,
                       width=S(5))
                d.line([(S(px + 10), S(py - 10)), (S(px - 10), S(py + 10))], fill=ORANGE,
                       width=S(5))
            yy += 64
    if sub:
        ctext(d, S(cx), S(y1 - 22), sub, F(S(13)), GRAY)
    return (x0, y0, x1, y1)

def a4_form(d, x0=330, y0=330, w=250, h=None, title="АНКЕТА", rows=None, rowspec=None,
            footer=None, foot_orange=False):
    """A4 form sheet. rows: list of text lines (small label: value).
    rowspec: list of (text, style) with style 'plain'|'big'|'orange'."""
    if h is None:
        n = len(rows or rowspec or [])
        h = 120 + n * 52 + (40 if footer else 0)
    y1 = y0 + h
    d.rectangle([S(x0), S(y0), S(x0 + w), S(y1)], fill=WHITE, outline=INK, width=S(4))
    cx = x0 + w // 2
    ctext(d, S(cx), S(y0 + 30), title, F(S(19)), INK)
    d.line([(S(x0 + 20), S(y0 + 50)), (S(x0 + w - 20), S(y0 + 50))], fill=PROP_EDGE,
           width=S(3))
    yy = y0 + 66
    if rows:
        for text in rows:
            d.rounded_rectangle([S(x0 + 16), S(yy), S(x0 + w - 16), S(yy + 44)], radius=S(6),
                                fill=PROP, outline=INK, width=S(2))
            fnt = fit_font(d, text, S(w - 56), 15, floor=10)
            ctext(d, S(cx), S(yy + 22), text, fnt, INK)
            yy += 52
    if rowspec:
        for text, style in rowspec:
            if style == "big":
                fnt = fit_font(d, text, S(w - 40), 22, floor=12)
                ctext(d, S(cx), S(yy + 16), text, fnt, INK)
            elif style == "orange":
                fnt = fit_font(d, text, S(w - 40), 20, floor=12)
                ctext(d, S(cx), S(yy + 16), text, fnt, ORANGE)
            else:
                fnt = fit_font(d, text, S(w - 40), 15, floor=10)
                ctext(d, S(cx), S(yy + 12), text, fnt, INK)
            yy += 52
    if footer:
        col = ORANGE if foot_orange else GRAY
        fnt = fit_font(d, footer, S(w - 32), 15, floor=10)
        ctext(d, S(cx), S(y1 - 22), footer, fnt, col)
    return (x0, y0, x0 + w, y1)

# ---------------------------------------------------------------- phone

def big_phone(d, x0=380, y0=425, x1=690, y1=880, header="РАБОЧИЙ ЧАТ"):
    d.rounded_rectangle([S(x0), S(y0), S(x1), S(y1)], radius=S(24), fill=INK)
    d.rounded_rectangle([S(x0 + 10), S(y0 + 10), S(x1 - 10), S(y1 - 10)], radius=S(17),
                        fill=WHITE)
    d.rounded_rectangle([S((x0 + x1) // 2 - 30), S(y0 + 22), S((x0 + x1) // 2 + 30), S(y0 + 31)],
                        radius=S(5), fill=INK)
    ctext(d, S((x0 + x1) // 2), S(y0 + 60), header, F(S(19)), INK)
    d.line([(S(x0 + 24), S(y0 + 84)), (S(x1 - 24), S(y0 + 84))], fill=PROP_EDGE, width=S(3))
    return (x0 + 10, y0 + 10, x1 - 10, y1 - 10)

def phone_clock(d, rect, label="21:00"):
    x0, y0, x1, y1 = rect
    ctext(d, S((x0 + x1) // 2), S(y0 + 112), label, F(S(15)), GRAY)

def chat_rows(d, rect, rows, row_h=54, gap=14, start_dy=100):
    """rows: list of (text, mark) — mark 0 plain, 1 accent underline, 2 orange-x."""
    x0, y0, x1, y1 = rect
    yy = y0 + start_dy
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
                    (cxm + tw // 2 + S(4), S(yy + row_h - 12))], fill=ORANGE, width=S(4))
        elif mark == 2:
            cxx = S(x1 - 44); cyy = S(yy + row_h // 2)
            d.line([(cxx - S(10), cyy - S(10)), (cxx + S(10), cyy + S(10))],
                   fill=ORANGE, width=S(6))
            d.line([(cxx + S(10), cyy - S(10)), (cxx - S(10), cyy + S(10))],
                   fill=ORANGE, width=S(6))
        yy += row_h + gap

def phone_button(d, rect, text, dy=100, h=64):
    """Big orange button inside phone screen."""
    x0, y0, x1, y1 = rect
    d.rounded_rectangle([S(x0 + 20), S(y0 + dy), S(x1 - 20), S(y0 + dy + h)], radius=S(12),
                        fill=ORANGE)
    fnt = fit_font(d, text, S(x1 - x0 - 70), 18, floor=11)
    ctext(d, S((x0 + x1) // 2), S(y0 + dy + h // 2), text, fnt, WHITE)

# ---------------------------------------------------------------- misc props

def coins(d, cx, ytop, n=3):
    for i in range(n):
        cxx = cx - 34 + i * 34
        cyy = ytop - 58 - (i % 2) * 26
        d.ellipse([S(cxx - 12), S(cyy - 12), S(cxx + 12), S(cyy + 12)],
                  fill=WHITE, outline=INK, width=S(3))
        ctext(d, S(cxx), S(cyy), "₽", F(S(13)), INK)

def star(d, cx, cy, r=44, fill=WHITE):
    import math as _m
    pts = []
    for i in range(10):
        rr = r if i % 2 == 0 else r * 0.45
        a = _m.radians(-90 + i * 36)
        pts.append((S(cx + rr * _m.cos(a)), S(cy + rr * _m.sin(a))))
    d.polygon(pts, fill=fill, outline=INK)

def review_card(d, x0=240, y0=430, w=280, stars=1, text="НЕ УМЕЮТ РАБОТАТЬ", mark_x=True):
    h = 150
    d.rounded_rectangle([S(x0), S(y0), S(x0 + w), S(y0 + h)], radius=S(12), fill=WHITE,
                        outline=INK, width=S(4))
    for i in range(5):
        star(d, x0 + 46 + i * 48, y0 + 46, r=18,
             fill=(ORANGE if i < stars else WHITE))
    fnt = fit_font(d, text, S(w - 36), 17, floor=11)
    ctext(d, S(x0 + w // 2), S(y0 + 100), text, fnt, INK)
    if mark_x:
        d.line([(S(x0 + w - 24), S(y0 + 12)), (S(x0 + w - 8), S(y0 + 28))], fill=ORANGE,
               width=S(4))
        d.line([(S(x0 + w - 8), S(y0 + 12)), (S(x0 + w - 24), S(y0 + 28))], fill=ORANGE,
               width=S(4))

def calendar(d, cx, cy, w=190, h=200, month="МАРТ", mark=None, ring=False):
    x0, y0 = cx - w // 2, cy - h // 2
    d.rectangle([S(x0), S(y0), S(x0 + w), S(y0 + h)], fill=WHITE, outline=INK, width=S(5))
    d.rectangle([S(x0), S(y0), S(x0 + w), S(y0 + 44)], fill=WHITE, outline=INK, width=S(4))
    fnt = fit_font(d, month, S(w - 30), 22, floor=13)
    ctext(d, S(cx), S(y0 + 22), month, fnt, INK)
    gy = y0 + 56
    for r in range(4):
        d.line([(S(x0 + 14), S(gy + r * 34)), (S(x0 + w - 14), S(gy + r * 34))],
               fill=PROP_EDGE, width=S(2))
        for c in range(6):
            d.line([(S(x0 + 14 + c * (w - 28) / 5), S(gy - 10)),
                    (S(x0 + 14 + c * (w - 28) / 5), S(gy + 4 * 34 - 24))],
                   fill=PROP_EDGE, width=S(2))
    if mark:
        mx, my = cx + w // 4, gy + 44
        if ring:
            d.ellipse([S(mx - 26), S(my - 20), S(mx + 26), S(my + 20)], outline=ORANGE,
                      width=S(6))
        fnt = fit_font(d, mark, S(w - 30), 15, floor=10)
        ctext(d, S(cx), S(y0 + h - 18), mark, fnt, ORANGE)

def bucket(d, cx, ybase, s=1.0, label=None):
    def L(v): return v * s
    w_top, w_bot, h = L(150), L(104), L(130)
    y0 = ybase - h
    d.polygon([(S(cx - w_top // 2), S(y0)), (S(cx + w_top // 2), S(y0)),
               (S(cx + w_bot // 2), S(ybase)), (S(cx - w_bot // 2), S(ybase))],
              fill=WHITE, outline=INK)
    d.line([(S(cx - w_top // 2 - L(6)), S(y0)), (S(cx + w_top // 2 + L(6)), S(y0))],
           fill=INK, width=S(6))
    if label:
        fnt = fit_font(d, label, S(int(w_top * 0.86)), int(15 * s), floor=9)
        ctext(d, S(cx), S(y0 + h // 2), label, fnt, INK)

def gift_box(d, cx, ybase, s=1.0, label="НА ПОДАРОК"):
    def L(v): return v * s
    w, h = L(210), L(130)
    x0, y0 = cx - w // 2, ybase - h
    d.rectangle([S(x0), S(y0), S(x0 + w), S(ybase)], fill=WHITE, outline=INK, width=S(5))
    d.line([(S(x0 + 30), S(y0 + 14)), (S(x0 + w - 30), S(y0 + 14))], fill=INK, width=S(4))
    d.line([(S(cx), S(y0)), (S(cx), S(ybase))], fill=ORANGE, width=S(8))
    d.line([(S(x0), S(y0 + h * 0.38)), (S(x0 + w), S(y0 + h * 0.38))], fill=ORANGE, width=S(8))
    d.ellipse([S(cx - L(26)), S(y0 - L(20)), S(cx - L(2)), S(y0 + L(6))], outline=ORANGE,
              width=S(5))
    d.ellipse([S(cx + L(2)), S(y0 - L(20)), S(cx + L(26)), S(y0 + L(6))], outline=ORANGE,
              width=S(5))
    if label:
        fnt = fit_font(d, label, S(int(w - 20)), int(18 * s), floor=10)
        ctext(d, S(cx), S(y0 + h * 0.75), label, fnt, INK)
    return (x0, y0, x0 + w, ybase)

def link_card(d, x0=300, y0=560, w=380, lines=("НУЖНА ПОМОЩЬ", "НА ПОДАРОК",
                                               "yoomoney.ru/fundraise/", "1MF3NQ4GJID.261228")):
    """Handwritten-style card with the fundraise link (rotated slightly)."""
    h = 150
    card = Image.new("RGBA", (S(w + 40), S(h + 40)), (0, 0, 0, 0))
    cd = ImageDraw.Draw(card)
    cd.rectangle([S(20), S(20), S(w + 20), S(h + 20)], fill=WHITE, outline=INK, width=S(4))
    yy = 44
    for i, ln in enumerate(lines):
        col = ORANGE if i < 2 else INK
        size = 21 if i < 2 else 15
        fnt = fit_font(cd, ln, S(w - 30), size, floor=10)
        ctext(cd, S(20 + w // 2), S(yy), ln, fnt, col)
        yy += 36 if i < 2 else 26
    cd.line([(S(50), S(h - 6)), (S(w - 30), S(h - 14))], fill=INK, width=S(3))  # signature squiggle
    cd.line([(S(w - 90), S(h - 20)), (S(w - 60), S(h - 2))], fill=INK, width=S(3))
    card = card.rotate(-4, expand=True, resample=Image.BICUBIC)
    d._image.paste(card, (S(x0 - 20), S(y0 - 20)), card)

def puddle(d, cx=360, y=FLOOR, w=430, h=34):
    d.ellipse([S(cx - w // 2), S(y - h // 2), S(cx + w // 2), S(y + h // 2)], fill=SKYBLUE,
              outline=GRAY, width=S(3))
    d.ellipse([S(cx - w // 5), S(y - h // 5 - 4), S(cx + w // 5), S(y + h // 5 - 4)],
              outline=GRAY, width=S(2))

def tray_salad(d, cx, ybase, s=1.0):
    """Small salad plate on a tray (corporate meal)."""
    def L(v): return v * s
    d.rectangle([S(cx - L(80)), S(ybase - L(6)), S(cx + L(80)), S(ybase)], fill=PROP,
                outline=INK, width=S(3))
    d.ellipse([S(cx - L(52)), S(ybase - L(22)), S(cx + L(52)), S(ybase - L(4))],
              fill=WHITE, outline=INK, width=S(3))
    for i, dx in enumerate((-22, 0, 24)):
        d.ellipse([S(cx + L(dx) - L(11)), S(ybase - L(34) - (i % 2) * L(6)),
                   S(cx + L(dx) + L(11)), S(ybase - L(14) - (i % 2) * L(6))],
                  fill=GREEN, outline=INK, width=S(2))

def pen(d, hx, hy2, ang=-35):
    import math as _m
    a = _m.radians(ang)
    L2 = 46
    x1, y1 = hx + L2 * _m.cos(a), hy2 + L2 * _m.sin(a)
    d.line([(S(hx), S(hy2)), (S(x1), S(y1))], fill=INK, width=S(7))
    d.polygon([(S(x1), S(y1)), (S(x1 - 10), S(y1 + 2)), (S(x1 - 2), S(y1 + 10))], fill=INK)

def arrow_right(d, cx, cy, w=70, color=INK):
    d.line([(S(cx - w // 2), S(cy)), (S(cx + w // 2), S(cy))], fill=color, width=S(6))
    d.polygon([(S(cx + w // 2), S(cy)), (S(cx + w // 2 - 16), S(cy - 12)),
               (S(cx + w // 2 - 16), S(cy + 12))], fill=color)

def arrow_left(d, cx, cy, w=70, color=INK):
    d.line([(S(cx - w // 2), S(cy)), (S(cx + w // 2), S(cy))], fill=color, width=S(6))
    d.polygon([(S(cx - w // 2), S(cy)), (S(cx - w // 2 + 16), S(cy - 12)),
               (S(cx - w // 2 + 16), S(cy + 12))], fill=color)

def trophy_cup(d, cx, ybase, s=1.0):
    def L(v): return v * s
    d.polygon([(S(cx - L(40)), S(ybase - L(110))), (S(cx + L(40)), S(ybase - L(110))),
               (S(cx + L(22)), S(ybase - L(56))), (S(cx - L(22)), S(ybase - L(56)))],
              fill=WHITE, outline=INK)
    d.arc([S(cx - L(64)), S(ybase - L(108)), S(cx - L(24)), S(ybase - L(66))], 90, 270,
          fill=INK, width=S(5))
    d.arc([S(cx + L(24)), S(ybase - L(108)), S(cx + L(64)), S(ybase - L(66))], -90, 90,
          fill=INK, width=S(5))
    d.rectangle([S(cx - L(8)), S(ybase - L(56)), S(cx + L(8)), S(ybase - L(30))], fill=WHITE,
                outline=INK, width=S(3))
    d.rectangle([S(cx - L(34)), S(ybase - L(30)), S(cx + L(34)), S(ybase)], fill=WHITE,
                outline=INK, width=S(4))

def photo_frame(d, x0, y0, w=120, h=150, crossed=False):
    d.rectangle([S(x0), S(y0), S(x0 + w), S(y0 + h)], fill=WHITE, outline=INK, width=S(4))
    cx, cy = x0 + w // 2, y0 + 56
    d.ellipse([S(cx - 22), S(cy - 22), S(cx + 22), S(cy + 22)], outline=INK, width=S(3))
    d.arc([S(cx - 34), S(cy + 26), S(cx + 34), S(cy + 78)], 180, 360, fill=INK, width=S(3))
    if crossed:
        d.line([(S(x0 + 10), S(y0 + 10)), (S(x0 + w - 10), S(y0 + h - 10))], fill=ORANGE,
               width=S(6))
        d.line([(S(x0 + w - 10), S(y0 + 10)), (S(x0 + 10), S(y0 + h - 10))], fill=ORANGE,
               width=S(6))
