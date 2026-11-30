# -*- coding: utf-8 -*-
"""Поле боя 2-й серии.

Камера плавно едет вдоль длинного фронта и останавливается у стычек:
в кадре — 3 на 3 с никами и масса армии позади. Между стычками — переезд.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import art
import scene
from PIL import Image, ImageDraw, ImageFilter
import numpy as np

VW, VH = art.W, art.H

CLASHES = 12
GAP = 900
X0 = 700
WORLD_W = X0 + (CLASHES - 1) * GAP + 900
HORIZON = 520
FRONT_Y = 1150
TRANS_A, TRANS_B = 4700, 8500

SKY_F = np.array([175, 221, 142], np.float32)
SKY_F2 = np.array([196, 228, 156], np.float32)
SKY_D = np.array([251, 190, 109], np.float32)
SKY_D2 = np.array([251, 208, 134], np.float32)
GND_F = np.array([126, 200, 116], np.float32)
GND_F2 = np.array([84, 162, 86], np.float32)
GND_D = np.array([245, 194, 108], np.float32)
GND_D2 = np.array([230, 160, 78], np.float32)


def smooth(u):
    u = max(0.0, min(1.0, u))
    return u * u * (3 - 2 * u)


def terrain_mix(x):
    return smooth((x - TRANS_A) / (TRANS_B - TRANS_A))


# ------------------------------------------------------------------ фон
_BG_CACHE = {}


def render_bg(cam):
    """фон в экранных координатах; кэшируем по (x0, y0, zoom) с шагом"""
    x0, y0, zoom = cam
    key = (round(x0), round(y0), round(zoom, 3))
    if key in _BG_CACHE:
        return _BG_CACHE[key].copy()

    mix = terrain_mix(x0 + VW / 2 / zoom)
    ys = (y0 + np.arange(VH) / zoom).astype(np.float32)
    img = np.empty((VH, VW, 3), np.float32)
    sky = ys < HORIZON
    t_sky = np.clip(ys / HORIZON, 0, 1)[:, None]
    t_gnd = np.clip((ys - HORIZON) / (VH - HORIZON + 260), 0, 1)[:, None]
    f_sky = SKY_F + (SKY_F2 - SKY_F) * t_sky
    d_sky = SKY_D + (SKY_D2 - SKY_D) * t_sky
    f_gnd = GND_F + (GND_F2 - GND_F) * t_gnd
    d_gnd = GND_D + (GND_D2 - GND_D) * t_gnd
    img[:] = np.where(sky[:, None],
                      f_sky * (1 - mix) + d_sky * mix,
                      f_gnd * (1 - mix) + d_gnd * mix)[:, None, :]

    im = Image.fromarray(img.astype(np.uint8), "RGB").convert("RGBA")
    d = ImageDraw.Draw(im)
    s = zoom

    def mx(v):
        return (v - x0) * s

    def my(v):
        return (v - y0) * s

    # дальние холмы за горизонтом
    for i in range(-2, 44):
        hx = i * 330 + 40
        sx = mx(hx)
        if sx < -700 or sx > VW + 700:
            continue
        m = terrain_mix(hx)
        col = (int(132 * (1 - m) + 243 * m), int(196 * (1 - m) + 196 * m),
               int(114 * (1 - m) + 126 * m))
        d.ellipse([sx - 300 * s, my(HORIZON - 96), sx + 300 * s, my(HORIZON + 18)],
                  fill=col)
    d.line([(0, my(HORIZON)), (VW, my(HORIZON))], fill=art.OUT,
           width=max(2, int(4 * s)))

    # деревья / дюны на горизонте
    for i in range(-2, 90):
        hx = i * 150 + 30
        sx = mx(hx)
        if sx < -240 or sx > VW + 240:
            continue
        m = terrain_mix(hx)
        if m < 0.5:
            r = (22 + (i * 7) % 13) * s
            by = my(HORIZON + 22)
            d.rectangle([sx - 4 * s, by - r * 0.8, sx + 4 * s, by], fill=(150, 100, 52))
            d.ellipse([sx - r, by - r * 2.0, sx + r, by - r * 0.4],
                      fill=(124, 208, 112), outline=art.OUT, width=max(1, int(3 * s)))
        else:
            r = (16 + (i * 5) % 13) * s
            d.arc([sx - r * 2.2, my(HORIZON + 4), sx + r * 2.2, my(HORIZON + 40)],
                  200, 340, fill=(208, 142, 68), width=max(1, int(3 * s)))

    # трава / камешки по всему полю
    for i in range(-2, 130):
        hx = i * 58 + 10
        sx = mx(hx)
        if sx < -70 or sx > VW + 70:
            continue
        m = terrain_mix(hx)
        for row in range(4):
            gy = my(640 + row * 150 + (i * 43) % 90)
            if gy > VH + 40:
                continue
            if m < 0.5:
                for k in (-6, 0, 6):
                    d.line([(sx + k * s, gy), (sx + k * 1.5 * s, gy - (12 + row * 4) * s)],
                           fill=(92, 162, 82), width=max(1, int(3 * s)))
            else:
                d.ellipse([sx - 6 * s, gy - 4 * s, sx + 6 * s, gy + 4 * s],
                          fill=(216, 156, 90))

    # крупная трава у нижней кромки
    for i in range(-2, 50):
        hx = i * 105 + 15
        sx = mx(hx)
        if sx < -180 or sx > VW + 180:
            continue
        m = terrain_mix(hx)
        gy = my(1180 + (i * 53) % 200)
        if gy > VH + 50:
            continue
        if m < 0.5:
            for k in (-13, 0, 13):
                d.line([(sx + k * s, gy), (sx + k * 1.8 * s, gy - 38 * s)],
                       fill=(74, 144, 70), width=max(2, int(5 * s)))
        else:
            d.ellipse([sx - 13 * s, gy - 7 * s, sx + 13 * s, gy + 7 * s],
                      fill=(208, 148, 82))

    _BG_CACHE.clear()
    _BG_CACHE[key] = im
    return im.copy()


def draw_ground_pads(im, cam, xs):
    """утоптанные пятачки земли под стычками"""
    x0, y0, zoom = cam
    d = ImageDraw.Draw(im, "RGBA")
    for px in xs:
        sx = (px - x0) * zoom
        if sx < -600 or sx > VW + 600:
            continue
        sy = (FRONT_Y - 6 - y0) * zoom
        w = 330 * zoom
        h = 84 * zoom
        d.ellipse([sx - w, sy - h, sx + w, sy + h], fill=(120, 96, 52, 26))
    return im


def draw_camps(im, cam, im_side):
    """шатры лагерей на флангах поля"""
    x0, y0, zoom = cam
    d = ImageDraw.Draw(im)
    s = zoom

    def mx(v):
        return (v - x0) * s

    def my(v):
        return (v - y0) * s

    for hx, col, dark, flip in ((170, (74, 150, 78), (52, 112, 58), 1),
                                (WORLD_W - 170, (222, 160, 66), (188, 128, 48), -1)):
        sx = mx(hx)
        if sx < -600 or sx > VW + 600:
            continue
        by = my(FRONT_Y - 60)
        w, hh = 160 * s, 140 * s
        d.polygon([(sx - w, by), (sx + w, by), (sx, by - hh)], fill=col,
                  outline=art.OUT, width=max(2, int(4 * s)))
        d.line([(sx, by - hh), (sx, by)], fill=dark, width=max(1, int(3 * s)))
        for k in (-0.55, 0.55):
            d.line([(sx + w * k, by), (sx, by - hh)], fill=dark, width=max(1, int(3 * s)))
        d.line([(sx, by - hh), (sx, by - hh - 110 * s)], fill=(90, 74, 52),
               width=max(1, int(4 * s)))
        d.polygon([(sx, by - hh - 110 * s), (sx + flip * 66 * s, by - hh - 90 * s),
                   (sx, by - hh - 68 * s)], fill=col, outline=art.OUT,
                  width=max(1, int(3 * s)))
    return im




# --------------------------------------------------------------- бойцы
POSES = 3
PW = 720          # ширина поля видимого (не используется напрямую)


def base_sprite(f, side, px=300):
    """спрайт нужного размера; look['h'] — реальная высота фигуры"""
    sd = "forest" if side == "FOREST" else "desert"
    look = dict(f["look"])
    look["h"] = px
    sp = art.draw_soldier(sd, px, bool(f["armed"]), look=look)
    bb = sp.getbbox()
    return sp.crop(bb) if bb else sp


def soft_shadow(w, h):
    sw = max(10, int(w * 1.0))
    sh = max(5, int(h * 0.12))
    im = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse([0, 0, sw - 1, sh - 1], fill=(40, 66, 32, 70))
    return im.filter(ImageFilter.GaussianBlur(max(1, sh // 3)))


_SPR = {}


class Fighter:
    """боец на поле; спрайты кэшируются по (ник, px, поза, глубина)"""

    def __init__(self, f, side, mx, my, px=300, facing=1, phase=0.0,
                 name=False, depth=0, lunge=0.0, name_lift=0, poses=POSES,
                 light=0.0):
        self.f, self.side = f, side
        self.mx, self.my = mx, my
        self.px, self.facing = px, facing
        self.phase, self.show_name = phase, name
        self.depth, self.lunge = depth, lunge
        self.name_lift = name_lift
        self.nposes = poses if name else 2
        self.light = light
        self.run = False
        self.hidden_after = None
        self.hide_from = None

    def sprite(self, pose):
        key = (self.f["user"], self.side, self.px, pose, self.facing, self.light)
        sp = _SPR.get(key)
        if sp is None:
            sp = base_sprite(self.f, self.side, self.px)
            if self.facing < 0:
                sp = sp.transpose(Image.FLIP_LEFT_RIGHT)
            if self.light:
                tint = Image.new("RGBA", sp.size, (226, 238, 206, 255))
                a = sp.split()[3]
                sp = Image.blend(sp, tint, self.light)
                sp.putalpha(a)
            _SPR[key] = sp
        return sp

    def alive(self, t):
        if self.hide_from is not None and t >= self.hide_from:
            return False
        if self.hidden_after is not None and t >= self.hidden_after:
            return False
        return True

    def world_pos(self, t):
        x = self.mx
        if self.lunge:
            x += self.facing * self.lunge * math.sin(t * 1.5 + self.phase)
        return x, self.my

    def bob(self, t):
        if self.run:
            return math.sin(t * 11.0 + self.phase) * 5.0
        return math.sin(t * 2.0 + self.phase) * (2.4 if self.show_name else 1.2)

    def box(self, cam, t):
        if not self.alive(t):
            return None
        x0, y0, zoom = cam
        sp = self.sprite(0)
        wx, wy = self.world_pos(t)
        sx = (wx - x0) * zoom
        sy = (wy - y0) * zoom + self.bob(t) * zoom
        w = max(1, int(sp.width * zoom))
        h = max(1, int(sp.height * zoom))
        if sx < -w or sx > VW + w or sy < -h * 1.1 or sy > VH + h:
            return None
        return int(sx - w / 2), int(sy - h), w, h, sx, sy

    def draw(self, canvas, cam, t):
        b = self.box(cam, t)
        if b is None:
            return
        bx, by, w, h, sx, sy = b
        pose = int((t * 2.4 + self.phase) * 2) % self.nposes
        sp = self.sprite(pose)
        canvas.alpha_composite(sp if (w, h) == sp.size
                               else sp.resize((w, h), Image.LANCZOS), (bx, by))

    def shadow(self, canvas, cam, t):
        b = self.box(cam, t)
        if b is None:
            return
        bx, by, w, h, sx, sy = b
        sh = soft_shadow(w, h)
        canvas.alpha_composite(sh, (int(sx - sh.width / 2), int(sy - sh.height * 0.60)))

    def draw_name(self, canvas, cam, t, used, maxw=None, base=17):
        if not self.show_name:
            return
        b = self.box(cam, t)
        if b is None:
            return
        bx, by, w, h, sx, sy = b
        mx = maxw or VW * 0.36
        top = by - 4 - self.name_lift
        for _ in range(8):
            cand = (sx - mx, top - 32, sx + mx, top + 3)
            if not any(not (cand[2] < u[0] or cand[0] > u[2] or
                            cand[3] < u[1] or cand[1] > u[3]) for u in used):
                break
            top -= 20
        used.append((sx - mx, top - 32, sx + mx, top + 3))
        scene.name_above(canvas, self.f["user"], sx, top, mx, base=base)




# --------------------------------------------------------------- раскладка
FRONT_Y = 1120
HORIZON = 520
ZOOM = 0.95
CAM_Y = 40

ROWS = (
    # (подъём ног, px, сдвиг от шва, шаг, сколько, глубина, осветление, имена)
    (0,    238, 118, 112, 3, 0, 0.00, True),
    (92,   188, 168, 104, 3, 1, 0.13, False),
    (186,  150, 232,  96, 4, 2, 0.30, False),
    (272,  120, 292,  88, 5, 3, 0.46, False),
)


def build_clash(front, mass, cx, rnd):
    """front[side][i], mass[side][row] — списки людей.
    Впереди 3 на 3 с никами, позади — ряды армии, светлеющие вглубь."""
    out = []
    for r, (dy, px, sft, stp, cnt, dep, light, names) in enumerate(ROWS):
        for side, sgn in (("FOREST", -1), ("DESERT", 1)):
            pool = front[side] if r == 0 else mass[side][r - 1]
            for i, f in enumerate(pool[:cnt]):
                x = cx + sgn * (sft + i * stp) + (rnd.uniform(-8, 8) if dep > 1 else 0)
                y = FRONT_Y - dy + (rnd.uniform(-8, 8) if dep > 1 else 0)
                out.append(Fighter(
                    f, side, x, y, px, facing=-sgn,
                    phase=(i * 2.1 + cx * 0.011 if dep == 0 else rnd.uniform(0, 6)),
                    name=names, depth=dep, lunge=(10 if dep == 0 else 0),
                    name_lift=(26 if i % 2 else 0), light=light,
                    poses=(3 if names else 2)))
    return out


# --------------------------------------------------------------- кадр
def compose(cam, fighters, t, hud=None, sparks=None):
    bg = render_bg(cam)
    bg = draw_camps(bg, cam, None)
    vis = []
    for f in fighters:
        b = f.box(cam, t)
        if b:
            vis.append((f, b))
    for f, b in vis:
        f.shadow(bg, cam, t)
    for f, b in sorted(vis, key=lambda z: (-z[0].depth, z[1][5])):
        f.draw(bg, cam, t)
    if sparks:
        draw_sparks(bg, cam, t, sparks)
    used = []
    for f, b in sorted(vis, key=lambda z: (z[0].depth, z[1][0])):
        f.draw_name(bg, cam, t, used)
    if hud:
        draw_hud(bg, hud)
    scene.watermark(bg)
    return bg


def draw_sparks(canvas, cam, t, xs):
    x0, y0, zoom = cam
    d = ImageDraw.Draw(canvas)
    for k, cx in enumerate(xs):
        for j in range(3):
            ph = (t * 1.9 + k * 0.7 + j * 0.33) % 1.0
            if ph > 0.5:
                continue
            a = 1 - ph / 0.5
            sx = (cx - x0) * zoom + math.sin(j * 2.1 + k) * 40 * zoom
            sy = (FRONT_Y - 190 - y0) * zoom + math.cos(j * 1.7 + k) * 30 * zoom
            r = (8 + 15 * a) * zoom
            col = (255, 248, 190) if j != 1 else (255, 206, 86)
            d.polygon([(sx, sy - r), (sx + r * 0.42, sy - r * 0.30),
                       (sx + r, sy), (sx + r * 0.42, sy + r * 0.30),
                       (sx, sy + r), (sx - r * 0.42, sy + r * 0.30),
                       (sx - r, sy), (sx - r * 0.42, sy - r * 0.30)],
                      fill=col, outline=art.OUT, width=max(1, int(2 * zoom)))


def draw_hud(canvas, hud):
    d = ImageDraw.Draw(canvas)
    lf, ld = hud["forest"], hud["desert"]
    f = scene.font(22)
    pad = 13
    tw = max(d.textlength(f"ЛЕС · {lf}", font=f), d.textlength(f"ПУСТЫНЯ · {ld}", font=f))
    bw = tw + pad * 2
    for name, n, col, left in (("ЛЕС", lf, (28, 92, 44), True),
                               ("ПУСТЫНЯ", ld, (156, 92, 20), False)):
        txt = f"{name} · {n}"
        x = 18 if left else VW - 18 - bw
        d.rounded_rectangle([x, 20, x + bw, 66], radius=14,
                            fill=(255, 252, 240), outline=col, width=3)
        d.text((x + pad, 28), txt, font=f, fill=col)
