# -*- coding: utf-8 -*-
"""mannequin_engine.py — рисованный 3D-стиль манекенов (как Thought-Splice):
капсульные тела, круглые маски-смайлы, градиентная объёмная штриховка."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

YELLOW = (245, 166, 35)
YELLOW_HI = (255, 205, 90)
YELLOW_LO = (170, 100, 15)
WHITE = (238, 238, 242)
WHITE_LO = (168, 170, 182)
GREY = (105, 108, 118)
GREY_HI = (140, 143, 152)
GREY_LO = (62, 64, 74)
RED = (215, 40, 45)
BLUE = (40, 110, 235)
INK = (18, 20, 28)

def lerp(a, b, t):
    return a + (b - a) * t

def ease(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)

def _grad_circle(d, cx, cy, r, hi, lo, ang=-0.7):
    """круг с радиальным градиентом (псевдо-3D)"""
    steps = 26
    for i in range(steps, 0, -1):
        t = i / steps
        col = tuple(int(lerp(hi[k], lo[k], t)) for k in range(3))
        rr = r * (0.35 + 0.65 * t)
        ox = cx + math.cos(ang) * r * 0.28 * (1 - t)
        oy = cy + math.sin(ang) * r * 0.28 * (1 - t)
        d.ellipse([ox - rr, oy - rr, ox + rr, oy + rr], fill=col)

def capsule(d, x0, y0, x1, y1, w, hi, lo, outline=INK):
    """капсула с продольным градиентом — псевдообъём"""
    steps = 14
    dx, dy = x1 - x0, y1 - y0
    ln = math.hypot(dx, dy) or 1e-6
    nx, ny = -dy / ln, dx / ln
    for i in range(steps, 0, -1):
        t = i / steps
        col = tuple(int(lerp(hi[k], lo[k], t * 0.9)) for k in range(3))
        ww = w * (0.5 + 0.5 * t)
        off = w * 0.22 * (1 - t)
        ox, oy = nx * off, ny * off
        d.line([x0 + ox, y0 + oy, x1 + ox, y1 + oy], fill=col, width=int(ww))
        r = ww / 2
        d.ellipse([x0 + ox - r, y0 + oy - r, x0 + ox + r, y0 + oy + r], fill=col)
        d.ellipse([x1 + ox - r, y1 + oy - r, x1 + ox + r, y1 + oy + r], fill=col)

def smiley_head(img, cx, cy, r, hero=True, tilt=0.0, glow=0.0):
    """круглая маска-смайл: радиальный градиент + глаза/улыбка + красный ремешок"""
    d = ImageDraw.Draw(img)
    hi, lo = (YELLOW_HI, YELLOW_LO) if hero else (GREY_HI, GREY_LO)
    _grad_circle(d, cx, cy, r, hi, lo)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=INK, width=max(2, int(r * 0.08)))
    if hero:
        ex = r * 0.34
        ey = cy - r * 0.18
        ew = max(2, int(r * 0.13))
        d.arc([cx - ex - r * 0.22, ey - r * 0.28, cx - ex + r * 0.22, ey + r * 0.12], 200, 340, fill=INK, width=ew)
        d.arc([cx + ex - r * 0.22, ey - r * 0.28, cx + ex + r * 0.22, ey + r * 0.12], 200, 340, fill=INK, width=ew)
        d.arc([cx - r * 0.52, cy - r * 0.10, cx + r * 0.52, cy + r * 0.68], 15, 165, fill=INK, width=max(2, int(r * 0.14)))
    else:
        ex = r * 0.32
        ey = cy - r * 0.12
        ew = max(2, int(r * 0.10))
        d.ellipse([cx - ex - r * 0.13, ey - r * 0.16, cx - ex + r * 0.13, ey + r * 0.16], fill=INK)
        d.ellipse([cx + ex - r * 0.13, ey - r * 0.16, cx + ex + r * 0.13, ey + r * 0.16], fill=INK)
        d.line([cx - r * 0.42, cy + r * 0.42, cx + r * 0.42, cy + r * 0.42], fill=INK, width=max(2, int(r * 0.10)))
    # красный ремешок + пряжка
    by = cy + r * 0.36
    d.arc([cx - r, by - r * 0.5, cx + r, by + r * 0.5], 190, 350, fill=RED, width=max(2, int(r * 0.10)))
    bx = cx + r * 0.86 * (1 if tilt >= 0 else -1)
    bs = max(3, int(r * 0.20))
    d.rectangle([bx - bs, by - bs, bx + bs, by + bs], fill=RED, outline=INK, width=max(1, int(r * 0.05)))
    if glow > 0:
        gl = Image.new("RGBA", img.size, (0, 0, 0, 0))
        gd = ImageDraw.Draw(gl)
        rr = int(r * (1.6 + glow))
        gd.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=(255, 190, 80, int(70 * min(1, glow))))
        img.alpha_composite(gl)

def draw_figure(img, x, y, h, hero=False, phase=0.0, pose="stand", t=0.0, face=1, child=False, glow=0.0):
    """фигура целиком. (x,y) — точка опоры (стопы). h — рост в px.
    pose: stand|walk|type|sit|reach|hold|lift|back
    face: 1 вправо, -1 влево"""
    d = ImageDraw.Draw(img)
    suit_hi, suit_lo = (WHITE, WHITE_LO) if (hero or child) else (GREY_HI, GREY_LO)
    head_r = h * 0.16
    bob = math.sin(t * 2.2 + phase * 6.28) * h * 0.008
    hip_y = y - h * 0.42 + bob
    sh_y = y - h * 0.78 + bob
    hx = x
    hy = sh_y - head_r * 1.25 + bob
    sw = math.sin(phase * 2 * math.pi)
    legs = []
    if pose in ("walk",):
        legs = [(x - h * 0.05, hip_y, x - h * 0.05 + sw * h * 0.16 * face, y - abs(sw) * h * 0.03),
                (x + h * 0.05, hip_y, x + h * 0.05 - sw * h * 0.16 * face, y - abs(-sw) * h * 0.03)]
    elif pose == "sit":
        hip_y = y - h * 0.30
        sh_y = y - h * 0.66
        hy = sh_y - head_r * 1.25
        legs = [(x, hip_y, x + face * h * 0.22, hip_y + h * 0.02),
                (x + face * h * 0.22, hip_y + h * 0.02, x + face * h * 0.24, y),
                (x, hip_y + h * 0.02, x + face * h * 0.18, hip_y + h * 0.06),
                (x + face * h * 0.18, hip_y + h * 0.06, x + face * h * 0.20, y)]
    else:
        legs = [(x - h * 0.06, hip_y, x - h * 0.07, y), (x + h * 0.06, hip_y, x + h * 0.07, y)]
    for (a0, b0, a1, b1) in legs:
        capsule(d, a0, b0, a1, b1, h * 0.075, suit_hi, suit_lo)
    # торс
    if pose == "sit":
        capsule(d, x, hip_y, x - face * h * 0.02, sh_y, h * 0.13, suit_hi, suit_lo)
    else:
        capsule(d, x, hip_y, x, sh_y, h * 0.14, suit_hi, suit_lo)
    # руки
    asw = sw if pose == "walk" else math.sin(t * 2.2 + phase * 3) * 0.15
    aw = h * 0.06
    if pose == "type":
        ty = sh_y + h * 0.16
        t1 = math.sin(t * 11 + phase * 9) * h * 0.012
        t2 = math.sin(t * 13 + phase * 5 + 1) * h * 0.012
        arms = [(x - face * h * 0.04, sh_y + h * 0.02, x + face * h * 0.16, ty + t1),
                (x + face * h * 0.02, sh_y + h * 0.03, x + face * h * 0.20, ty + t2)]
    elif pose == "hold":
        hyy = sh_y + h * 0.13
        arms = [(x - face * h * 0.05, sh_y + h * 0.02, x + face * h * 0.13, hyy),
                (x + face * h * 0.04, sh_y + h * 0.03, x + face * h * 0.16, hyy - h * 0.01)]
    elif pose == "reach":
        arms = [(x - face * h * 0.05, sh_y + h * 0.02, x + face * h * 0.14, sh_y + h * 0.20),
                (x + face * h * 0.04, sh_y + h * 0.03, x + face * h * 0.20, sh_y - h * 0.06)]
    elif pose == "lift":
        arms = [(x - face * h * 0.04, sh_y + h * 0.02, x - face * h * 0.10, sh_y - h * 0.16),
                (x + face * h * 0.04, sh_y + h * 0.03, x + face * h * 0.10, sh_y - h * 0.17)]
    elif pose == "sit":
        arms = [(x - face * h * 0.03, sh_y + h * 0.02, x + face * h * 0.16, sh_y + h * 0.14),
                (x + face * h * 0.04, sh_y + h * 0.03, x + face * h * 0.20, sh_y + h * 0.13)]
    else:
        arms = [(x - h * 0.05, sh_y + h * 0.02, x - h * 0.06 + asw * h * 0.10 * face, sh_y + h * 0.26),
                (x + h * 0.05, sh_y + h * 0.03, x + h * 0.06 - asw * h * 0.10 * face, sh_y + h * 0.26)]
    for i, (a0, b0, a1, b1) in enumerate(arms):
        capsule(d, a0, b0, a1, b1, aw, suit_hi, suit_lo)
        if hero and i == 0:
            # синяя повязка
            mx, my = lerp(a0, a1, 0.45), lerp(b0, b1, 0.45)
            r2 = aw * 0.62
            d.ellipse([mx - r2, my - r2 * 0.8, mx + r2, my + r2 * 0.8], fill=BLUE, outline=INK, width=max(1, int(h * 0.008)))
    # кисти
    for (a0, b0, a1, b1) in arms:
        r2 = aw * 0.60
        d.ellipse([a1 - r2, b1 - r2, a1 + r2, b1 + r2], fill=suit_hi, outline=INK, width=max(1, int(h * 0.006)))
    # голова
    smiley_head(img, hx, hy, head_r, hero=(hero or child), tilt=face, glow=glow)

def figure_shadow(d, x, y, h, dark=120):
    d.ellipse([x - h * 0.20, y - h * 0.045, x + h * 0.20, y + h * 0.045], fill=(20, 22, 30, dark))

def phone_insert(d, x, y, w, t, kid_glow=True):
    """телефон с детским рисунком на экране (вставка крупным планом)"""
    h = w * 1.9
    d.rounded_rectangle([x - w / 2, y - h / 2, x + w / 2, y + h / 2], radius=w * 0.12, fill=(25, 27, 35), outline=(70, 74, 86), width=max(2, int(w * 0.02)))
    m = w * 0.07
    d.rounded_rectangle([x - w / 2 + m, y - h / 2 + m * 2.2, x + w / 2 - m, y + h / 2 - m * 2.2], radius=w * 0.06,
                        fill=(255, 244, 214) if kid_glow else (30, 32, 40))
    if kid_glow:
        sx0, sy0 = x - w * 0.30, y - h * 0.22
        sx1, sy1 = x + w * 0.30, y + h * 0.16
        sunx, suny, sunr = x + w * 0.16, y - h * 0.12, w * 0.10
        d.ellipse([sunx - sunr, suny - sunr, sunx + sunr, suny + sunr], fill=(255, 190, 60))
        hx0, hy0, hx1, hy1 = x - w * 0.22, y - h * 0.02, x + w * 0.02, y + h * 0.16
        d.rectangle([hx0, hy0, hx1, hy1], outline=(120, 90, 200), width=max(2, int(w * 0.03)))
        d.polygon([(hx0 - w * 0.04, hy0), (x - w * 0.10, hy0 - h * 0.10), (hx1 + w * 0.04, hy0)], outline=(220, 90, 90))
        for fx in (x + w * 0.10, x + w * 0.20):
            fy = y + h * 0.10
            d.ellipse([fx - w * 0.025, fy - h * 0.09, fx + w * 0.025, fy - h * 0.05], outline=(60, 60, 70), width=2)
            d.line([fx, fy - h * 0.05, fx, fy + h * 0.02], fill=(60, 60, 70), width=2)
            d.line([fx, fy - h * 0.02, fx - w * 0.04, fy + h * 0.01], fill=(60, 60, 70), width=2)
            d.line([fx, fy - h * 0.02, fx + w * 0.04, fy + h * 0.01], fill=(60, 60, 70), width=2)
            d.line([fx, fy + h * 0.02, fx - w * 0.03, fy + h * 0.07], fill=(60, 60, 70), width=2)
            d.line([fx, fy + h * 0.02, fx + w * 0.03, fy + h * 0.07], fill=(60, 60, 70), width=2)
