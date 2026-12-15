"""Stickman characters for the boss-goose skit.
Nin: N badge. Shef: round glasses, violet tie, mustache.
Adds: angry brows, lying pose (sofa+reels phone), sitting pose (sofa), goose."""
import math
from PIL import ImageDraw
from art import *

# mouth states: 0 smile, 1 flat line, 2 dot, 3 oval, 4 big oval, 5 frown

def _arm(cx, cy, ang_deg, length, sign):
    a = math.radians(ang_deg)
    return (cx, cy), (cx + sign * math.sin(a) * length, cy + math.cos(a) * length)

def draw_stick(canvas, cx, floor_y, *, mouth=0, armL=10.0, armR=10.0, phone_arm=False,
               glasses=None, tie=None, mustache=False, badge=False, band=False,
               phone=False, booklet=False, thermo=False, mug=False, reels_phone=False,
               angry=False, scale=1.0, d=None):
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
    # angry brows
    if angry:
        d.line([(cx - L(31), hy - L(19)), (cx - L(8), hy - L(9))], fill=INK, width=S(6))
        d.line([(cx + L(31), hy - L(19)), (cx + L(8), hy - L(9))], fill=INK, width=S(6))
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
    if reels_phone and handR is not None:
        hx, hy2 = handR
        pw, ph = L(52), L(92)
        x0p, y0p = hx - pw // 2, hy2 - ph + L(8)
        d.rounded_rectangle([x0p, y0p, x0p + pw, y0p + ph], radius=L(8),
                            fill=INK)
        d.rounded_rectangle([x0p + L(4), y0p + L(4), x0p + pw - L(4), y0p + ph - L(4)],
                            radius=L(6), fill=WHITE)
        for i, col in enumerate((SKYBLUE, SALMON, YELLOW)):
            yy0 = y0p + L(12) + i * L(26)
            d.rectangle([x0p + L(10), yy0, x0p + pw - L(10), yy0 + L(18)], fill=col)
    return hand


def draw_stick_lying(canvas, hx, seat_y, *, mouth=1, scale=2.0, d=None):
    """Hero lying on sofa, head at (hx, head_y), body to the right,
    left arm bent up holding a reels phone above the face."""
    if d is None:
        d = ImageDraw.Draw(canvas)
    hx = S(hx); seat_y = S(seat_y)
    sc = scale
    def L(v): return v * sc
    hy = seat_y - L(38)          # head center
    hr = L(60)
    shapes = []
    # torso: horizontal rounded rect
    shapes.append(("rrect", ((hx + hr - L(10), hy - L(42), hx + hr + L(215), hy + L(50)), L(42))))
    # legs: two capsules extending right
    shapes.append(("poly", capsule_pts((hx + hr + L(205), hy - L(18)),
                                       (hx + hr + L(285), hy - L(26)), L(30))))
    shapes.append(("poly", capsule_pts((hx + hr + L(205), hy + L(34)),
                                       (hx + hr + L(282), hy + L(38)), L(30))))
    # upper arm along body + forearm up
    shapes.append(("poly", capsule_pts((hx + hr + L(40), hy + L(20)),
                                       (hx + hr + L(75), hy - L(6)), L(22))))
    hand = (hx + hr + L(82), hy - L(62))
    shapes.append(("poly", capsule_pts((hx + hr + L(75), hy - L(6)), hand, L(22))))
    shapes.append(("ellipse", (hand[0] - L(12), hand[1] - L(12),
                               hand[0] + L(12), hand[1] + L(12))))
    # head
    shapes.append(("ellipse", (hx - hr, hy - hr, hx + hr, hy + hr)))
    img, x0, y0 = silhouette(shapes, outline=9)
    canvas.paste(img, (x0, y0), img)
    # face: eyes stacked vertically (head sideways), small mouth
    d.ellipse([hx - L(6), hy - L(24), hx + L(4), hy - L(14)], fill=INK)
    d.ellipse([hx - L(6), hy + L(6), hx + L(4), hy + L(16)], fill=INK)
    if mouth >= 2:
        d.ellipse([hx + L(16), hy - L(7), hx + L(30), hy + L(7)], fill=INK)
    else:
        d.arc([hx + L(12), hy - L(8), hx + L(32), hy + L(10)], 195, 345, fill=INK, width=S(4))
    # reels phone in raised hand
    pw, ph = L(58), L(104)
    x0p, y0p = hand[0] - pw // 2, hand[1] - ph + L(10)
    d.rounded_rectangle([x0p, y0p, x0p + pw, y0p + ph], radius=L(9), fill=INK)
    d.rounded_rectangle([x0p + L(4), y0p + L(4), x0p + pw - L(4), y0p + ph - L(4)],
                        radius=L(6), fill=WHITE)
    for i, col in enumerate((SKYBLUE, SALMON, YELLOW)):
        yy0 = y0p + L(14) + i * L(30)
        d.rectangle([x0p + L(10), yy0, x0p + pw - L(10), yy0 + L(20)], fill=col)


def draw_stick_sitting(canvas, cx, seat_y, floor_y, *, mouth=0, armL=14.0, armR=14.0,
                       badge=False, scale=2.0, d=None):
    """Hero sitting on sofa edge, knees bent, feet on floor."""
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
    # legs: thigh forward, shin down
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
    # face
    ew = S(4)
    for sign in (-1, 1):
        ex = cx + sign * L(19)
        d.ellipse([ex - L(5), hy - L(2) - L(5), ex + L(5), hy - L(2) + L(5)], fill=INK)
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
    if badge:
        bx, by = cx, torso_top + L(62)
        d.ellipse([bx - L(14), by - L(14), bx + L(14), by + L(14)], fill=NAVY)
        ctext(d, bx, by, "N", F(S(int(17 * sc))), WHITE)


def draw_goose(canvas, cx, floor_y, *, scale=1.0, tie=None, facing=1, d=None):
    """White goose with orange beak/feet; optional tie at neck base."""
    if d is None:
        d = ImageDraw.Draw(canvas)
    cx = S(cx); floor_y = S(floor_y)
    sc = scale
    def L(v): return v * sc
    f = facing
    body = (cx - L(78), floor_y - L(100), cx + L(72), floor_y - L(16))
    neck0 = (cx + f * L(38), floor_y - L(72))
    neck1 = (cx + f * L(66), floor_y - L(168))
    hhead = (cx + f * L(74), floor_y - L(178))
    hr = L(27)
    tail = [(cx - f * L(72), floor_y - L(92)),
            (cx - f * L(118), floor_y - L(96)),
            (cx - f * L(80), floor_y - L(58))]
    shapes = [("ellipse", body),
              ("poly", capsule_pts(neck0, neck1, L(30))),
              ("ellipse", (hhead[0] - hr, hhead[1] - hr, hhead[0] + hr, hhead[1] + hr)),
              ("poly", tail)]
    img, x0, y0 = silhouette(shapes, outline=8)
    canvas.paste(img, (x0, y0), img)
    # legs + feet
    for lx in (cx - L(18), cx + L(22)):
        d.line([(lx, floor_y - L(18)), (lx, floor_y - L(2))], fill=BEAK, width=S(5))
        d.line([(lx - L(9), floor_y - L(2)), (lx + L(9), floor_y - L(2))], fill=BEAK, width=S(5))
    # beak
    bx = hhead[0] + f * hr
    d.polygon([(bx, hhead[1] - L(8)), (bx + f * L(26), hhead[1] - L(1)),
               (bx, hhead[1] + L(8))], fill=BEAK)
    # eye
    d.ellipse([hhead[0] + f * L(6) - L(5), hhead[1] - L(11),
               hhead[0] + f * L(6) + L(5), hhead[1] - L(1)], fill=INK)
    # wing
    d.arc([cx - L(48), floor_y - L(88), cx + L(40), floor_y - L(28)],
          20, 200, fill=INK, width=S(4))
    # tie at neck base
    if tie:
        tx = neck0[0] + f * L(6); ty0 = neck0[1] + L(2)
        d.polygon([(tx - L(8), ty0), (tx + L(8), ty0), (tx + L(11), ty0 + L(42)),
                   (tx, ty0 + L(58)), (tx - L(11), ty0 + L(42))], fill=tie)
