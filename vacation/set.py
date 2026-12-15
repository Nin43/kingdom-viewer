"""Vacation skit set: office bg, picket fence + queue, desk, panels, suitcase.
World built for BIG characters: FLOOR=1000, character scale ~1.9 (height ~730px)."""
from PIL import ImageDraw
from art import *

FLOOR = 1000

def floor_line(d):
    d.line([S(30), S(FLOOR), S(690), S(FLOOR)], fill=INK, width=S(5))
    for x in range(60, 700, 60):
        d.line([S(x), S(FLOOR), S(x - 18), S(FLOOR + 26)], fill=PROP_EDGE, width=S(3))

def windows_detail(d, label="ОФИС"):
    for i, wx in enumerate((70, 290, 510)):
        d.rounded_rectangle([S(wx), S(190), S(wx + 140), S(430)], radius=S(10),
                            fill=PROP, outline=INK, width=S(4))
        d.line([S(wx + 70), S(190), S(wx + 70), S(430)], fill=INK, width=S(3))
        d.line([S(wx), S(310), S(wx + 140), S(310)], fill=INK, width=S(3))
        # little skyline silhouette in window
        d.rectangle([S(wx + 14), S(372), S(wx + 44), S(430)], fill=PROP_EDGE)
        d.rectangle([S(wx + 92), S(350), S(wx + 126), S(430)], fill=PROP_EDGE)
    ctext(d, S(360), S(470), label, F(S(30)), GRAY)

def shadows(d, xs, floor=FLOOR):
    for x in xs:
        d.ellipse([S(x - 105), S(floor - 12), S(x + 105), S(floor + 18)], fill=PROP)

def plant(d, x=64, floor=FLOOR):
    d.polygon([(S(x - 30), S(floor)), (S(x + 30), S(floor)), (S(x + 20), S(floor - 74)),
               (S(x - 20), S(floor - 74))], fill=PROP, outline=INK, width=S(4))
    d.line([S(x), S(floor - 74), S(x), S(floor - 160)], fill=INK, width=S(4))
    for ang, ln in ((-50, 66), (-15, 86), (25, 74), (55, 56)):
        import math
        a = math.radians(ang - 90)
        ex, ey = x + ln * math.cos(a), floor - 74 - 40 + ln * math.sin(a)
        d.line([S(x), S(floor - 114), S(ex), S(ey)], fill=INK, width=S(4))
        d.ellipse([S(ex - 16), S(ey - 26), S(ex + 16), S(ey + 10)], fill=GREEN, outline=INK, width=S(3))

def clock(d, x=620, y=250, label="18:00"):
    d.ellipse([S(x - 52), S(y - 52), S(x + 52), S(y + 52)], fill=WHITE, outline=INK, width=S(4))
    d.line([S(x), S(y), S(x), S(y - 34)], fill=INK, width=S(4))
    d.line([S(x), S(y), S(x + 26), S(y)], fill=INK, width=S(4))
    ctext(d, S(x), S(y + 72), label, F(S(24)), GRAY)

def poster(d, x0, y0, x1, y1, title, lines, accent=False):
    d.rounded_rectangle([S(x0), S(y0), S(x1), S(y1)], radius=S(12), fill=WHITE, outline=INK, width=S(4))
    hh = 52
    d.rounded_rectangle([S(x0), S(y0), S(x1), S(y0 + hh)], radius=S(12),
                        fill=ORANGE if accent else PROP, outline=INK, width=S(4))
    d.rectangle([S(x0), S(y0 + hh - 12), S(x1), S(y0 + hh)], fill=ORANGE if accent else PROP)
    fnt = fit_font(d, title, S(x1 - x0 - 30), 30, floor=16)
    ctext(d, S((x0 + x1) // 2), S(y0 + hh // 2), title, fnt, WHITE if accent else INK)
    yy = y0 + hh + 34
    for ln in lines:
        fnt = fit_font(d, ln, S(x1 - x0 - 40), 26, floor=15, bold=False)
        ctext(d, S((x0 + x1) // 2), S(yy), ln, fnt, INK)
        yy += 44

def desk(d, x0=110, x1=470, top=790, floor=FLOOR):
    d.rounded_rectangle([S(x0), S(top), S(x1), S(top + 34)], radius=S(8), fill=PROP, outline=INK, width=S(4))
    d.rectangle([S(x0 + 16), S(top + 34), S(x0 + 40), S(floor)], fill=PROP, outline=INK, width=S(4))
    d.rectangle([S(x1 - 40), S(top + 34), S(x1 - 16), S(floor)], fill=PROP, outline=INK, width=S(4))

def laptop(d, x, top=790):
    d.polygon([(S(x - 64), S(top)), (S(x + 52), S(top)), (S(x + 40), S(top - 6)), (S(x - 56), S(top - 6))],
              fill=PROP, outline=INK, width=S(3))
    d.rounded_rectangle([S(x - 56), S(top - 92), S(x + 40), S(top - 6)], radius=S(6),
                        fill=WHITE, outline=INK, width=S(4))
    ctext(d, S(x - 8), S(top - 50), "N", F(S(34)), NAVY)

def fence(d):
    """Picket fence across the frame: 2 rails + slats with spikes."""
    for ry in (700, 810):
        d.rounded_rectangle([S(0), S(ry), S(720), S(ry + 26)], radius=S(6), fill=PROP, outline=INK, width=S(4))
    x = 8
    while x < 720:
        d.polygon([(S(x), S(940)), (S(x), S(660)), (S(x + 17), S(636)), (S(x + 34), S(660)),
                   (S(x + 34), S(940))], fill=WHITE, outline=INK, width=S(4))
        x += 56

def suitcase(d, x, floor=FLOOR, open_lid=False):
    w, h = 210, 150
    d.rounded_rectangle([S(x - w // 2), S(floor - h), S(x + w // 2), S(floor)], radius=S(16),
                        fill=ORANGE, outline=INK, width=S(5))
    d.line([S(x - w // 2), S(floor - h // 2), S(x + w // 2), S(floor - h // 2)], fill=INK, width=S(4))
    d.arc([S(x - 34), S(floor - h - 36), S(x + 34), S(floor - h + 20)], 180, 360, fill=INK, width=S(6))
    for dx in (-w // 4, w // 4):
        d.rectangle([S(x + dx - 10), S(floor - h), S(x + dx + 10), S(floor - h + 40)], fill=WHITE,
                    outline=INK, width=S(3))
    # sticker
    d.ellipse([S(x + 44), S(floor - 66), S(x + 84), S(floor - 26)], fill=WHITE, outline=INK, width=S(3))

def folder_stack(d, x, floor=FLOOR, n=3, labels=None):
    for i in range(n):
        y0 = floor - 26 - i * 46
        d.rounded_rectangle([S(x - 90), S(y0), S(x + 90), S(y0 + 40)], radius=S(6),
                            fill=WHITE if i % 2 else PROP, outline=INK, width=S(3))
        d.rectangle([S(x - 90), S(y0 - 8), S(x - 30), S(y0 + 6)], fill=PROP, outline=INK, width=S(3))
        if labels and i < len(labels) and labels[i]:
            fnt = fit_font(d, labels[i], S(150), 20, floor=12, bold=False)
            ctext(d, S(x), S(y0 + 22), labels[i], fnt, INK)
