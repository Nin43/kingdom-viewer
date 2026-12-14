"""Stickman characters: Nin (hero, N badge), Shef (round glasses, violet tie, mustache),
Arenдодатель (cap). Silhouette-union body with ink outline; pose params per frame."""
import math
from PIL import ImageDraw
from art import *

# mouth states: 0 smile, 1 flat line, 2 dot, 3 oval, 4 big oval

def _arm(cx, cy, ang_deg, length, sign):
    a = math.radians(ang_deg)
    return (cx, cy), (cx + sign * math.sin(a) * length, cy + math.cos(a) * length)

def draw_stick(canvas, cx, floor_y, *, mouth=0, armL=10.0, armR=10.0, phone_arm=False,
               glasses=None, tie=None, mustache=False, badge=False, cap=False,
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
    hand = None
    for sign, ang in ((-1, armL), (1, armR)):
        px = cx + sign * sh_off
        if phone_arm and sign > 0:
            # upper arm down-forward, forearm up to head side
            (x0, y0), (ex, ey) = _arm(px, sh_y, 55, L(72), sign)
            shapes.append(("poly", capsule_pts((x0, y0), (ex, ey), arm_w)))
            hx, hy2 = cx + sign * L(72), hy - L(6)
            shapes.append(("poly", capsule_pts((ex, ey), (hx, hy2), arm_w)))
            shapes.append(("ellipse", (hx - L(12), hy2 - L(12), hx + L(12), hy2 + L(12))))
            hand = (hx, hy2)
        else:
            (x0, y0), (x1, y1) = _arm(px, sh_y, ang, arm_len, sign)
            shapes.append(("poly", capsule_pts((x0, y0), (x1, y1), arm_w)))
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
    # badge N (Nin, center chest)
    if badge:
        bx, by = cx, floor_y - L(182)
        d.ellipse([bx - L(14), by - L(14), bx + L(14), by + L(14)], fill=NAVY)
        ctext(d, bx, by, "N", F(S(int(17 * sc))), WHITE)
    # cap (Arenдодатель)
    if cap:
        d.pieslice([cx - hr * 0.92, hy - hr * 1.05, cx + hr * 0.92, hy + hr * 0.75], 180, 360, fill=(64, 64, 74))
        d.rectangle([cx - hr * 0.92, hy - hr * 0.24, cx + hr * 0.92, hy - hr * 0.13], fill=(64, 64, 74))
    # phone in hand
    if hand is not None:
        hx, hy2 = hand
        d.rounded_rectangle([hx - L(13), hy2 - L(24), hx + L(13), hy2 + L(20)], radius=L(5),
                            fill=PROP, outline=INK, width=ew)
    return hand
