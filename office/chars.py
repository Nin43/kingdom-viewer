"""Characters for the office series (refs 7-13). Cast differs from coffee:
Nin: square glasses + N badge (hero). Shef: round glasses + tie (boss).
Kli: cap with accent band (client / Gosha). Tren: hair + A4 badge (trainer).
Dir: peaked cap + mustache + tie. Masha: black bob (kept from coffee).
Poses: standing, sitting. Props: mug, packet, wallet, phone."""
import math
from PIL import ImageDraw
from art import *

# mouth states: 0 smile, 1 flat line, 2 dot, 3 oval, 4 big oval, 5 frown

def _arm(cx, cy, ang_deg, length, sign):
    a = math.radians(ang_deg)
    return (cx, cy), (cx + sign * math.sin(a) * length, cy + math.cos(a) * length)


def _mouth(d, cx, hy, mouth, L, ew):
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
    else:
        d.arc([cx - L(13), my - L(2), cx + L(13), my + L(20)], 195, 345, fill=INK, width=ew)


def _square_glasses(d, cx, hy, hr, L):
    for sign in (-1, 1):
        gx = cx + sign * L(21)
        d.rounded_rectangle([gx - L(18), hy - L(2) - L(13), gx + L(18), hy - L(2) + L(13)],
                            radius=L(3), outline=INK, width=S(5))
    d.line([(cx - L(3), hy - L(6)), (cx + L(3), hy - L(6))], fill=INK, width=S(4))
    for sign in (-1, 1):
        gx = cx + sign * L(39)
        d.line([(gx, hy - L(5)), (cx + sign * hr * 0.95, hy - L(9))], fill=INK, width=S(4))


def _round_glasses(d, cx, hy, hr, L):
    """Shef's round glasses."""
    for sign in (-1, 1):
        gx = cx + sign * L(21)
        d.ellipse([gx - L(17), hy - L(2) - L(14), gx + L(17), hy - L(2) + L(14)],
                  outline=INK, width=S(5))
    d.line([(cx - L(4), hy - L(4)), (cx + L(4), hy - L(4))], fill=INK, width=S(4))
    for sign in (-1, 1):
        gx = cx + sign * L(38)
        d.line([(gx, hy - L(4)), (cx + sign * hr * 0.95, hy - L(8))], fill=INK, width=S(4))


def _bob_hair(d, cx, hy, hr, L):
    """Black bob: top cap + side falls + white shine arcs + heart clip."""
    d.chord([cx - hr, hy - hr, cx + hr, hy + hr], 185, 355, fill=INK)
    for sign in (-1, 1):
        x_out = cx + sign * hr
        x_in = cx + sign * (hr - L(22))
        d.rounded_rectangle([min(x_out, x_in), hy - L(20),
                             max(x_out, x_in), hy + hr * 0.66], radius=L(8), fill=INK)
    d.arc([cx + hr * 0.28, hy - hr * 0.78, cx + hr * 0.95, hy + hr * 0.05],
          300, 70, fill=WHITE, width=S(5))
    d.arc([cx + hr * 0.42, hy - hr * 0.55, cx + hr * 0.88, hy - hr * 0.02],
          300, 70, fill=WHITE, width=S(4))
    hx, hy2, r = cx - hr * 0.62, hy - hr * 0.30, L(9)
    d.ellipse([hx - r, hy2 - r * 0.75, hx, hy2 + r * 0.15], fill=WHITE, outline=INK, width=S(2))
    d.ellipse([hx, hy2 - r * 0.75, hx + r, hy2 + r * 0.15], fill=WHITE, outline=INK, width=S(2))
    d.polygon([(hx - r * 0.9, hy2 - r * 0.05), (hx + r * 0.9, hy2 - r * 0.05),
               (hx, hy2 + r)], fill=WHITE, outline=INK)


def _hair_cap(d, cx, hy, hr, L):
    """Short dark hair cap (trainer)."""
    d.chord([cx - hr, hy - hr * 1.02, cx + hr, hy + hr * 0.72], 178, 362, fill=INK)


def _cap(d, cx, hy, hr, L):
    """Peaked cap above head (director)."""
    top_y = hy - hr - L(6)
    d.polygon([(cx - hr * 0.72, hy - hr * 0.55), (cx + hr * 0.72, hy - hr * 0.55),
               (cx + hr * 0.58, top_y - L(26)), (cx - hr * 0.58, top_y - L(26))],
              fill=WHITE, outline=INK)
    d.line([(cx - hr * 0.72, hy - hr * 0.55), (cx + hr * 0.72, hy - hr * 0.55)],
           fill=INK, width=S(5))
    d.line([(cx - hr * 0.58, top_y - L(26)), (cx + hr * 0.58, top_y - L(26))],
           fill=INK, width=S(4))


def _kepka(d, cx, hy, hr, L):
    """Baseball cap with orange band + visor (client / Gosha)."""
    d.pieslice([cx - hr, hy - hr * 1.15, cx + hr, hy + hr * 0.6], 180, 360, fill=WHITE,
               outline=INK, width=S(4))
    d.rectangle([cx - hr, hy - hr * 0.44, cx + hr, hy - hr * 0.16], fill=ORANGE,
                outline=INK, width=S(3))
    d.polygon([(cx - hr * 0.95, hy - hr * 0.30), (cx - hr * 1.55, hy - hr * 0.10),
               (cx - hr * 0.95, hy + hr * 0.02)], fill=WHITE, outline=INK)


def _badge_a4(d, cx, cy, L):
    """Trainer's white A4 chest badge (square with 2 lines)."""
    bx, by = cx, cy
    d.rounded_rectangle([bx - L(15), by - L(17), bx + L(15), by + L(17)], radius=L(3),
                        fill=WHITE, outline=INK, width=S(3))
    d.line([(bx - L(9), by - L(6)), (bx + L(9), by - L(6))], fill=INK, width=S(3))
    d.line([(bx - L(9), by + L(4)), (bx + L(9), by + L(4))], fill=INK, width=S(3))


def draw_stick(canvas, cx, floor_y, *, mouth=0, armL=10.0, armR=10.0, phone_arm=False,
               glasses=None, hair=None, cap=False, tie=None, mustache=False, badge=None,
               phone=False, mug=False, packet=False, wallet=False, paper=False,
               angry=False, scale=1.0, d=None):
    """Draw a stickman. cx, floor_y in 720-space. Angles: degrees from downward vertical.
    badge: None | 'N' | 'A4' (trainer's blank card)."""
    if d is None:
        d = ImageDraw.Draw(canvas)
    cx = S(cx); floor_y = S(floor_y)
    sc = scale
    def L(v): return v * sc
    hy = floor_y - L(315)
    hr = L(68)
    torso_hw = L(39)
    torso_top = floor_y - L(242)
    torso_bot = floor_y - L(80)
    leg_w = L(13); leg_top = floor_y - L(104); leg_bot = floor_y - L(12); leg_off = L(15)
    sh_y = floor_y - L(212); sh_off = L(34)
    arm_len = L(118); arm_w = L(22)

    shapes = []
    hand = None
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

    ew = S(4)
    if hair == "bob":
        _bob_hair(d, cx, hy, hr, L)
    elif hair == "cap":
        _hair_cap(d, cx, hy, hr, L)
    if cap == "peak":
        _cap(d, cx, hy, hr, L)
    elif cap == "kepka":
        _kepka(d, cx, hy, hr, L)
    for sign in (-1, 1):
        ex = cx + sign * L(19)
        d.ellipse([ex - L(5), hy - L(2) - L(5), ex + L(5), hy - L(2) + L(5)], fill=INK)
    if angry:
        d.line([(cx - L(31), hy - L(19)), (cx - L(8), hy - L(9))], fill=INK, width=S(6))
        d.line([(cx + L(31), hy - L(19)), (cx + L(8), hy - L(9))], fill=INK, width=S(6))
    _mouth(d, cx, hy, mouth, L, ew)
    if glasses == "square":
        _square_glasses(d, cx, hy, hr, L)
    elif glasses == "round":
        _round_glasses(d, cx, hy, hr, L)
    if mustache:
        d.ellipse([cx - L(16), hy + L(4), cx - L(1), hy + L(14)], fill=INK)
        d.ellipse([cx + L(1), hy + L(4), cx + L(16), hy + L(14)], fill=INK)
    if tie:
        ty0 = floor_y - L(222); ty1 = floor_y - L(128)
        d.polygon([(cx - L(9), ty0), (cx + L(9), ty0), (cx + L(13), ty1 - L(26)),
                   (cx, ty1), (cx - L(13), ty1 - L(26))], fill=tie)
        d.polygon([(cx - L(7), ty0 - L(14)), (cx + L(7), ty0 - L(14)),
                   (cx + L(9), ty0 + L(2)), (cx - L(9), ty0 + L(2))], fill=tie)
    if badge == "N":
        bx, by = cx, floor_y - L(182)
        d.ellipse([bx - L(14), by - L(14), bx + L(14), by + L(14)], fill=INK)
        ctext(d, bx, by, "N", F(S(int(17 * sc))), WHITE)
    elif badge == "A4":
        _badge_a4(d, cx, floor_y - L(182), L)

    # ---- props ----
    def _phone_at(hx, hy2):
        d.rounded_rectangle([hx - L(13), hy2 - L(26), hx + L(13), hy2 + L(18)], radius=L(5),
                            fill=PROP, outline=INK, width=ew)
        d.line([(hx - L(5), hy2 - L(18)), (hx + L(5), hy2 - L(18))], fill=INK, width=S(2))
    if hand is not None:
        _phone_at(*hand)
    elif phone and handR is not None:
        hx, hy2 = handR
        d.ellipse([hx - L(11), hy2 - L(11), hx + L(11), hy2 + L(11)], fill=WHITE,
                  outline=INK, width=S(3))
        _phone_at(hx, hy2 - L(6))
    if mug and handR is not None:
        hx, hy2 = handR
        mw, mh = L(38), L(40)
        x0m, y0m = hx - L(6), hy2 - mh + L(4)
        d.rounded_rectangle([x0m, y0m, x0m + mw, y0m + mh], radius=L(6),
                            fill=WHITE, outline=INK, width=S(3))
        d.arc([x0m + mw - L(4), y0m + L(8), x0m + mw + L(16), y0m + mh - L(8)],
              -90, 90, fill=INK, width=S(3))
    if packet and handR is not None:
        hx, hy2 = handR
        pw, ph = L(52), L(68)
        x0p, y0p = hx - pw // 2, hy2 - ph + L(10)
        d.rounded_rectangle([x0p, y0p, x0p + pw, y0p + ph], radius=L(4),
                            fill=WHITE, outline=INK, width=S(3))
        ctext(d, x0p + pw // 2, y0p + L(18), "КОФЕ", F(S(int(11 * sc))), INK)
        ctext(d, x0p + pw // 2, y0p + L(38), "3 в 1", F(S(int(12 * sc))), INK)
        d.line([(x0p + L(6), y0p + L(6)), (x0p + pw - L(6), y0p + L(6))], fill=INK, width=S(2))
    if wallet and handR is not None:
        hx, hy2 = handR
        ww, wh = L(62), L(46)
        x0w, y0w = hx - L(8), hy2 - wh + L(6)
        d.rounded_rectangle([x0w, y0w, x0w + ww, y0w + wh], radius=L(6),
                            fill=PROP, outline=INK, width=S(3))
        d.rounded_rectangle([x0w + ww - L(24), y0w + wh // 2 - L(11),
                             x0w + ww - L(2), y0w + wh // 2 + L(11)], radius=L(4),
                            fill=WHITE, outline=INK, width=S(2))
        d.ellipse([x0w + ww - L(17), y0w + wh // 2 - L(3),
                   x0w + ww - L(11), y0w + wh // 2 + L(3)], fill=INK)
    if paper and handR is not None:
        hx, hy2 = handR
        pw2, ph2 = L(56), L(72)
        x0q, y0q = hx - pw2 // 2, hy2 - ph2 + L(8)
        d.rectangle([x0q, y0q, x0q + pw2, y0q + ph2], fill=WHITE, outline=INK, width=S(3))
        for i in range(3):
            yy = y0q + L(18) + i * L(18)
            d.line([(x0q + L(8), yy), (x0q + pw2 - L(8), yy)], fill=INK, width=S(2))
    return hand


def draw_stick_sitting(canvas, cx, seat_y, floor_y, *, mouth=0, armL=14.0, armR=14.0,
                       glasses=None, cap=None, mustache=False, badge=None, scale=1.0, d=None):
    """Stickman sitting (desk / table), knees bent, feet on floor."""
    if d is None:
        d = ImageDraw.Draw(canvas)
    cx = S(cx); seat_y = S(seat_y); floor_y = S(floor_y)
    sc = scale
    def L(v): return v * sc
    hr = L(68)
    torso_hw = L(39)
    torso_top = seat_y - L(178)
    torso_bot = seat_y + L(18)
    hy = torso_top - hr + L(6)
    sh_y = torso_top + L(32); sh_off = L(34)
    arm_len = L(108); arm_w = L(22)
    shapes = []
    for sign, ang in ((-1, armL), (1, armR)):
        px = cx + sign * sh_off
        a = math.radians(ang)
        x1 = px + sign * math.sin(a) * arm_len
        y1 = sh_y + math.cos(a) * arm_len
        shapes.append(("poly", capsule_pts((px, sh_y), (x1, y1), arm_w)))
    for sign in (-1, 1):
        hipx = cx + sign * L(20)
        knee = (cx + sign * L(52), seat_y + L(58))
        foot = (cx + sign * L(56), floor_y - L(10))
        shapes.append(("poly", capsule_pts((hipx, seat_y + L(6)), knee, L(30))))
        shapes.append(("poly", capsule_pts(knee, foot, L(26))))
    shapes.append(("rrect", ((cx - torso_hw, torso_top, cx + torso_hw, torso_bot), L(38))))
    shapes.append(("ellipse", (cx - hr, hy - hr, cx + hr, hy + hr)))
    img, x0, y0 = silhouette(shapes, outline=9)
    canvas.paste(img, (x0, y0), img)
    ew = S(4)
    if cap == "peak":
        _cap(d, cx, hy, hr, L)
    elif cap == "kepka":
        _kepka(d, cx, hy, hr, L)
    for sign in (-1, 1):
        ex = cx + sign * L(19)
        d.ellipse([ex - L(5), hy - L(2) - L(5), ex + L(5), hy - L(2) + L(5)], fill=INK)
    _mouth(d, cx, hy, mouth, L, ew)
    if glasses == "square":
        _square_glasses(d, cx, hy, hr, L)
    elif glasses == "round":
        _round_glasses(d, cx, hy, hr, L)
    if mustache:
        d.ellipse([cx - L(16), hy + L(4), cx - L(1), hy + L(14)], fill=INK)
        d.ellipse([cx + L(1), hy + L(4), cx + L(16), hy + L(14)], fill=INK)
    if badge == "N":
        bx, by = cx, torso_top + L(62)
        d.ellipse([bx - L(14), by - L(14), bx + L(14), by + L(14)], fill=INK)
        ctext(d, bx, by, "N", F(S(int(17 * sc))), WHITE)
    elif badge == "A4":
        _badge_a4(d, cx, torso_top + L(62), L)
