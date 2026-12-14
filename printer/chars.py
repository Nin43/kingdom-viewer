"""Stickman characters: Nin (hero, N badge), Shef (round glasses, violet tie, mustache),
Master Gosha (orange cap, beard, toolbox), Pizzaiolo (chef hat), Barber (beard, apron).
Silhouette-union body with ink outline; pose params per frame."""
import math
from PIL import ImageDraw
from art import *

# mouth states: 0 smile, 1 flat line, 2 dot, 3 oval, 4 big oval

def _arm(cx, cy, ang_deg, length, sign):
    a = math.radians(ang_deg)
    return (cx, cy), (cx + sign * math.sin(a) * length, cy + math.cos(a) * length)

def draw_stick(canvas, cx, floor_y, *, mouth=0, armL=10.0, armR=10.0, phone_arm=False,
               glasses=None, tie=None, mustache=False, badge=False, cap=False,
               cap_color=(64, 64, 74), beard=False, chef=False, apron=False,
               toolbox=False, wrench=False, cash=False, scissors=False,
               scale=1.0, d=None):
    """Draw a stickman. cx, floor_y in 720-space. Angles: degrees from downward vertical,
    positive = outward. phone_arm bends the RIGHT arm into phone-holding pose."""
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
    hand = None            # right hand pos (phone pose)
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
    # beard (chin, below mouth)
    if beard:
        my0 = hy + L(28)
        d.chord([cx - L(26), my0 + L(12), cx + L(26), hy + hr * 0.82], 0, 180, fill=INK)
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
    else:
        d.ellipse([cx - L(11), my - L(5), cx + L(11), my + L(20)], fill=INK)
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
    # apron (barber / cook)
    if apron:
        ax0 = cx - torso_hw * 0.72; ax1 = cx + torso_hw * 0.72
        ay0 = floor_y - L(196); ay1 = floor_y - L(88)
        d.line([(ax0, ay0), (cx - sh_off * 0.6, sh_y + L(6))], fill=INK, width=S(3))
        d.line([(ax1, ay0), (cx + sh_off * 0.6, sh_y + L(6))], fill=INK, width=S(3))
        d.rounded_rectangle([ax0, ay0, ax1, ay1], radius=L(10), fill=PROP, outline=INK, width=S(3))
        d.line([(ax0, floor_y - L(140)), (ax1, floor_y - L(140))], fill=INK, width=S(2))
    # badge N (Nin, center chest)
    if badge:
        bx, by = cx, floor_y - L(182)
        d.ellipse([bx - L(14), by - L(14), bx + L(14), by + L(14)], fill=NAVY)
        ctext(d, bx, by, "N", F(S(int(17 * sc))), WHITE)
    # cap
    if cap:
        d.pieslice([cx - hr * 0.92, hy - hr * 1.05, cx + hr * 0.92, hy + hr * 0.75], 180, 360, fill=cap_color)
        d.rectangle([cx - hr * 0.92, hy - hr * 0.24, cx + hr * 0.92, hy - hr * 0.13], fill=cap_color)
        # visor
        d.rectangle([cx + hr * 0.55, hy - hr * 0.26, cx + hr * 1.25, hy - hr * 0.10], fill=cap_color)
    # chef hat (pizzaiolo)
    if chef:
        d.rounded_rectangle([cx - hr * 0.72, hy - hr * 0.42, cx + hr * 0.72, hy - hr * 0.16],
                            radius=L(4), fill=WHITE, outline=INK, width=S(3))
        d.rounded_rectangle([cx - hr * 0.80, hy - hr * 1.35, cx + hr * 0.80, hy - hr * 0.38],
                            radius=L(22), fill=WHITE, outline=INK, width=S(3))
        for sign in (-0.45, 0.0, 0.45):
            bx = cx + sign * hr
            d.ellipse([bx - L(13), hy - hr * 1.52, bx + L(13), hy - hr * 1.16],
                      fill=WHITE, outline=INK, width=S(3))
    # ---- props in hands ----
    if hand is not None:  # phone
        hx, hy2 = hand
        d.rounded_rectangle([hx - L(13), hy2 - L(24), hx + L(13), hy2 + L(20)], radius=L(5),
                            fill=PROP, outline=INK, width=ew)
    if toolbox and handL is not None:
        hx, hy2 = handL
        bw, bh = L(96), L(58)
        d.rounded_rectangle([hx - bw // 2, hy2 - L(4), hx + bw // 2, hy2 - L(4) + bh],
                            radius=L(8), fill=PROP, outline=INK, width=S(4))
        d.line([(hx - bw // 2, hy2 + L(16)), (hx + bw // 2, hy2 + L(16))], fill=INK, width=S(3))
        d.arc([hx - L(18), hy2 - L(26), hx + L(18), hy2 + L(10)], 180, 360, fill=INK, width=S(5))
        d.rectangle([hx - L(10), hy2 + L(6), hx + L(10), hy2 + L(24)], fill=ORANGE, outline=INK, width=S(2))
    if wrench and handR is not None:
        hx, hy2 = handR
        ex, ey = hx + L(34), hy2 - L(52)
        d.line([(hx, hy2), (ex, ey)], fill=PROP_EDGE, width=S(14))
        d.line([(hx, hy2), (ex, ey)], fill=INK, width=S(4))
        d.pieslice([ex - L(16), ey - L(16), ex + L(16), ey + L(16)], 200, 60, fill=PROP_EDGE, outline=INK, width=S(3))
    if cash and handR is not None:
        hx, hy2 = handR
        cw, ch = L(74), L(42)
        for i in (6, 3, 0):
            d.rectangle([hx - cw // 2, hy2 - ch - i * L(4), hx + cw // 2, hy2 - i * L(4)],
                        fill=WHITE, outline=INK, width=S(3))
        d.rectangle([hx - L(8), hy2 - ch - 6 * L(4), hx + L(8), hy2], fill=ORANGE)
    if scissors and handR is not None:
        hx, hy2 = handR
        for sgn in (-1, 1):
            d.line([(hx, hy2), (hx + sgn * L(22), hy2 - L(46))], fill=INK, width=S(4))
            d.ellipse([hx - sgn * L(16) - L(8), hy2 - L(2), hx - sgn * L(16) + L(8), hy2 + L(14)],
                      outline=INK, width=S(3))
    return hand
