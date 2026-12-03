#!/usr/bin/env python3
"""Shared drawing helpers for the coded 2D films.

Coordinates are authored in a 720x1280 design space and scaled by SS for
supersampled rendering, so every primitive goes through S(), box() or points().
"""
from __future__ import annotations

import math

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 720, 1280
FPS = 30
SS = 1.5
RW, RH = round(W * SS), round(H * SS)

FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

# Flat vector palette of the science reference.
INK = (38, 32, 30)
TEAL = (94, 190, 186)
TEAL_LIGHT = (139, 210, 203)
TEAL_DARK = (52, 132, 132)
ORANGE = (232, 92, 40)
ORANGE_DARK = (186, 62, 28)
SKIN = (247, 208, 170)
SKIN_DARK = (214, 166, 128)
PINK = (224, 136, 148)
PINK_DARK = (188, 96, 112)
YELLOW = (247, 206, 74)
PURPLE = (60, 42, 92)
PURPLE_DARK = (38, 26, 62)
WHITE = (250, 248, 244)
MINT = (168, 224, 196)
BLUE = (96, 150, 220)


def S(v):
    return round(v * SS)


def box(values):
    return tuple(S(v) for v in values)


def points(values):
    return [(S(x), S(y)) for x, y in values]


def font(size, bold=True):
    return ImageFont.truetype(FONT_BOLD if bold else FONT_REG, round(size * SS))


def draw_text(base, xy, text, size, fill, anchor="la", stroke=0.0, stroke_fill=INK, spacing=6):
    ImageDraw.Draw(base).multiline_text(
        (S(xy[0]), S(xy[1])), text, font=font(size), fill=fill, anchor=anchor,
        stroke_width=S(stroke), stroke_fill=stroke_fill, spacing=S(spacing), align="center",
    )


def clamp(x, lo=0.0, hi=1.0):
    return max(lo, min(hi, x))


def smooth(x):
    x = clamp(x)
    return x * x * (3 - 2 * x)


def ease_out(x):
    x = clamp(x)
    return 1 - (1 - x) ** 3


def ease_in_out(x):
    x = clamp(x)
    return 0.5 - 0.5 * math.cos(math.pi * x)


def lerp(a, b, t):
    return a + (b - a) * t


def capsule(d, p0, p1, w0, w1, fill, outline=INK, ow=0.0):
    (x0, y0), (x1, y1) = p0, p1
    dx, dy = x1 - x0, y1 - y0
    length = math.hypot(dx, dy) or 1e-3
    nx, ny = -dy / length, dx / length

    def band(w, color):
        d.polygon([(x0 + nx * w / 2, y0 + ny * w / 2), (x1 + nx * w / 2, y1 + ny * w / 2),
                   (x1 - nx * w / 2, y1 - ny * w / 2), (x0 - nx * w / 2, y0 - ny * w / 2)], fill=color)
        d.ellipse([x0 - w / 2, y0 - w / 2, x0 + w / 2, y0 + w / 2], fill=color)
        d.ellipse([x1 - w / 2, y1 - w / 2, x1 + w / 2, y1 + w / 2], fill=color)

    if outline is not None and ow:
        band(w0 + ow, outline)
        band(w1 + ow, outline)
    band(w0, fill)
    band(w1, fill)


def ik(ox, oy, tx, ty, l1, l2, flip=1.0):
    dx, dy = tx - ox, ty - oy
    d = max(1e-3, min(math.hypot(dx, dy), (l1 + l2) * 0.999))
    ang = math.atan2(dy, dx)
    cosb = (d * d + l1 * l1 - l2 * l2) / (2 * d * l1)
    b = math.acos(max(-1.0, min(1.0, cosb)))
    a = ang - flip * b
    return (ox + math.cos(a) * l1, oy + math.sin(a) * l1), (ox + math.cos(ang) * d, oy + math.sin(ang) * d)


def blend(a: dict, b: dict, t: float) -> dict:
    t = clamp(t)
    out = {}
    for key, va in a.items():
        vb = b.get(key, va)
        if isinstance(va, (int, float)) and isinstance(vb, (int, float)):
            out[key] = va + (vb - va) * t
        elif isinstance(va, (tuple, list)) and isinstance(vb, (tuple, list)):
            out[key] = tuple(va[i] + (vb[i] - va[i]) * t for i in range(min(len(va), len(vb))))
        else:
            out[key] = vb if t > 0.5 else va
    return out


def keyframes(t, frames):
    if t <= frames[0][0]:
        return dict(frames[0][1])
    for (t0, p0), (t1, p1) in zip(frames, frames[1:]):
        if t0 <= t <= t1:
            return blend(p0, p1, smooth((t - t0) / max(1e-4, t1 - t0)))
    return dict(frames[-1][1])


def glow(diameter, color, strength=1.0):
    d = S(diameter)
    y, x = np.mgrid[-1:1:complex(d), -1:1:complex(d)]
    r = np.sqrt(x * x + y * y)
    alpha = np.clip(1 - r, 0, 1) ** 2 * strength
    layer = Image.new("RGBA", (d, d), (*color, 0))
    layer.putalpha(Image.fromarray(np.uint8(alpha * 255), "L"))
    return layer


def paste_center(base, layer, center, alpha=1.0):
    x = S(center[0]) - layer.width // 2
    y = S(center[1]) - layer.height // 2
    if alpha < 1.0:
        layer = layer.copy()
        layer.putalpha(layer.getchannel("A").point(lambda v: int(v * alpha)))
    base.alpha_composite(layer, (x, y))


def vertical_gradient(top, bottom):
    arr = np.zeros((RH, RW, 3), dtype=np.uint8)
    for i in range(RW):
        pass
    for y in range(RH):
        k = y / max(1, RH - 1)
        arr[y, :, :] = [round(top[c] + (bottom[c] - top[c]) * k) for c in range(3)]
    return Image.fromarray(arr, "RGB").convert("RGBA")


def flat_background(color, texture=None):
    img = Image.new("RGBA", (RW, RH), (*color, 255))
    return img
