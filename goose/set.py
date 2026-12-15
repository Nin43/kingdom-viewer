"""Detailed room sets + props for the boss-goose skit (ref5 style, richer rooms).
All coords in 720-space. Floor band y905-955, ink line y955; hero feet at 955."""
from PIL import Image, ImageDraw
from art import *
from chars import draw_goose

FLOOR = 955
BAND_Y0 = 905

# ---------------------------------------------------------------- base

def base(d):
    d.rectangle([0, S(BAND_Y0), DW, S(FLOOR)], fill=FLOORB)
    d.line([(0, S(FLOOR)), (DW, S(FLOOR))], fill=INK, width=S(4))

def shadows(d, xs, w=95):
    for x in xs:
        d.ellipse([S(x - w // 2), S(FLOOR - 10), S(x + w // 2), S(FLOOR + 3)],
                  fill=(238, 231, 220))

def window(d, x0=35, y0=325, w=200, h=240, buildings=True):
    x1, y1 = x0 + w, y0 + h
    d.rectangle([S(x0), S(y0), S(x1), S(y1)], fill=SKYBLUE, outline=INK, width=S(5))
    if buildings:  # city silhouettes in bottom panes
        import random
        rng = random.Random(int(x0))
        bw = w // 2
        for col in range(2):
            bx = x0 + 12 + col * bw
            while bx < x0 + (col + 1) * bw - 18:
                bwd = rng.randint(20, 34)
                bht = rng.randint(35, 90)
                d.rectangle([S(bx), S(y0 + h - 8 - bht), S(min(bx + bwd, x0 + (col + 1) * bw - 6)),
                             S(y0 + h - 8)], fill=BLDG)
                bx += bwd + rng.randint(6, 14)
    xm, ym = x0 + w // 2, y0 + h // 2
    d.line([(S(xm), S(y0)), (S(xm), S(y1))], fill=INK, width=S(5))
    d.line([(S(x0), S(ym)), (S(x1), S(ym))], fill=INK, width=S(5))

def bookshelf(d, x0=585, y0=335, w=125, rows=3, row_h=92):
    import random
    rng = random.Random(7)
    x1 = x0 + w
    y1 = y0 + rows * row_h + 14
    d.rectangle([S(x0), S(y0), S(x1), S(y1)], fill=CREAM, outline=INK, width=S(4))
    for r in range(rows):
        sy = y0 + 8 + r * row_h
        d.line([(S(x0), S(sy + row_h - 8)), (S(x1), S(sy + row_h - 8))], fill=INK, width=S(4))
        bx = x0 + 10
        while bx < x1 - 22:
            bwd = rng.randint(12, 20)
            bht = rng.randint(48, row_h - 22)
            col = BOOKS[rng.randrange(len(BOOKS))]
            d.rectangle([S(bx), S(sy + row_h - 8 - bht), S(bx + bwd), S(sy + row_h - 8)],
                        fill=col, outline=INK, width=S(3))
            bx += bwd + rng.randint(3, 8)

def cabinet(d, x0=310, y0=380, w=340, h=210):
    d.rectangle([S(x0), S(y0), S(x0 + w), S(y0 + h)], fill=SAGE, outline=INK, width=S(5))
    xm = x0 + w // 2
    d.line([(S(xm), S(y0)), (S(xm), S(y0 + h))], fill=INK, width=S(4))
    for hx in (xm - 26, xm + 26):
        d.line([(S(hx), S(y0 + h // 2 - 14)), (S(hx), S(y0 + h // 2 + 14))],
               fill=INK, width=S(6))

def shelf_boxes(d, x0=530, y0=335, w=150, h=45):
    d.rectangle([S(x0), S(y0), S(x0 + w), S(y0 + h + 210)], fill=CREAM, outline=INK, width=S(4))
    d.line([(S(x0), S(y0 + h)), (S(x0 + w), S(y0 + h))], fill=INK, width=S(4))
    cols = (SALMON, SKYBLUE, YELLOW, WHITE)
    bx = x0 + 12
    for i, c in enumerate(cols):
        bwd = 26 if i % 2 == 0 else 22
        bht = 30 if i != 3 else 24
        d.rectangle([S(bx), S(y0 + h - 6 - bht), S(bx + bwd), S(y0 + h - 6)],
                    fill=c, outline=INK, width=S(3))
        bx += bwd + 10

def steam(d, cx, y0, s=1.0):
    for k, dx in enumerate((-14, 12)):
        pts = []
        import math as _m
        for i in range(13):
            yy = y0 - i * 7 * s
            xx = cx + dx * s + _m.sin(i / 2.4 + k * 1.7) * 7 * s
            pts.append((S(xx), S(yy)))
        d.line(pts, fill=GRAY, width=S(4), joint="curve")

def kettle(d, cx, ybase, s=1.0):
    def L(v): return v * s
    body_w, body_h = L(92), L(76)
    x0, y1 = cx - body_w // 2, ybase
    d.rounded_rectangle([S(x0), S(y1 - body_h), S(x0 + body_w), S(y1)],
                        radius=L(16), fill=KETTLEY, outline=INK, width=S(4))
    # lid
    d.rectangle([S(cx - L(22)), S(y1 - body_h - L(14)), S(cx + L(22)), S(y1 - body_h)],
                fill=INK)
    d.ellipse([S(cx - L(8)), S(y1 - body_h - L(24)), S(cx + L(8)), S(y1 - body_h - L(8))],
              fill=INK)
    # handle (left arc)
    d.arc([S(x0 - L(34)), S(y1 - body_h + L(6)), S(x0 + L(16)), S(y1 - L(6))],
          90, 270, fill=INK, width=S(6))
    # spout (right)
    d.polygon([(S(x0 + body_w - L(6)), S(y1 - body_h + L(14))),
               (S(x0 + body_w + L(26)), S(y1 - body_h + L(2))),
               (S(x0 + body_w - L(2)), S(y1 - body_h + L(38)))],
              fill=KETTLEY, outline=INK)
    steam(d, cx + L(6), y1 - body_h - L(30), s)

def plant(d, cx, ybase, s=1.0, pot=True):
    def L(v): return v * s
    leaves = [(-38, 66, -32), (-14, 88, -10), (8, 96, 6), (30, 72, 26), (44, 50, 40)]
    for dx, hgt, ang in leaves:
        leaf = Image.new("RGBA", (S(L(30)), S(L(hgt))), (0, 0, 0, 0))
        ld = ImageDraw.Draw(leaf)
        ld.ellipse([S(L(4)), S(L(2)), S(L(26)), S(L(hgt - 2))],
                   fill=LEAF + (255,), outline=INK + (255,), width=S(3))
        leaf = leaf.rotate(-ang, expand=True, resample=Image.BICUBIC)
        canvas_w, canvas_h = leaf.size
        d._image.paste(leaf, (S(cx + L(dx)) - canvas_w // 2,
                              S(ybase - (L(hgt) * 0.55)) - canvas_h // 2), leaf)
    if pot:
        pw, ph = L(64), L(58)
        d.polygon([(S(cx - pw // 2), S(ybase - ph)), (S(cx + pw // 2), S(ybase - ph)),
                   (S(cx + pw // 2 - L(10)), S(ybase)), (S(cx - pw // 2 + L(10)), S(ybase))],
                  fill=CREAM, outline=INK)

def counter(d, x0=330, x1=672, ytop=800, with_kettle=True, with_plant=True):
    d.rectangle([S(x0), S(ytop), S(x1), S(FLOOR)], fill=CREAM, outline=INK, width=S(5))
    xm = (x0 + x1) // 2 - 30
    d.line([(S(xm), S(ytop)), (S(xm), S(FLOOR))], fill=INK, width=S(4))
    for i in range(2):
        yy = ytop + 40 + i * 62
        d.line([(S(x0 + 26), S(yy)), (S(xm - 26), S(yy))], fill=INK, width=S(3))
    d.line([(S(xm + 26), S(ytop + 42)), (S(x1 - 26), S(ytop + 42))], fill=INK, width=S(3))
    if with_kettle:
        kettle(d, x0 + 190, ytop)
    if with_plant:
        plant(d, x1 - 62, ytop + 6, s=0.9, pot=False)

def wall_clock(d, cx=360, cy=235, r=44, t=(17, 45)):
    d.ellipse([S(cx - r), S(cy - r), S(cx + r), S(cy + r)], fill=WHITE, outline=INK, width=S(5))
    import math as _m
    for i in range(12):
        a = _m.radians(i * 30)
        x0t = cx + _m.sin(a) * (r - 7); y0t = cy - _m.cos(a) * (r - 7)
        x1t = cx + _m.sin(a) * (r - 2); y1t = cy - _m.cos(a) * (r - 2)
        d.line([(S(x0t), S(y0t)), (S(x1t), S(y1t))], fill=INK, width=S(3))
    hh, mm = t
    amin = _m.radians(mm * 6 - 90)
    ahr = _m.radians((hh % 12) * 30 + mm * 0.5 - 90)
    d.line([(S(cx), S(cy)), (S(cx + _m.cos(ahr) * r * 0.5), S(cy + _m.sin(ahr) * r * 0.5))],
           fill=INK, width=S(6))
    d.line([(S(cx), S(cy)), (S(cx + _m.cos(amin) * r * 0.78), S(cy + _m.sin(amin) * r * 0.78))],
           fill=INK, width=S(4))

def sofa(d, x0=40, x1=680, y0=795, pillow=True):
    seat_y = y0 + 62
    # backrest
    d.rounded_rectangle([S(x0), S(y0), S(x1), S(seat_y + 30)], radius=S(26),
                        fill=SAGE, outline=INK, width=S(5))
    # seat cushion
    d.rounded_rectangle([S(x0 + 8), S(seat_y), S(x1 - 8), S(seat_y + 66)], radius=S(20),
                        fill=SAGE_D, outline=INK, width=S(4))
    # armrests
    for ax in (x0 + 4, x1 - 44):
        d.rounded_rectangle([S(ax), S(y0 + 34), S(ax + 40), S(FLOOR - 8)], radius=S(16),
                            fill=SAGE, outline=INK, width=S(4))
    # legs
    for lx in (x0 + 40, x1 - 58):
        d.line([(S(lx), S(seat_y + 66)), (S(lx), S(FLOOR))], fill=INK, width=S(8))
    if pillow:
        d.rounded_rectangle([S(x0 + 56), S(y0 + 62), S(x0 + 130), S(seat_y + 16)],
                            radius=S(14), fill=KETTLEY, outline=INK, width=S(4))

def coffee_table(d, cx=445, ytop=868, w=240):
    d.rectangle([S(cx - w // 2), S(ytop), S(cx + w // 2), S(ytop + 14)],
                fill=CREAM, outline=INK, width=S(4))
    for lx in (cx - w // 2 + 22, cx + w // 2 - 22):
        d.line([(S(lx), S(ytop + 14)), (S(lx), S(FLOOR))], fill=INK, width=S(7))

def desk(d, x0=250, x1=690, ytop=800):
    d.rectangle([S(x0), S(ytop), S(x1), S(ytop + 16)], fill=CREAM, outline=INK, width=S(4))
    for lx in (x0 + 26, x1 - 26):
        d.rectangle([S(lx - 8), S(ytop + 16), S(lx + 8), S(FLOOR)], fill=CREAM,
                    outline=INK, width=S(4))

def monitor(d, x0=300, y0=520, x1=620, y1=770, desk_y=800):
    d.rectangle([S((x0 + x1) // 2 - 10), S(y1), S((x0 + x1) // 2 + 10), S(desk_y)], fill=INK)
    d.rectangle([S((x0 + x1) // 2 - 46), S(desk_y - 6), S((x0 + x1) // 2 + 46), S(desk_y)], fill=INK)
    d.rounded_rectangle([S(x0), S(y0), S(x1), S(y1)], radius=S(14),
                        fill=INK)
    d.rounded_rectangle([S(x0 + 10), S(y0 + 10), S(x1 - 10), S(y1 - 10)], radius=S(8),
                        fill=WHITE)
    return (x0 + 10, y0 + 10, x1 - 10, y1 - 10)   # inner screen rect

def screen_header(d, rect, text, size=19):
    x0, y0, x1, y1 = rect
    ctext(d, S((x0 + x1) // 2), S(y0 + 30), text, F(S(size)), INK)
    d.line([(S(x0 + 14), S(y0 + 52)), (S(x1 - 14), S(y0 + 52))], fill=PROP_EDGE, width=S(3))

def screen_box(d, rect, yy, h, text, fill=None, tsize=15, strike=False):
    x0, y0, x1, y1 = rect
    d.rounded_rectangle([S(x0 + 18), S(y0 + yy), S(x1 - 18), S(y0 + yy + h)], radius=S(10),
                        fill=fill or PROP, outline=INK, width=S(3))
    ctext(d, S((x0 + x1) // 2), S(y0 + yy + h // 2), text, F(S(tsize)), INK)
    if strike:
        tw = text_w(d, text, F(S(tsize)))
        cxm = S((x0 + x1) // 2); cym = S(y0 + yy + h // 2)
        d.line([(cxm - tw // 2 - S(6), cym), (cxm + tw // 2 + S(6), cym)], fill=SALMON, width=S(5))

def screen_lines(d, rect, yy, n=3, wfrac=0.72):
    x0, y0, x1, y1 = rect
    for i in range(n):
        wdt = (x1 - x0 - 60) * (wfrac if i < n - 1 else wfrac * 0.7)
        d.line([(S(x0 + 30), S(y0 + yy + i * 22)), (S(x0 + 30 + wdt), S(y0 + yy + i * 22))],
               fill=PROP_EDGE, width=S(4))

def screen_button(d, rect, yy, text, fill=YELLOW, tsize=16):
    x0, y0, x1, y1 = rect
    d.rounded_rectangle([S(x0 + 18), S(y0 + yy), S(x1 - 18), S(y0 + yy + 46)], radius=S(12),
                        fill=fill, outline=INK, width=S(3))
    ctext(d, S((x0 + x1) // 2), S(y0 + yy + 23), text, F(S(tsize)), INK)

def big_phone(d, x0=280, y0=420, x1=690, y1=980, header="РИЛСЫ", speaker=True):
    d.rounded_rectangle([S(x0), S(y0), S(x1), S(y1)], radius=S(26), fill=INK)
    d.rounded_rectangle([S(x0 + 10), S(y0 + 10), S(x1 - 10), S(y1 - 10)], radius=S(18),
                        fill=WHITE)
    if speaker:
        d.rounded_rectangle([S((x0 + x1) // 2 - 34), S(y0 + 22), S((x0 + x1) // 2 + 34), S(y0 + 32)],
                            radius=S(5), fill=INK)
    ctext(d, S((x0 + x1) // 2), S(y0 + 62), header, F(S(20)), INK)
    d.line([(S(x0 + 24), S(y0 + 86)), (S(x1 - 24), S(y0 + 86))], fill=PROP_EDGE, width=S(3))
    return (x0 + 10, y0 + 10, x1 - 10, y1 - 10)

def yellow_banner(d, x0, y0, x1, y1, text, tsize=24):
    d.rounded_rectangle([S(x0), S(y0), S(x1), S(y1)], radius=S(14),
                        fill=YELLOW, outline=INK, width=S(5))
    ctext(d, S((x0 + x1) // 2), S((y0 + y1) // 2), text, F(S(tsize)), INK)

def redbox(d, x0, y0, x1, y1, text, tsize=26):
    d.rounded_rectangle([S(x0), S(y0), S(x1), S(y1)], radius=S(12),
                        fill=SALMON, outline=INK, width=S(4))
    ctext(d, S((x0 + x1) // 2), S((y0 + y1) // 2), text, F(S(tsize)), WHITE)

def ofis_sign(d, x0=245, y0=250, w=160, h=48):
    d.rounded_rectangle([S(x0), S(y0), S(x0 + w), S(y0 + h)], radius=S(10),
                        fill=CREAM, outline=INK, width=S(4))
    ctext(d, S(x0 + w // 2), S(y0 + h // 2), "ОФИС", F(S(22)), INK)

def house(d, cx, ybase, s=1.0, label="ОФИС"):
    def L(v): return v * s
    w, h = L(120), L(120)
    x0, x1 = cx - w // 2, cx + w // 2
    d.rectangle([S(x0), S(ybase - h), S(x1), S(ybase)], fill=CREAM, outline=INK, width=S(4))
    d.polygon([(S(x0 - L(12)), S(ybase - h)), (S(cx), S(ybase - h - L(62))),
               (S(x1 + L(12)), S(ybase - h))], fill=SALMON, outline=INK)
    d.rectangle([S(cx - L(18)), S(ybase - L(56)), S(cx + L(18)), S(ybase)],
                fill=SAGE_D, outline=INK, width=S(3))
    d.rectangle([S(x0 + L(14)), S(ybase - h + L(18)), S(x0 + L(48)), S(ybase - h + L(52))],
                fill=SKYBLUE, outline=INK, width=S(3))
    d.line([(S(x0 + L(31)), S(ybase - h + L(18))), (S(x0 + L(31)), S(ybase - h + L(52)))],
           fill=INK, width=S(3))
    ctext(d, S(cx), S(ybase - h - L(20)), label, F(S(int(13 * s))), INK)

def heart(d, cx, cy, r=46):
    d.ellipse([S(cx - r), S(cy - r * 0.75), S(cx), S(cy + r * 0.15)], fill=HEART, outline=INK, width=S(4))
    d.ellipse([S(cx), S(cy - r * 0.75), S(cx + r), S(cy + r * 0.15)], fill=HEART, outline=INK, width=S(4))
    d.polygon([(S(cx - r * 0.9), S(cy - r * 0.1)), (S(cx + r * 0.9), S(cy - r * 0.1)),
               (S(cx), S(cy + r))], fill=HEART, outline=INK)

# ------------------------------------------------------------- panels

def reels_panel(d, x0=270, y0=420, x1=690, y1=980):
    from chars import draw_stick
    rect = big_phone(d, x0, y0, x1, y1, "РИЛСЫ")
    sx0, sy0, sx1, sy1 = rect
    # inner video scene: cream bg mini-kitchen
    vy0, vy1 = sy0 + 90, sy1 - 150
    d.rectangle([S(sx0 + 16), S(vy0), S(sx1 - 16), S(vy1)], fill=CREAM, outline=INK, width=S(3))
    # mini window + counter + kettle
    d.rectangle([S(sx0 + 34), S(vy0 + 22), S(sx0 + 104), S(vy0 + 92)], fill=SKYBLUE,
                outline=INK, width=S(3))
    d.line([(S(sx0 + 69), S(vy0 + 22)), (S(sx0 + 69), S(vy0 + 92))], fill=INK, width=S(3))
    d.rectangle([S(sx1 - 150), S(vy1 - 88), S(sx1 - 30), S(vy1 - 8)], fill=WHITE,
                outline=INK, width=S(3))
    kettle(d, sx1 - 90, vy1 - 88, s=0.55)
    draw_stick(d._image, sx0 + 130, vy1 - 10, mouth=1, armL=12, armR=30,
               badge=False, scale=0.72, d=d)
    screen_button(d, rect, sy1 - sy0 - 130, "МУЛЬТИК ПРО РАБОТУ")

def profile_panel(d, x0=280, y0=420, x1=690, y1=980, btn2="МОИ ПЕРВЫЕ МУЛЬТЫ"):
    rect = big_phone(d, x0, y0, x1, y1, "МОЙ ПРОФИЛЬ")
    sx0, sy0, sx1, sy1 = rect
    cxm = (sx0 + sx1) // 2
    # goose avatar
    ar = 62
    d.ellipse([S(cxm - ar), S(sy0 + 108), S(cxm + ar), S(sy0 + 108 + 2 * ar)],
              fill=CREAM, outline=INK, width=S(4))
    draw_goose(d._image, cxm, sy0 + 108 + 2 * ar - 10, scale=0.85, tie=SALMON, d=d)
    ctext(d, S(cxm), S(sy0 + 108 + 2 * ar + 44), "ГУСЬ_ИНКОГНИТО", F(S(22)), INK)
    screen_button(d, rect, sy1 - sy0 - 218, "ОТДЕЛЬНЫЙ АККАУНТ", fill=SAGE)
    screen_button(d, rect, sy1 - sy0 - 146, btn2, fill=YELLOW)

def chat_panel(d, x0=360, y0=430, x1=695, y1=990, like=False):
    rect = big_phone(d, x0, y0, x1, y1, "РАБОЧИЙ ЧАТ")
    sx0, sy0, sx1, sy1 = rect
    # sender bubble
    d.rounded_rectangle([S(sx0 + 18), S(sy0 + 100), S(sx1 - 60), S(sy0 + 146)], radius=S(10),
                        fill=SAGE, outline=INK, width=S(3))
    ctext(d, S((sx0 + sx1) // 2 - 20), S(sy0 + 123), "НАЧАЛЬНИК", F(S(15)), INK)
    # video thumbnail: goose + house
    vy0, vy1 = sy0 + 158, sy1 - 168
    d.rectangle([S(sx0 + 18), S(vy0), S(sx1 - 18), S(vy1)], fill=CREAM, outline=INK, width=S(3))
    house(d, (sx0 + sx1) // 2 + 62, vy1 - 16, s=0.85)
    draw_goose(d._image, (sx0 + sx1) // 2 - 68, vy1 - 16, scale=1.05, tie=SALMON, d=d)
    ctext(d, S((sx0 + sx1) // 2), S(vy1 + 22), "Переслано видео", F(S(13), bold=False), GRAY)
    screen_button(d, rect, sy1 - sy0 - 120, "СМОТРИТЕ")
    if like:
        heart(d, (sx0 + sx1) // 2, (vy0 + vy1) // 2 - 10, r=52)

def calendar_panel(d, x0=400, y0=430, x1=660, y1=900):
    d.rounded_rectangle([S(x0), S(y0), S(x1), S(y0 + 74)], radius=S(18),
                        fill=SALMON, outline=INK, width=S(5))
    ctext(d, S((x0 + x1) // 2), S(y0 + 37), "ПРОШЛО", F(S(26)), WHITE)
    d.rectangle([S(x0), S(y0 + 74), S(x1), S(y1)], fill=WHITE, outline=INK, width=S(5))
    ctext(d, S((x0 + x1) // 2), S((y0 + y1) // 2 - 20), "2", F(S(150)), INK)
    ctext(d, S((x0 + x1) // 2), S(y1 - 60), "ДНЯ", F(S(34)), INK)

def gpt_screen(d, rect, variant):
    if variant == "master":
        screen_header(d, rect, "ChatGPT")
        screen_box(d, rect, 66, 44, "ГОТОВЫЙ МАСТЕРПРОМТ", tsize=14)
        screen_lines(d, rect, 128, n=3)
        screen_button(d, rect, 196, "МОЯ ИСТОРИЯ ПРО РАБОТУ", tsize=13)
    elif variant == "boss_mult":
        screen_header(d, rect, "ChatGPT")
        screen_box(d, rect, 70, 44, "СОБЕРИ МУЛЬТ", tsize=15)
        screen_box(d, rect, 128, 44, "ПРО НАЧАЛЬНИКА", fill=YELLOW, tsize=15)
        screen_lines(d, rect, 190, n=2)
    elif variant == "details":
        screen_header(d, rect, "ChatGPT")
        screen_box(d, rect, 66, 40, "ИМЕНА", tsize=14)
        screen_box(d, rect, 118, 40, "ГУСЬ", tsize=14)
        screen_box(d, rect, 170, 40, "УЗНАВАЕМЫЕ ДЕТАЛИ", tsize=12, strike=True)
        screen_button(d, rect, 222, "ГОТОВО", tsize=14)

def goose_screen(d, rect, with_house=False):
    x0, y0, x1, y1 = rect
    if not with_house:
        screen_header(d, rect, "МОЙ МУЛЬТИК")
    vy1 = y1 - 24
    d.rectangle([S(x0 + 16), S(y0 + (62 if not with_house else 16)), S(x1 - 16), S(vy1)],
                fill=CREAM, outline=INK, width=S(3))
    if with_house:
        house(d, (x0 + x1) // 2 + 66, vy1 - 12, s=0.9)
        draw_goose(d._image, (x0 + x1) // 2 - 66, vy1 - 12, scale=1.15, tie=SALMON, d=d)
    else:
        draw_goose(d._image, (x0 + x1) // 2, vy1 - 14, scale=1.3, tie=SALMON, d=d)