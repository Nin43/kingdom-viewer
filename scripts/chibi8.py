#!/usr/bin/env python3
"""chibi8.py — code-drawn 2D chibi engine v2 (flat colors, thick outlines, big faces).
Fixes v1: anime eyes (big iris, thick lash), brows over bangs, smaller mouth lower,
Lika hair shows the face, silver ponytails behind, compact closeup shoulders.
"""
import math
from pathlib import Path

from PIL import Image, ImageDraw

SS = 3

OUTLINE = (24, 18, 38)
SKIN = (255, 227, 200)
BLUSH = (255, 132, 160)
WTE = (255, 255, 255)
MOUTH_D = (92, 32, 38)
TONGUE = (255, 120, 130)

CHARS = {
    "nin": {
        "hair": (36, 30, 56), "hair2": (58, 48, 82),
        "jacket": (255, 198, 36), "jacket2": (232, 172, 20), "tee": (26, 20, 42),
        "shirt": (58, 108, 218), "pants": (42, 58, 108), "shoes": (226, 62, 62),
        "iris": (122, 72, 42),
    },
    "lika": {
        "hair": (30, 24, 50), "hair2": (52, 42, 76),
        "dress": (34, 28, 54), "bag": (255, 150, 182), "socks": (40, 54, 104),
        "shoes": (226, 62, 62), "iris": (132, 78, 46),
    },
    "orange": {
        "hair": (246, 132, 42), "hair2": (255, 168, 92),
        "hoodie": (250, 142, 52), "hoodie2": (228, 118, 32), "jeans": (72, 102, 172),
        "shoes": (250, 250, 250), "iris": (72, 172, 92),
    },
    "silver": {
        "hair": (222, 226, 238), "hair2": (196, 202, 222),
        "jacket": (250, 250, 255), "jacket2": (34, 30, 52), "skirt": (250, 250, 255),
        "leg": (34, 30, 52), "shoes": (250, 250, 255), "iris": (152, 92, 222),
    },
}

EXPR = {
    "neutral": {"eye": "open",  "brow": 0,   "mouth": "closed", "blush": 0},
    "smile":   {"eye": "open",  "brow": 0,   "mouth": "smile",  "blush": 0},
    "angry":   {"eye": "narrow","brow": -24, "mouth": "grit",   "blush": 0},
    "shock":   {"eye": "wide",  "brow": 16,  "mouth": "o",      "blush": 0, "sweat": 1},
    "blush":   {"eye": "half",  "brow": 8,   "mouth": "small",  "blush": 1},
    "love":    {"eye": "heart", "brow": 0,   "mouth": "smile",  "blush": 1},
    "sad":     {"eye": "open",  "brow": 18,  "mouth": "wavy",   "blush": 0, "tear": 1},
    "smug":    {"eye": "half",  "brow": -8,  "mouth": "smirk",  "blush": 0},
    "happy":   {"eye": "arc",   "brow": 0,   "mouth": "smile",  "blush": 1},
}


def stroke_poly(dr, pts, color, w):
    n = len(pts)
    for i in range(n):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % n]
        dr.line((x1, y1, x2, y2), fill=color, width=int(w))
    r = w / 2
    for x, y in pts:
        dr.ellipse((x - r, y - r, x + r, y + r), fill=color)


def poly(dr, pts, fill, ow=0, oc=OUTLINE):
    dr.polygon(pts, fill=fill)
    if ow:
        stroke_poly(dr, pts, oc, ow)


def ell(dr, box, fill, ow=0, oc=OUTLINE):
    dr.ellipse(box, fill=fill)
    if ow:
        x0, y0, x1, y1 = box
        dr.ellipse((x0 - ow / 2, y0 - ow / 2, x1 + ow / 2, y1 + ow / 2), outline=oc, width=int(ow))


def rr(dr, box, rad, fill, ow=0, oc=OUTLINE):
    dr.rounded_rectangle(box, radius=rad, fill=fill)
    if ow:
        x0, y0, x1, y1 = box
        dr.rounded_rectangle((x0 - ow / 2, y0 - ow / 2, x1 + ow / 2, y1 + ow / 2),
                             radius=rad + ow / 2, outline=oc, width=int(ow))


def capsule(dr, x1, y1, x2, y2, w, fill, ow=0, oc=OUTLINE):
    if ow:
        dr.line((x1, y1, x2, y2), fill=oc, width=int(w + ow))
        r = (w + ow) / 2
        for x, y in ((x1, y1), (x2, y2)):
            dr.ellipse((x - r, y - r, x + r, y + r), fill=oc)
    dr.line((x1, y1, x2, y2), fill=fill, width=int(w))
    r = w / 2
    for x, y in ((x1, y1), (x2, y2)):
        dr.ellipse((x - r, y - r, x + r, y + r), fill=fill)


def heart_pts(cx, cy, s):
    pts = []
    for i in range(24):
        a = i / 24 * 2 * math.pi
        x = 16 * math.sin(a) ** 3
        y = -(13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a))
        pts.append((cx + x * s / 16, cy + y * s / 16))
    return pts


# eye geometry: center y = +0.05R, sclera half 0.40R x 0.46R, iris 0.30R

def draw_eyes(dr, hx, hy, R, style, iris_col, blink=False):
    ex, ey = 0.45 * R, 0.05 * R
    sw, sh = 0.38 * R, 0.46 * R
    if style == "wide":
        sw, sh = 0.44 * R, 0.52 * R
    elif style == "narrow":
        sh = 0.34 * R
    elif style == "half":
        sh = 0.32 * R
    for sgn in (-1, 1):
        cx, cy = hx + sgn * ex, hy + ey
        if blink or style == "arc":
            dr.arc((cx - sw, cy - sh * 1.2, cx + sw, cy + sh * 1.2), 200, 340,
                   fill=OUTLINE, width=int(0.10 * R))
            continue
        if style == "heart":
            poly(dr, heart_pts(cx, cy, sh * 1.15), (255, 92, 132), ow=0.05 * R)
            ell(dr, (cx - 0.10 * R, cy - 0.14 * R, cx - 0.02 * R, cy - 0.06 * R), WTE)
            continue
        # sclera (no outline; dark ring comes from iris + lash)
        rr(dr, (cx - sw, cy - sh, cx + sw, cy + sh), sh * 0.85, WTE)
        ir = 0.30 * R if style != "wide" else 0.23 * R
        icx, icy = cx + 0.02 * R * sgn, cy + 0.07 * R
        ell(dr, (icx - ir - 0.03 * R, icy - ir - 0.03 * R,
                 icx + ir + 0.03 * R, icy + ir + 0.03 * R), OUTLINE)
        ell(dr, (icx - ir, icy - ir, icx + ir, icy + ir), iris_col)
        pr = ir * 0.46
        ell(dr, (icx - pr, icy - pr * 0.9, icx + pr, icy + pr * 1.1), OUTLINE)
        hr1 = ir * 0.38
        ell(dr, (icx - hr1 - 0.06 * R, icy - hr1 - 0.10 * R,
                 icx + hr1 - 0.06 * R, icy + hr1 - 0.10 * R), WTE)
        hr2 = ir * 0.17
        ell(dr, (icx - hr2 + 0.11 * R, icy - hr2 + 0.11 * R,
                 icx + hr2 + 0.11 * R, icy + hr2 + 0.11 * R), WTE)
        # solid dark lash cap over the top of the eye
        rr(dr, (cx - sw * 1.05, cy - sh * 1.06, cx + sw * 1.05, cy - sh * 0.50),
           sh * 0.22, OUTLINE)


def draw_brows(dr, hx, hy, R, ang):
    ex = 0.45 * R
    by = hy - 0.72 * R
    w, h = 0.22 * R, 0.04 * R
    for sgn in (-1, 1):
        cx = hx + sgn * ex
        a = math.radians(ang * sgn)
        pts = []
        for px, py in ((cx - w / 2, by - h / 2), (cx + w / 2, by - h / 2),
                       (cx + w / 2, by + h / 2), (cx - w / 2, by + h / 2)):
            dx, dy = px - cx, py - by
            pts.append((cx + dx * math.cos(a) - dy * math.sin(a),
                        by + dx * math.sin(a) + dy * math.cos(a)))
        poly(dr, pts, OUTLINE)


def mouth_shapes(dr, hx, hy, R, state):
    mx, my = hx, hy + 0.58 * R
    if state == "closed":
        rr(dr, (mx - 0.15 * R, my - 0.035 * R, mx + 0.15 * R, my + 0.035 * R),
           0.035 * R, MOUTH_D)
    elif state == "small":
        rr(dr, (mx - 0.10 * R, my - 0.03 * R, mx + 0.10 * R, my + 0.05 * R),
           0.04 * R, MOUTH_D)
    elif state == "smile":
        ell(dr, (mx - 0.19 * R, my - 0.10 * R, mx + 0.19 * R, my + 0.15 * R), MOUTH_D)
        rr(dr, (mx - 0.15 * R, my - 0.10 * R, mx + 0.15 * R, my - 0.035 * R),
           0.03 * R, WTE)
        ell(dr, (mx - 0.09 * R, my + 0.04 * R, mx + 0.09 * R, my + 0.15 * R), TONGUE)
    elif state == "half":
        ell(dr, (mx - 0.13 * R, my - 0.04 * R, mx + 0.13 * R, my + 0.08 * R), MOUTH_D)
    elif state == "o":
        ell(dr, (mx - 0.12 * R, my - 0.12 * R, mx + 0.12 * R, my + 0.12 * R), MOUTH_D)
    elif state == "grit":
        rr(dr, (mx - 0.18 * R, my - 0.07 * R, mx + 0.18 * R, my + 0.07 * R),
           0.05 * R, WTE, ow=0.04 * R)
        dr.line((mx - 0.14 * R, my, mx + 0.14 * R, my), fill=OUTLINE, width=int(0.03 * R))
    elif state == "wavy":
        pts = [(mx - 0.17 * R, my + 0.04 * R), (mx - 0.085 * R, my - 0.04 * R),
               (mx, my + 0.04 * R), (mx + 0.085 * R, my - 0.04 * R),
               (mx + 0.17 * R, my + 0.04 * R)]
        for i in range(len(pts) - 1):
            dr.line((*pts[i], *pts[i + 1]), fill=MOUTH_D, width=int(0.05 * R))
    elif state == "smirk":
        dr.arc((mx - 0.17 * R, my - 0.13 * R, mx + 0.17 * R, my + 0.09 * R),
               20, 160, fill=MOUTH_D, width=int(0.05 * R))


def draw_face_base(dr, hx, hy, R, ch, expr_name, mouth_state=None, blink=False):
    c = CHARS[ch]
    e = EXPR[expr_name]
    ell(dr, (hx - 0.95 * R, hy - 1.0 * R, hx + 0.95 * R, hy + 1.0 * R), SKIN, ow=0.06 * R)
    if e.get("blush"):
        for sgn in (-1, 1):
            ell(dr, (hx + sgn * 0.52 * R - 0.21 * R, hy + 0.30 * R,
                     hx + sgn * 0.52 * R + 0.21 * R, hy + 0.50 * R), BLUSH)
    draw_eyes(dr, hx, hy, R, e["eye"], c["iris"], blink=blink)
    mouth_shapes(dr, hx, hy, R, mouth_state if mouth_state is not None else e["mouth"])


def draw_face_over(dr, hx, hy, R, ch, expr_name):
    """brows + extras drawn AFTER hair so they stay visible."""
    e = EXPR[expr_name]
    draw_brows(dr, hx, hy, R, e["brow"])
    if e.get("tear"):
        x0, y0 = hx - 0.50 * R, hy + 0.36 * R
        ell(dr, (x0 - 0.07 * R, y0, x0 + 0.07 * R, y0 + 0.22 * R), (140, 200, 255), ow=0.03 * R)
    if e.get("sweat"):
        x0, y0 = hx + 0.80 * R, hy - 0.78 * R
        ell(dr, (x0 - 0.10 * R, y0 - 0.13 * R, x0 + 0.10 * R, y0 + 0.13 * R),
            (140, 200, 255), ow=0.035 * R)


# ---------- hair ----------

def draw_hair_back(dr, hx, hy, R, ch):
    c = CHARS[ch]
    if ch in ("lika", "silver"):
        rr(dr, (hx - 1.12 * R, hy - 1.15 * R, hx + 1.12 * R, hy + 1.35 * R),
           0.52 * R, c["hair"], ow=0.06 * R)
        if ch == "silver":
            for sgn in (-1, 1):
                px, py = hx + sgn * 0.88 * R, hy - 0.32 * R
                capsule(dr, px, py, px + sgn * 0.62 * R, py + 0.55 * R, 0.36 * R,
                        c["hair"], ow=0.05 * R)
                bx, byy = px + sgn * 0.16 * R, py + 0.12 * R
                rr(dr, (bx - 0.19 * R, byy - 0.10 * R, bx + 0.19 * R, byy + 0.10 * R),
                   0.05 * R, c["jacket2"])
    else:
        ell(dr, (hx - 1.04 * R, hy - 1.12 * R, hx + 1.04 * R, hy + 0.65 * R),
            c["hair"], ow=0.06 * R)


def draw_hair_front(dr, hx, hy, R, ch):
    c = CHARS[ch]
    if ch in ("lika", "silver"):
        # bangs cap + zigzag edge (above the eyes)
        rr(dr, (hx - 1.0 * R, hy - 1.12 * R, hx + 1.0 * R, hy - 0.60 * R),
           0.5 * R, c["hair"], ow=0.06 * R)
        pts = [(hx - 1.0 * R, hy - 0.72 * R)]
        for i in range(5):
            x = hx - 1.0 * R + i * 0.4 * R
            pts += [(x + 0.18 * R, hy - 0.46 * R), (x + 0.38 * R, hy - 0.72 * R)]
        pts += [(hx + 1.0 * R, hy - 0.72 * R), (hx + 1.0 * R, hy - 1.1 * R),
                (hx - 1.0 * R, hy - 1.1 * R)]
        poly(dr, pts, c["hair"])
        if ch == "lika":
            for sgn in (-1, 1):
                rr(dr, (hx + sgn * 1.02 * R - 0.13 * R, hy - 0.55 * R,
                        hx + sgn * 1.02 * R + 0.13 * R, hy + 1.05 * R), 0.12 * R,
                   c["hair"], ow=0.05 * R)
    elif ch == "nin":
        pts = [(hx - 1.1 * R, hy - 0.55 * R)]
        spikes = [(-0.88, -1.02), (-0.55, -1.32), (-0.18, -1.1), (0.18, -1.38),
                  (0.55, -1.12), (0.88, -1.3), (1.05, -0.92)]
        for sx, sy in spikes:
            pts.append((hx + (sx - 0.14) * R, hy + (sy + 0.28) * R))
            pts.append((hx + (sx + 0.12) * R, hy + (sy - 0.02) * R))
        pts += [(hx + 1.1 * R, hy - 0.55 * R)]
        poly(dr, pts, c["hair"], ow=0.055 * R)
        for sgn in (-1, 1):
            poly(dr, [(hx + sgn * 0.86 * R, hy - 0.62 * R),
                      (hx + sgn * 1.08 * R, hy - 0.5 * R),
                      (hx + sgn * 0.98 * R, hy + 0.25 * R)], c["hair"], ow=0.05 * R)
    else:  # orange
        pts = [(hx - 1.1 * R, hy - 0.55 * R)]
        spikes = [(-0.82, -1.12), (-0.42, -1.42), (-0.02, -1.18), (0.38, -1.45),
                  (0.75, -1.15), (1.02, -0.9)]
        for sx, sy in spikes:
            pts.append((hx + (sx - 0.16) * R, hy + (sy + 0.3) * R))
            pts.append((hx + (sx + 0.14) * R, hy + (sy - 0.02) * R))
        pts += [(hx + 1.1 * R, hy - 0.55 * R)]
        poly(dr, pts, c["hair"], ow=0.055 * R)
        for sgn in (-1, 1):
            poly(dr, [(hx + sgn * 0.86 * R, hy - 0.62 * R),
                      (hx + sgn * 1.08 * R, hy - 0.5 * R),
                      (hx + sgn * 0.98 * R, hy + 0.22 * R)], c["hair"], ow=0.05 * R)


# ---------- body ----------

def top_color(c):
    for k in ("jacket", "dress", "hoodie"):
        if k in c:
            return c[k]
    return c["jacket"]


def leg_color(c):
    for k in ("leg", "pants", "jeans"):
        if k in c:
            return c[k]
    return c["jacket2"]


def draw_body(dr, hx, hy, R, ch, pose):
    c = CHARS[ch]
    ty = hy + 1.02 * R
    ow = 0.055 * R
    if pose == "closeup":
        rr(dr, (hx - 1.3 * R, ty + 0.35 * R, hx + 1.3 * R, ty + 1.6 * R),
           0.5 * R, top_color(c), ow=ow)
        if ch == "lika":
            poly(dr, [(hx - 0.42 * R, ty + 0.32 * R), (hx, ty + 0.85 * R),
                      (hx + 0.42 * R, ty + 0.32 * R)], WTE, ow=ow * 0.7)
        return
    if pose == "bust":
        b0 = ty + 0.18 * R
        top = top_color(c)
        rr(dr, (hx - 0.86 * R, b0, hx + 0.86 * R, ty + 1.9 * R), 0.30 * R, top, ow=ow)
        if ch == "nin":
            rr(dr, (hx - 0.30 * R, b0 + 0.06 * R, hx + 0.30 * R, ty + 1.7 * R),
               0.18 * R, c["tee"], ow=ow * 0.8)
            for sgn in (-1, 1):
                rr(dr, (hx + sgn * 0.86 * R - 0.16 * R, b0 + 0.2 * R,
                        hx + sgn * 0.86 * R + 0.16 * R, ty + 1.85 * R),
                   0.12 * R, c["jacket2"], ow=ow * 0.7)
        if ch == "lika":
            rr(dr, (hx - 0.34 * R, b0 - 0.10 * R, hx + 0.34 * R, b0 + 0.35 * R),
               0.16 * R, WTE, ow=ow * 0.8)
            capsule(dr, hx - 0.62 * R, b0 + 0.2 * R, hx + 0.5 * R, ty + 1.6 * R,
                    0.11 * R, c["bag"], ow=ow * 0.6)
        return
    b0 = ty + 0.15 * R
    body_h = 1.95 * R
    top = top_color(c)
    rr(dr, (hx - 0.82 * R, b0, hx + 0.82 * R, b0 + body_h * 0.62), 0.28 * R, top, ow=ow)
    if ch == "nin":
        rr(dr, (hx - 0.28 * R, b0 + 0.05 * R, hx + 0.28 * R, b0 + body_h * 0.58),
           0.16 * R, c["tee"], ow=ow * 0.8)
        rr(dr, (hx - 0.5 * R, b0 + body_h * 0.55, hx + 0.5 * R, b0 + body_h * 0.72),
           0.12 * R, c["shirt"], ow=ow * 0.8)
        rr(dr, (hx - 0.72 * R, b0 + body_h * 0.66, hx + 0.72 * R, b0 + body_h * 1.12),
           0.2 * R, c["pants"], ow=ow)
    elif ch == "lika":
        poly(dr, [(hx - 0.78 * R, b0 + body_h * 0.18), (hx + 0.78 * R, b0 + body_h * 0.18),
                  (hx + 1.02 * R, b0 + body_h * 0.95), (hx - 1.02 * R, b0 + body_h * 0.95)],
             c["dress"], ow=ow)
        capsule(dr, hx - 0.68 * R, b0 + 0.32 * R, hx + 0.52 * R, b0 + body_h * 0.86,
                0.13 * R, c["bag"], ow=ow * 0.6)
    elif ch == "orange":
        rr(dr, (hx - 0.72 * R, b0 + body_h * 0.60, hx + 0.72 * R, b0 + body_h * 1.12),
           0.2 * R, c["jeans"], ow=ow)
    else:
        poly(dr, [(hx - 0.72 * R, b0 + body_h * 0.22), (hx + 0.72 * R, b0 + body_h * 0.22),
                  (hx + 0.92 * R, b0 + body_h * 0.72), (hx - 0.92 * R, b0 + body_h * 0.72)],
             c["skirt"], ow=ow)
        rr(dr, (hx - 0.62 * R, b0 + body_h * 0.70, hx + 0.62 * R, b0 + body_h * 1.12),
           0.16 * R, c["leg"], ow=ow)
    if ch != "lika":
        for sgn in (-1, 1):
            capsule(dr, hx + sgn * 0.34 * R, b0 + body_h * 1.05,
                    hx + sgn * 0.34 * R, b0 + body_h * 1.42, 0.26 * R,
                    leg_color(c), ow=ow * 0.8)
    else:
        for sgn in (-1, 1):
            capsule(dr, hx + sgn * 0.34 * R, b0 + body_h * 0.98,
                    hx + sgn * 0.34 * R, b0 + body_h * 1.42, 0.24 * R, SKIN, ow=ow * 0.8)
            capsule(dr, hx + sgn * 0.34 * R, b0 + body_h * 1.18,
                    hx + sgn * 0.34 * R, b0 + body_h * 1.42, 0.26 * R,
                    c["socks"], ow=ow * 0.7)
    for sgn in (-1, 1):
        rr(dr, (hx + sgn * 0.34 * R - 0.30 * R, b0 + body_h * 1.38,
                hx + sgn * 0.34 * R + 0.30 * R, b0 + body_h * 1.62),
           0.12 * R, c["shoes"], ow=ow)
    if pose == "wave":
        capsule(dr, hx - 0.86 * R, b0 + 0.3 * R, hx - 1.25 * R, b0 + body_h * 0.8,
                0.28 * R, top, ow=ow)
        capsule(dr, hx + 0.86 * R, b0 + 0.3 * R, hx + 1.35 * R, b0 - 0.35 * R,
                0.28 * R, top, ow=ow)
        ell(dr, (hx + 1.18 * R, b0 - 0.72 * R, hx + 1.58 * R, b0 - 0.32 * R), SKIN, ow=ow)
    elif pose == "arms_up":
        for sgn in (-1, 1):
            capsule(dr, hx + sgn * 0.86 * R, b0 + 0.3 * R,
                    hx + sgn * 1.3 * R, b0 - 0.5 * R, 0.28 * R, top, ow=ow)
            ell(dr, (hx + sgn * 1.3 * R - 0.2 * R, b0 - 0.85 * R,
                     hx + sgn * 1.3 * R + 0.2 * R, b0 - 0.45 * R), SKIN, ow=ow)
    elif pose == "clasp":
        for sgn in (-1, 1):
            capsule(dr, hx + sgn * 0.86 * R, b0 + 0.3 * R,
                    hx + sgn * 0.35 * R, b0 + body_h * 0.62, 0.26 * R, top, ow=ow)
    else:
        for sgn in (-1, 1):
            capsule(dr, hx + sgn * 0.86 * R, b0 + 0.3 * R,
                    hx + sgn * 1.02 * R, b0 + body_h * 0.85, 0.28 * R, top, ow=ow)
            ell(dr, (hx + sgn * 1.02 * R - 0.17 * R, b0 + body_h * 0.82,
                     hx + sgn * 1.02 * R + 0.17 * R, b0 + body_h * 1.02), SKIN, ow=ow * 0.8)


POSE_CANVAS = {
    "closeup": (760, 820, 380, 320, 230),
    "bust":    (720, 1040, 360, 330, 185),
    "stand":   (720, 1180, 360, 275, 128),
    "wave":    (760, 1180, 380, 275, 128),
    "arms_up": (760, 1180, 380, 275, 128),
    "clasp":   (720, 1180, 360, 275, 128),
}


def render_sprite(ch, pose, expr, mouth_state=None, blink=False):
    w, h, hx, hy, R = POSE_CANVAS[pose]
    img = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0))
    dr = ImageDraw.Draw(img)
    k = SS
    draw_hair_back(dr, hx * k, hy * k, R * k, ch)
    draw_body(dr, hx * k, hy * k, R * k, ch, pose)
    draw_face_base(dr, hx * k, hy * k, R * k, ch, expr, mouth_state=mouth_state, blink=blink)
    draw_hair_front(dr, hx * k, hy * k, R * k, ch)
    draw_face_over(dr, hx * k, hy * k, R * k, ch, expr)
    img = img.resize((w, h), Image.LANCZOS)
    meta = {"w": w, "h": h, "hx": hx, "hy": hy, "R": R,
            "mouth_y": hy + 0.58 * R, "eye_y": hy + 0.05 * R}
    return img, meta
