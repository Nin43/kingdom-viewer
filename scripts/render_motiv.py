# -*- coding: utf-8 -*-
"""render_motiv.py — «Работа подождёт. Детство — нет.» 1080x1920@30.
Полностью анимированные манекены поверх кинематографичных фонов."""
import math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from mannequin_engine import (draw_figure, capsule, smiley_head, lerp, ease,
                              YELLOW, YELLOW_HI, YELLOW_LO, WHITE, WHITE_LO, GREY, GREY_HI, GREY_LO, RED, BLUE, INK)

W, H = 1080, 1920
FPS = 30
SHOT_DURS = [3.0, 3.0, 2.6, 2.8, 2.6, 2.8, 2.6, 3.0, 2.8, 3.0, 2.4, 2.6, 2.6, 2.8, 2.8, 3.4]
STARTS = []
_t = 0.0
for _d in SHOT_DURS:
    STARTS.append(_t); _t += _d
TOTAL = _t
DUR = math.ceil(TOTAL * FPS) / FPS
N = 16

F_BIG = ImageFont.truetype("work/fonts/RubikBold.ttf", 92)
F_MID = ImageFont.truetype("work/fonts/RubikBold.ttf", 78)
F_SM = ImageFont.truetype("work/fonts/RubikBold.ttf", 42)

BGS = {}
def bg(name):
    if name not in BGS:
        im = Image.open(f"work/motiv/bg/{name}.jpg").convert("RGB")
        w, h = im.size
        sc = max(W / w, H / h)
        im = im.resize((int(w * sc) + 2, int(h * sc) + 2), Image.LANCZOS)
        x = (im.size[0] - W) // 2; y = (im.size[1] - H) // 2
        BGS[name] = im.crop((x, y, x + W, y + H))
    return BGS[name]

def cam(base, p, z0=1.0, z1=1.05, dx=0, dy=0):
    z = z0 + (z1 - z0) * p
    w2, h2 = int(W * z), int(H * z)
    im = base.resize((w2, h2), Image.LANCZOS)
    x = (w2 - W) // 2 + int(dx * p); y = (h2 - H) // 2 + int(dy * p)
    x = max(0, min(w2 - W, x)); y = max(0, min(h2 - H, y))
    return im.crop((x, y, x + W, y + H))

def dark(im, k=0.55, blur=0):
    if blur: im = im.filter(ImageFilter.GaussianBlur(blur))
    return im.point(lambda v: int(v * k))

def glow_overlay(im, cx, cy, r, col, a):
    ov = Image.new("RGBA", im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    for i in range(10):
        t = i / 10
        rr = r * (1 - t * 0.7)
        aa = int(a * (1 - t))
        d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=col + (aa,))
    im = im.convert("RGB").convert("RGBA")
    im.alpha_composite(ov)
    return im.convert("RGB")

def red_line(d, y, t, w=W, amp=1.0):
    for i in range(8):
        a = int(90 * amp * (1 - i / 8))
        d.line([0, y - i * 3, w, y - i * 3], fill=(230, 50, 55, a), width=3 + i * 2)
    d.line([0, y, w, y], fill=(255, 90, 80), width=5)

def typing_crowd(img, t, y0, h, n, hero_idx=-1, x0=110, x1=970, alpha_dark=0.0, phase_sync=None):
    step = (x1 - x0) / max(1, n - 1)
    for i in range(n):
        x = x0 + i * step
        ph = phase_sync if phase_sync is not None else i * 0.13
        hero = (i == hero_idx)
        draw_figure(img, x, y0, h, hero=hero, phase=ph, pose="sit", t=t, face=1 if x < W / 2 else -1)

def back_figure(img, x, y, h, t, phase=0.0):
    d = ImageDraw.Draw(img)
    bob = math.sin(t * 2.2 + phase * 6.28) * h * 0.012
    hip_y = y - h * 0.42 + bob
    sh_y = y - h * 0.78 + bob
    hr = h * 0.16
    sw = math.sin(phase * 2 * math.pi)
    for s in (-1, 1):
        capsule(d, x + s * h * 0.06, hip_y, x + s * h * 0.06 + sw * h * 0.14 * s, y - abs(sw) * h * 0.03, h * 0.075, WHITE, WHITE_LO)
    capsule(d, x, hip_y, x, sh_y, h * 0.15, WHITE, WHITE_LO)
    for s in (-1, 1):
        capsule(d, x + s * h * 0.06, sh_y + h * 0.02, x + s * h * 0.09 - sw * h * 0.10 * s, sh_y + h * 0.26, h * 0.06, WHITE, WHITE_LO)
    from mannequin_engine import _grad_circle
    _grad_circle(d, x, sh_y - hr * 1.25 + bob, hr, YELLOW_HI, YELLOW_LO)
    d.ellipse([x - hr, sh_y - hr * 1.25 + bob - hr, x + hr, sh_y - hr * 1.25 + bob + hr], outline=INK, width=max(2, int(hr * 0.08)))
    by = sh_y - hr * 1.25 + bob + hr * 0.36
    d.arc([x - hr, by - hr * 0.5, x + hr, by + hr * 0.5], 10, 170, fill=RED, width=max(2, int(hr * 0.10)))

def silhouette(d, x, y, h, phase, child=False):
    col = (25, 20, 30)
    bob = math.sin(phase * 6.28) * h * 0.02
    hr = h * 0.17
    hip_y = y - h * 0.45 + bob
    sh_y = y - h * 0.78 + bob
    sw = math.sin(phase * 2 * math.pi)
    for s in (-1, 1):
        d.line([x + s * h * 0.05, hip_y, x + s * h * 0.05 + sw * h * 0.13 * s, y - abs(sw) * h * 0.03], fill=col, width=int(h * 0.10))
    d.line([x, hip_y, x, sh_y], fill=col, width=int(h * 0.16))
    for s in (-1, 1):
        d.line([x + s * h * 0.07, sh_y, x + s * h * 0.10 - sw * h * 0.10 * s, sh_y + h * 0.28], fill=col, width=int(h * 0.09))
    d.ellipse([x - hr, sh_y - hr * 1.3 + bob - hr, x + hr, sh_y - hr * 1.3 + bob + hr], fill=col)

def scene(i, p, t):
    """i: 0..15 номер кадра, p: 0..1 внутри кадра, t: абсолютное время"""
    fn = globals()[f"s{i+1:02d}"]
    return fn(p, t)

# ---------- КАДРЫ ----------
def s01(p, t):
    base = cam(bg("bg_office_wide"), p, 1.02, 1.10, 0, -20)
    img = base.convert("RGBA")
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    red_line(d, 1560, t); red_line(d, 1180, t, amp=0.6)
    typing_crowd(ov, t, 1430, 360, 4, hero_idx=1, x0=140, x1=940)
    typing_crowd(ov, t, 1120, 250, 5, hero_idx=-1, x0=90, x1=990)
    img.alpha_composite(ov)
    return img.convert("RGB")

def s02(p, t):
    base = cam(bg("bg_desk_row"), p, 1.0, 1.06, 0, 0)
    img = base.convert("RGBA")
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d0 = ImageDraw.Draw(ov)
    red_line(d0, 1750, t, amp=0.5)
    img.alpha_composite(ov)
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw_figure(ov, 330, 1590, 660, hero=True, phase=0.2, pose="sit", t=t, face=1, glow=0.25 + 0.1 * math.sin(t * 3))
    draw_figure(ov, 950, 1380, 420, hero=False, phase=0.7, pose="sit", t=t, face=-1)
    img.alpha_composite(ov)
    out = img.convert("RGB")
    return glow_overlay(out, 620, 1150, 300, (140, 190, 255), 40)

def s03(p, t):
    base = dark(bg("bg_desk_row"), 0.30, blur=8)
    img = cam(base, p, 1.0, 1.05, 0, 10).convert("RGBA")
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    from mannequin_engine import phone_insert
    k = ease(min(1.0, p * 2.2))
    phone_insert(d, W // 2, 930 + int(20 * (1 - k)), 430, t, kid_glow=k > 0.15)
    img.alpha_composite(ov)
    out = img.convert("RGB")
    return glow_overlay(out, W // 2, 930, 420, (255, 210, 130), int(90 * k))

def s04(p, t):
    base = dark(bg("bg_office_wide"), 0.35, blur=6)
    img = cam(base, p, 1.03, 1.0, 0, 0).convert("RGBA")
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw_figure(ov, 160, 1450, 430, hero=False, phase=0.5, pose="sit", t=t, face=1)
    draw_figure(ov, 950, 1450, 430, hero=False, phase=0.2, pose="sit", t=t, face=-1)
    img.alpha_composite(ov)
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw_figure(ov, 540, 2230, 1350, hero=True, phase=0.0, pose="hold", t=t, face=1, glow=0.5)
    d = ImageDraw.Draw(ov)
    d.rounded_rectangle([655, 1270, 775, 1460], radius=16, fill=(255, 240, 200), outline=(80, 70, 60), width=4)
    img.alpha_composite(ov)
    out = img.convert("RGB")
    return glow_overlay(out, 690, 1180, 330, (255, 200, 110), 50)

def s05(p, t):
    base = dark(bg("bg_desk_row"), 0.4, blur=10)
    img = cam(base, p, 1.0, 1.04).convert("RGBA")
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    mw, mh = 660, 820
    mx, my = (W - mw) // 2, 380
    d.rounded_rectangle([mx - 40, my - 40, mx + mw + 40, my + mh + 90], radius=30, fill=(28, 30, 40), outline=(60, 64, 78), width=6)
    d.rounded_rectangle([mx, my, mx + mw, my + mh], radius=14, fill=(210, 214, 224))
    for i in range(9):
        yy = my + 70 + i * 74
        d.line([mx + 50, yy, mx + mw - 50 - (i % 3) * 120, yy], fill=(150, 155, 170), width=14)
    xs = 1.0 + 0.06 * math.sin(t * 6)
    cx, cy, s = mx + mw - 170, my + 150, 110 * xs
    d.line([cx - s, cy - s * 0.6, cx + s, cy + s * 0.6], fill=(225, 45, 50), width=34)
    d.line([cx + s, cy - s * 0.6, cx - s, cy + s * 0.6], fill=(225, 45, 50), width=34)
    for i in range(4):
        d.rectangle([mx + mw - 120, my + mh + 120 + i * 40, mx + mw + 200, my + mh + 150 + i * 40], fill=(225, 228, 236), outline=(170, 175, 188), width=3)
    img.alpha_composite(ov)
    return img.convert("RGB")

def s06(p, t):
    base = dark(bg("bg_office_wide"), 0.42, blur=3)
    dx = -40 * p
    img = cam(base, p, 1.10, 1.10, dx, 0).convert("RGBA")
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    typing_crowd(ov, t, 1180, 300, 4, x0=150, x1=930, phase_sync=0.0)
    typing_crowd(ov, t, 1520, 400, 3, x0=220, x1=860, phase_sync=0.0)
    img.alpha_composite(ov)
    return img.convert("RGB")

def s07(p, t):
    base = cam(bg("bg_floor_line"), p, 1.06, 1.0, 0, 0)
    img = base.convert("RGBA")
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    red_line(d, 1360, t, amp=1.0 + 0.3 * math.sin(t * 4))
    for i in range(6):
        x = 120 + i * 165
        sw = 0.0
        walk_in = (i == 2 and p > 0.45)
        if walk_in:
            k = ease((p - 0.45) / 0.4)
            x = lerp(x - 260, x, k)
            sw = math.sin(t * 9) * (1 - k)
        top = 900
        for s in (-1, 1):
            x0 = x + s * 46 + sw * 60 * s
            capsule(d, x0, top, x0 + sw * 30 * s, 1330, 62, GREY_HI, GREY_LO)
            d.ellipse([x0 + sw * 30 * s - 40, 1310, x0 + sw * 30 * s + 46, 1375], fill=GREY, outline=INK, width=3)
    img.alpha_composite(ov)
    return img.convert("RGB")

def s08(p, t):
    base = cam(bg("bg_floor_line"), p, 1.0, 1.05)
    img = base.convert("RGBA")
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    red_line(d, 1560, t, amp=0.9)
    for i in range(5):
        x = ((i * 230 + t * 150) % (W + 400)) - 200
        draw_figure(ov, x, 1545, 560, hero=False, phase=(t * 0.9 + i * 0.2) % 1.0, pose="walk", t=t, face=1)
    draw_figure(ov, 260, 1560, 700, hero=True, phase=0.0, pose="stand", t=t, face=1, glow=0.3)
    img.alpha_composite(ov)
    return img.convert("RGB")

def s09(p, t):
    base = cam(bg("bg_desk_row"), p, 1.04, 1.0)
    img = base.convert("RGBA")
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw_figure(ov, 940, 1360, 420, hero=False, phase=0.3, pose="sit", t=t, face=-1)
    draw_figure(ov, 150, 1360, 420, hero=False, phase=0.8, pose="sit", t=t, face=1)
    img.alpha_composite(ov)
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    k = ease(min(1.0, max(0.0, (p - 0.25) / 0.45)))
    if k < 0.05:
        draw_figure(ov, 520, 1620, 640, hero=True, phase=0.0, pose="sit", t=t, face=1, glow=0.2)
    else:
        draw_figure(ov, 520 + 30 * k, 1620, 640 + 60 * k, hero=True, phase=0.0, pose="stand", t=t, face=1, glow=0.3 + 0.4 * k)
        cx = 520 - 200 * k - 60
        d.rounded_rectangle([cx - 90, 1560, cx + 90, 1700], radius=18, fill=(45, 48, 60), outline=INK, width=4)
    d.rounded_rectangle([300, 1660, 780, 1760], radius=20, fill=(35, 38, 50), outline=(70, 74, 90), width=4)
    img.alpha_composite(ov)
    return img.convert("RGB")

def s10(p, t):
    base = dark(bg("bg_office_wide"), 0.34, blur=7)
    img = cam(base, p, 1.08, 1.02).convert("RGBA")
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for i in range(5):
        x = W + 200 - ((i * 260 + t * 170) % (W + 500))
        draw_figure(ov, x, 1330, 470, hero=False, phase=(t * 1.0 + i * 0.17) % 1.0, pose="walk", t=t, face=-1)
    img.alpha_composite(ov)
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for i in range(4):
        x = W + 100 - ((i * 330 + t * 200 + 150) % (W + 600))
        draw_figure(ov, x, 1650, 600, hero=False, phase=(t * 1.1 + i * 0.31) % 1.0, pose="walk", t=t, face=-1)
    img.alpha_composite(ov)
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    hx = lerp(220, 760, ease(p))
    draw_figure(ov, hx, 1810, 760, hero=True, phase=(t * 1.15) % 1.0, pose="walk", t=t, face=1, glow=0.7)
    img.alpha_composite(ov)
    out = img.convert("RGB")
    return glow_overlay(out, int(hx), 1500, 260, (255, 190, 90), 40)

def s11(p, t):
    base = cam(bg("bg_floor_line"), p, 1.15, 1.08, 0, -30)
    img = base.convert("RGBA")
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    flare = 1.0 + (1.6 if 0.35 < p < 0.75 else 0.0) * abs(math.sin(t * 12))
    red_line(d, 1430, t, amp=flare)
    k = ease(p)
    fx = lerp(240, 820, k)
    lift = math.sin(min(1.0, max(0.0, (p - 0.25) / 0.5)) * math.pi) * 190
    hip_y = 1000
    capsule(d, fx - 200, hip_y, fx - 220, 1560, 92, WHITE, WHITE_LO)
    d.ellipse([fx - 260, 1530, fx - 150, 1610], fill=WHITE, outline=INK, width=5)
    capsule(d, fx, hip_y, fx + 40, 1560 - lift, 92, WHITE, WHITE_LO)
    d.ellipse([fx - 10, 1530 - lift, fx + 110, 1620 - lift], fill=WHITE, outline=INK, width=5)
    img.alpha_composite(ov)
    return img.convert("RGB")

def s12(p, t):
    base = cam(bg("bg_corridor"), p, 1.0, 1.08, 0, -40)
    img = base.convert("RGBA")
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    k = ease(p)
    sc = lerp(1.0, 0.55, k)
    yft = lerp(1620, 1180, k)
    back_figure(ov, 540, yft, 640 * sc, t, phase=(t * 1.1) % 1.0)
    img.alpha_composite(ov)
    out = img.convert("RGB")
    return glow_overlay(out, 540, 820, 300, (200, 220, 255), int(18 + 40 * k))

def s13(p, t):
    base = dark(bg("bg_corridor"), 0.30, blur=6)
    img = cam(base, p, 1.05, 1.0).convert("RGBA")
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    hx, hy = 640, 1780
    draw_figure(ov, hx, hy, 880, hero=True, phase=0.0, pose="stand", t=t, face=-1, glow=0.25)
    # жёлтая маска в опущенной руке
    mask_x, mask_y = hx - 190, hy - 300
    from mannequin_engine import _grad_circle
    _grad_circle(d, mask_x, mask_y, 92, YELLOW_HI, YELLOW_LO)
    d.ellipse([mask_x - 92, mask_y - 92, mask_x + 92, mask_y + 92], outline=INK, width=8)
    d.arc([mask_x - 46, mask_y - 6, mask_x + 46, mask_y + 66], 15, 165, fill=INK, width=11)
    d.arc([mask_x - 60, mask_y - 46, mask_x - 18, mask_y + 2], 200, 340, fill=INK, width=9)
    d.arc([mask_x + 18, mask_y - 46, mask_x + 60, mask_y + 2], 200, 340, fill=INK, width=9)
    img.alpha_composite(ov)
    out = img.convert("RGB")
    return glow_overlay(out, 120, 700, 380, (170, 200, 255), 40)

def s14(p, t):
    base = cam(bg("bg_home_doorway"), p, 1.0, 1.06)
    img = base.convert("RGBA")
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    k = ease(p)
    draw_figure(ov, 760, 1620, 720, hero=True, phase=0.0, pose="reach", t=t, face=-1, glow=0.6)
    cx = lerp(60, 590, k)
    draw_figure(ov, cx, 1660, 330, hero=False, child=True, phase=(t * 1.6) % 1.0 if k < 0.95 else 0.0, pose="walk" if k < 0.95 else "reach", t=t, face=1, glow=0.6)
    img.alpha_composite(ov)
    out = img.convert("RGB")
    return glow_overlay(out, 700, 1000, 520, (255, 190, 90), 60)

def s15(p, t):
    base = cam(bg("bg_home_doorway"), p, 1.08, 1.0)
    img = base.convert("RGBA")
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    k = ease(min(1.0, p * 1.8))
    draw_figure(ov, 470, 1810, 820, hero=True, phase=0.0, pose="lift", t=t, face=1, glow=0.8)
    cy = lerp(1280, 1180, k)
    draw_figure(ov, 590, cy, 330, hero=False, child=True, phase=0.0, pose="reach", t=t, face=1, glow=0.9)
    img.alpha_composite(ov)
    out = img.convert("RGB")
    flare = 0.5 + 0.5 * math.sin(min(1.0, p * 1.6) * math.pi)
    return glow_overlay(out, 560, 950, 600, (255, 200, 110), int(50 + 90 * flare))

def s16(p, t):
    base = cam(bg("bg_sunset_street"), p, 1.0, 1.07, 0, -20)
    img = base.convert("RGBA")
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    k = ease(p)
    sc = lerp(1.0, 0.78, k)
    bx, by = 560, lerp(1560, 1430, k)
    silhouette(d, bx, by, 470 * sc, (t * 0.8) % 1.0)
    silhouette(d, bx + 190 * sc, by + 40 * sc, 240 * sc, (t * 1.1) % 1.0, child=True)
    d.line([bx + 60 * sc, by - 250 * sc, bx + 150 * sc, by + 40 * sc - 140 * sc], fill=(25, 20, 30), width=int(26 * sc))
    img.alpha_composite(ov)
    img = img.convert("RGB")
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    lines = [("РАБОТА ПОДОЖДЁТ.", F_BIG, 430, 0.18), ("ДЕТСТВО — НЕТ.", F_BIG, 580, 0.40), ("А ТЫ? НАПИШИ В КОММЕНТАРИЯХ", F_SM, 850, 0.66)]
    for txt, fnt, yy, th in lines:
        a = ease(min(1.0, max(0.0, (p - th) / 0.16)))
        if a <= 0: continue
        tw = d.textlength(txt, font=fnt)
        d.text(((W - tw) / 2, yy), txt, font=fnt, fill=(255, 255, 255, int(255 * a)),
               stroke_width=8, stroke_fill=(20, 16, 24, int(255 * a)))
    img = img.convert("RGBA"); img.alpha_composite(ov)
    return img.convert("RGB")

if __name__ == "__main__":
    os.makedirs("work/motiv/video", exist_ok=True)
    import imageio
    writer = imageio.get_writer("work/motiv/video/motiv_raw.mp4", fps=FPS, codec="libx264",
                                quality=7, macro_block_size=None, ffmpeg_params=["-pix_fmt", "yuv420p", "-preset", "fast"])
    XF = 0.22
    NF = int(DUR * FPS)
    for fi in range(NF):
        t = fi / FPS
        i = 0
        for j in range(N):
            if t >= STARTS[j]: i = j
        p = (t - STARTS[i]) / SHOT_DURS[i]
        p = max(0.0, min(1.0, p))
        img = scene(i, p, t)
        if i > 0 and t < STARTS[i] + XF:
            img_p = scene(i - 1, 1.0, STARTS[i] - 0.01)
            a = max(0.0, min(1.0, (t - STARTS[i]) / XF))
            img = Image.blend(img_p, img, a)
        a = np.asarray(img).astype(np.float32)
        if t < 1.0:
            a *= (t / 1.0)
        if t > DUR - 1.4:
            a *= max(0.0, (DUR - t) / 1.4)
        writer.append_data(a.astype(np.uint8))
        if fi % 300 == 0:
            print("frame", fi, flush=True)
    writer.close()
    print("frames", NF)

    from imageio_ffmpeg import get_ffmpeg_exe
    import subprocess
    FF = get_ffmpeg_exe()
    subprocess.run([FF, "-y", "-loglevel", "error", "-i", "work/motiv/video/motiv_raw.mp4",
                    "-i", "work/motiv/audio/motiv.wav", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                    "-shortest", "work/motiv/video/motiv_final.mp4"], check=True)
    print("final ok")
