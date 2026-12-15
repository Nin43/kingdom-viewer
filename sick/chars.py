"""Stickman characters for the sick-leave skit.
Nin: N badge + forehead compress band (sick). Shef: round glasses, violet tie, mustache.
Adds: frown mouth (5), hand props (phone / booklet / thermometer / mug)."""
import math
from PIL import ImageDraw
from art import *

# mouth states: 0 smile, 1 flat line, 2 dot, 3 oval, 4 big oval, 5 frown

def _arm(cx, cy, ang_deg, length, sign):
    a = math.radians(ang_deg)
    return (cx, cy), (cx + sign * math.sin(a) * length, cy + math.cos(a) * length)

def draw_stick(canvas, cx, floor_y, *, mouth=0, armL=10.0, armR=10.0, phone_arm=False,
               glasses=None, tie=None, mustache=False, badge=False, band=False,
               phone=False, booklet=False, thermo=False, mug=False,
               scale=1.0, d=None):
    """Draw a stickman. cx, floor_y in 720-space. Angles: degrees from downward vertical,
    positive = outward. phone_arm bends the RIGHT arm into phone-at-ear pose."""
    if d is None:
        d = ImageDraw.Draw(canvas)
    cx = S(cx); floor_y = S(floor_y)
    sc = scale
    def L(v): return v * sc
    hy = floor_y - L(315)          # head center y
    hr = L(68)
    torso_hw = L(39)
    torso_top = floor_y - L(242)
    torso_bot = floor_y - L(80)
    leg_w = L(13); leg_top = floor_y - L(104); leg_bot = floor_y - L(12); leg_off = L(15)
    sh_y = floor_y - L(212); sh_off = L(34)
    arm_len = L(118); arm_w = L(22)

    shapes = []
    hand = None            # right hand pos (phone_arm pose)
    handL = handR = None
    for sign, ang in ((-1, armL), (1, armR)):
        px = cx + sign * sh_off
        if phone_arm and sign > 0:
            (x0, y0), (ex, ey) = _arm(px, sh_y, 55, L(72), sign)
            shapes.append(("poly", capsule_pts((x0, y0), (ex, ey), arm_w)))
            hx, hy2 = cx + sign * L(72), hy - L(6)
            shapes.append(("poly", capsule_pts((ex, ey), (hx, hy2), arm_w)))
            shapes.append(("ellipse", (hx - L(12), hy2 - L(12), hx + L(12), hy2 + L(12))))
            hand = (hx, hy2)
            handR = (hx, hy2)
        else:
            (x0, y0), (x1, y1) = _arm(px, sh_y, ang, arm_len, sign)
            shapes.append(("poly", capsule_pts((x0, y0), (x1, y1), arm_w)))
            if sign < 0:
                handL = (x1, y1)
            else:
                handR = (x1, y1)
    for sign in (-1, 1):
        lx = cx + sign * leg_off
        shapes.append(("poly", capsule_pts((lx, leg_top), (lx, leg_bot), leg_w * 2)))
    shapes.append(("rrect", ((cx - torso_hw, torso_top, cx + torso_hw, torso_bot), L(38))))
    shapes.append(("ellipse", (cx - hr, hy - hr, cx + hr, hy + hr)))

    img, x0, y0 = silhouette(shapes, outline=9)
    canvas.paste(img, (x0, y0), img)

    # ---- features (drawn on canvas) ----
    ew = S(4)
    # eyes
    for sign in (-1, 1):
        ex = cx + sign * L(19)
        d.ellipse([ex - L(5), hy - L(2) - L(5), ex + L(5), hy - L(2) + L(5)], fill=INK)
    # mouth
    my = hy + L(28)
    if mouth == 0:
        d.arc([cx - L(13), my - L(10), cx + L(13), my + L(12)], 15, 165, fill=INK, width=ew)
    elif mouth == 1:
        d.line([(cx - L(9), my), (cx + L(9), my)], fill=INK, width=ew)
    elif mouth == 2:
        d.ellipse([cx - L(5), my - L(1), cx + L(5), my + L(9)], fill=INK)
    elif mouth == 3:
        d.ellipse([cx - L(8), my - L(3), cx + L(8), my + L(14)], fill=INK)
    elif mouth == 4:
        d.ellipse([cx - L(11), my - L(5), cx + L(11), my + L(20)], fill=INK)
    else:  # 5 frown (sick / unhappy)
        d.arc([cx - L(13), my - L(2), cx + L(13), my + L(20)], 195, 345, fill=INK, width=ew)
    # glasses (round = Shef)
    if glasses == "round":
        for sign in (-1, 1):
            gx = cx + sign * L(21)
            d.ellipse([gx - L(19), hy - L(2) - L(17), gx + L(19), hy - L(2) + L(17)], outline=INK, width=S(5))
        d.line([(cx - L(2), hy - L(4)), (cx + L(2), hy - L(4))], fill=INK, width=S(4))
        for sign in (-1, 1):
            gx = cx + sign * L(40)
            d.line([(gx, hy - L(5)), (cx + sign * hr * 0.95, hy - L(9))], fill=INK, width=S(4))
    # mustache (above mouth)
    if mustache:
        d.ellipse([cx - L(16), hy + L(4), cx - L(1), hy + L(14)], fill=INK)
        d.ellipse([cx + L(1), hy + L(4), cx + L(16), hy + L(14)], fill=INK)
    # tie
    if tie:
        ty0 = floor_y - L(222); ty1 = floor_y - L(128)
        d.polygon([(cx - L(9), ty0), (cx + L(9), ty0), (cx + L(13), ty1 - L(26)),
                   (cx, ty1), (cx - L(13), ty1 - L(26))], fill=tie)
        d.polygon([(cx - L(7), ty0 - L(14)), (cx + L(7), ty0 - L(14)),
                   (cx + L(9), ty0 + L(2)), (cx - L(9), ty0 + L(2))], fill=tie)
    # badge N (Nin, center chest)
    if badge:
        bx, by = cx, floor_y - L(182)
        d.ellipse([bx - L(14), by - L(14), bx + L(14), by + L(14)], fill=NAVY)
        ctext(d, bx, by, "N", F(S(int(17 * sc))), WHITE)
    # forehead compress band (sick)
    if band:
        bw2 = hr * 0.78
        by0, by1 = hy - hr * 0.62, hy - hr * 0.28
        d.rounded_rectangle([cx - bw2, by0, cx + bw2, by1], radius=L(7),
                            fill=WHITE, outline=INK, width=S(3))
        for i in (1, 2):
            yy = by0 + (by1 - by0) * i / 3
            d.line([(cx - bw2 + L(4), yy), (cx + bw2 - L(4), yy)], fill=INK, width=S(2))

    # ---- props in right hand ----
    def _phone_at(hx, hy2):
        d.rounded_rectangle([hx - L(13), hy2 - L(26), hx + L(13), hy2 + L(18)], radius=L(5),
                            fill=PROP, outline=INK, width=ew)
        d.line([(hx - L(5), hy2 - L(18)), (hx + L(5), hy2 - L(18))], fill=INK, width=S(2))
    if hand is not None:  # phone_arm pose: phone at ear
        _phone_at(*hand)
    elif phone and handR is not None:
        hx, hy2 = handR
        d.ellipse([hx - L(11), hy2 - L(11), hx + L(11), hy2 + L(11)], fill=WHITE,
                  outline=INK, width=S(3))
        _phone_at(hx, hy2 - L(6))
    if booklet and handR is not None:
        hx, hy2 = handR
        bw, bh = L(88), L(108)
        x0b, y0b = hx - bw // 2, hy2 - L(10)
        d.rounded_rectangle([x0b, y0b, x0b + bw, y0b + bh], radius=L(5),
                            fill=WHITE, outline=INK, width=S(3))
        ctext(d, x0b + bw // 2, y0b + L(16), "ИНСТРУКЦИЯ", F(S(int(11 * sc))), INK)
        for i in range(4):
            yy = y0b + L(34) + i * L(18)
            d.line([(x0b + L(10), yy), (x0b + bw - L(10), yy)], fill=PROP_EDGE, width=S(3))
            d.line([(x0b + L(10), yy + L(7)), (x0b + bw - L(22), yy + L(7))], fill=PROP_EDGE, width=S(3))
    if thermo and handR is not None:
        hx, hy2 = handR
        ex, ey = hx + L(46), hy2 - L(34)
        d.line([(hx, hy2 - L(6)), (ex, ey)], fill=INK, width=S(10))
        d.line([(hx, hy2 - L(6)), (ex, ey)], fill=WHITE, width=S(5))
        d.ellipse([ex - L(9), ey - L(9), ex + L(9), ey + L(9)], fill=ORANGE, outline=INK, width=S(2))
    if mug and handR is not None:
        hx, hy2 = handR
        mw, mh = L(38), L(40)
        x0m, y0m = hx - L(6), hy2 - mh + L(4)
        d.rounded_rectangle([x0m, y0m, x0m + mw, y0m + mh], radius=L(6),
                            fill=WHITE, outline=INK, width=S(3))
        d.arc([x0m + mw - L(4), y0m + L(8), x0m + mw + L(16), y0m + mh - L(8)],
              -90, 90, fill=INK, width=S(3))
    return hand
