#!/usr/bin/env python3
"""aura/art.py — core 2D helpers: layers, gradients, shading, Part, Camera.
Device canvas 1440x2560 (SS=2), output downscaled to 720x1280."""
import math
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops

SS = 2                      # supersample factor
W, H = 720 * SS, 1280 * SS  # device canvas 1440x2560
LW, LH = 720, 1280          # logical size (final output)

_font_cache = {}
_FONT_CANDIDATES = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf",
]


def font(size, weight=800):
    key = (size, weight)
    if key not in _font_cache:
        path = next((p for p in _FONT_CANDIDATES if os.path.exists(p)), None)
        _font_cache[key] = ImageFont.truetype(path, size)
    return _font_cache[key]


def layer(w=None, h=None, color=None):
    img = Image.new("RGBA", (w or W, h or H))
    if color is not None:
        ImageDraw.Draw(img).rectangle([0, 0, img.size[0], img.size[1]], fill=color)
    return img


def _c4(c):
    return tuple(c) + (255,) if len(c) == 3 else tuple(c)


def vgrad_img(w, h, top, bot, gamma=1.0):
    """Vertical gradient image RGBA. Colors must be 4-tuples."""
    t = (np.linspace(0, 1, h) ** gamma)[:, None, None]
    top4 = np.array(_c4(top), dtype=np.float32)[None, None, :]
    bot4 = np.array(_c4(bot), dtype=np.float32)[None, None, :]
    arr = (top4 * (1 - t) + bot4 * t).astype(np.uint8)
    return Image.fromarray(arr, "RGBA").resize((w, h)) if arr.shape[1] != w else \
        Image.fromarray(np.repeat(arr, w, axis=1), "RGBA")


def radial_img(w, h, inner, outer, cx=0.5, cy=0.5, rx=0.5, ry=0.5):
    """Radial (elliptic) gradient: inner at (cx,cy) fraction -> outer at r=1."""
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    dx = (xx / w - cx) / max(rx, 1e-4)
    dy = (yy / h - cy) / max(ry, 1e-4)
    r = np.clip(np.sqrt(dx * dx + dy * dy), 0, 1)[:, :, None]
    i4 = np.array(_c4(inner), dtype=np.float32)[None, None, :]
    o4 = np.array(_c4(outer), dtype=np.float32)[None, None, :]
    return Image.fromarray((i4 * (1 - r) + o4 * r).astype(np.uint8), "RGBA")


def shape_mask(size, draw_fn):
    m = Image.new("L", size, 0)
    draw_fn(ImageDraw.Draw(m))
    return m


def gradient_shape(canvas, pts, ctop, cbot, outline=(18, 16, 22, 255), ow=0,
                   gamma=1.0):
    """Polygon filled with a vertical gradient clipped to its bbox."""
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    x0, x1 = int(min(xs)), int(max(xs))
    y0, y1 = int(min(ys)), int(max(ys))
    w, h = max(1, x1 - x0), max(1, y1 - y0)
    grad = vgrad_img(w, h, ctop, cbot, gamma)
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).polygon([(x - x0, y - y0) for x, y in pts], fill=255)
    canvas.paste(grad, (x0, y0), mask)
    if ow:
        ImageDraw.Draw(canvas).polygon(pts, outline=outline, width=ow)


def ellipse_shaded(canvas, box, ctop, cbot, outline=(18, 16, 22, 255), ow=0,
                   gamma=1.0):
    x0, y0, x1, y1 = [int(v) for v in box]
    w, h = max(1, x1 - x0), max(1, y1 - y0)
    grad = vgrad_img(w, h, ctop, cbot, gamma)
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).ellipse([0, 0, w - 1, h - 1], fill=255)
    canvas.paste(grad, (x0, y0), mask)
    if ow:
        ImageDraw.Draw(canvas).ellipse([x0, y0, x1, y1], outline=outline, width=ow)


def shade_pass(sprite, bottom=90, top=55, edge=55, edge_w=9, gamma=1.4):
    """Darken sprite bottom + silhouette edges (alpha-masked)."""
    w, h = sprite.size
    a = np.asarray(sprite.getchannel("A"), dtype=np.float32) / 255.0
    yy = (np.linspace(0, 1, h) ** gamma)[:, None]
    dark = a * yy * (bottom / 255.0)
    ab = np.asarray(sprite.getchannel("A").filter(ImageFilter.GaussianBlur(edge_w)),
                    dtype=np.float32) / 255.0
    edgem = np.clip(a - ab, 0, 1) * (edge / 255.0)
    shade = np.zeros((h, w, 4), dtype=np.uint8)
    shade[:, :, 3] = (np.clip(dark + edgem, 0, 1) * 255).astype(np.uint8)
    out = sprite.copy()
    out.alpha_composite(Image.fromarray(shade, "RGBA"))
    return out


def drop_shadow(canvas, sprite, pos, dx=10, dy=16, blur=12, alpha=110):
    a = sprite.getchannel("A").point(lambda p: p * alpha // 255)
    sh = Image.new("RGBA", sprite.size, (0, 0, 0, 0))
    sh.putalpha(a)
    sh = sh.filter(ImageFilter.GaussianBlur(blur))
    canvas.alpha_composite(sh, (int(pos[0] + dx), int(pos[1] + dy)))


def dir_blur(img, dx, dy, steps=7):
    """Directional motion blur via averaged offsets."""
    acc = np.asarray(img).astype(np.float32)
    n = 1
    for i in range(1, steps + 1):
        sh = ImageChops.offset(img, int(dx * i / steps), int(dy * i / steps))
        acc += np.asarray(sh).astype(np.float32)
        n += 1
    return Image.fromarray((acc / n).astype(np.uint8), "RGBA")


def add_glow(canvas, sprite, pos, color, radius=30, gain=0.85, core=True):
    a = sprite.getchannel("A").point(lambda p: int(p * gain))
    glow = Image.new("RGBA", sprite.size, (0, 0, 0, 0))
    gc = Image.new("RGBA", sprite.size, _c4(color))
    glow = Image.composite(gc, glow, a)
    glow = glow.filter(ImageFilter.GaussianBlur(radius))
    canvas.alpha_composite(glow, (int(pos[0]), int(pos[1])))
    if core:
        canvas.alpha_composite(sprite, (int(pos[0]), int(pos[1])))


def vignette(img, strength=0.42):
    w, h = img.size
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    r = np.sqrt(((xx / w) - 0.5) ** 2 + ((yy / h) - 0.5) ** 2) / 0.7071
    fac = 1.0 - strength * np.clip((r - 0.55) / 0.45, 0, 1) ** 1.5
    arr = np.asarray(img).astype(np.float32)
    arr[:, :, :3] *= fac[:, :, None]
    return Image.fromarray(arr.astype(np.uint8), "RGBA")


def grain(img, amount=6, seed=None):
    rng = np.random.default_rng(seed)
    n = rng.integers(-amount, amount + 1, (img.size[1], img.size[0], 1))
    arr = np.asarray(img).astype(np.int16)
    arr[:, :, :3] = np.clip(arr[:, :, :3] + n, 0, 255)
    return Image.fromarray(arr.astype(np.uint8), "RGBA")


class Part:
    """A sprite with a pivot; draw() rotates around pivot and pastes so pivot lands at pos."""

    def __init__(self, img, pivot, z=0):
        self.img = img
        self.px, self.py = pivot
        self.z = z

    def draw(self, canvas, pos, angle=0.0, scale=1.0, flip=False, alpha=255):
        img, px, py = self.img, self.px, self.py
        if flip:
            img = img.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
            px = img.size[0] - 1 - px
        if scale != 1.0:
            img = img.resize((max(1, int(img.size[0] * scale)),
                              max(1, int(img.size[1] * scale))), Image.LANCZOS)
            px *= scale
            py *= scale
        if alpha < 255:
            img = img.copy()
            img.putalpha(img.getchannel("A").point(lambda p: p * alpha // 255))
        if angle % 360:
            rot = img.rotate(angle, expand=True, resample=Image.BICUBIC)
            rad = math.radians(angle)
            cx, cy = img.size[0] / 2, img.size[1] / 2
            dx, dy = px - cx, py - cy
            # PIL rotate(+a) is CCW on screen: (dx,dy)->(dx cos+dy sin, -dx sin+dy cos)
            npx = rot.size[0] / 2 + dx * math.cos(rad) + dy * math.sin(rad)
            npy = rot.size[1] / 2 - dx * math.sin(rad) + dy * math.cos(rad)
        else:
            rot, npx, npy = img, px, py
        canvas.alpha_composite(rot, (int(pos[0] - npx), int(pos[1] - npy)))


def rot_point(px, py, cx, cy, ang_deg):
    """Rotate point around center by angle (PIL positive = CCW)."""
    r = math.radians(ang_deg)
    dx, dy = px - cx, py - cy
    return (cx + dx * math.cos(r) + dy * math.sin(r),
            cy - dx * math.sin(r) + dy * math.cos(r))


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def ease_out(p, k=2.0):
    return 1 - (1 - clamp(p)) ** k


def ease_in(p, k=2.0):
    return clamp(p) ** k


def ease_io(p):
    p = clamp(p)
    return p * p * (3 - 2 * p)


def lerp(a, b, t):
    return a + (b - a) * t


def lerp_pt(a, b, t):
    return (lerp(a[0], b[0], t), lerp(a[1], b[1], t))


def damped(t, amp=0.1, decay=5.0, freq=16.0):
    return amp * math.exp(-decay * t) * math.sin(freq * t)


class Camera:
    """Crop window over an oversized world canvas; animated zoom/pan/shake."""

    def __init__(self, world_w, world_h, zoom=1.0, cx=0.5, cy=0.5):
        self.ww, self.wh = world_w, world_h
        self.zoom = zoom
        self.cx, self.cy = cx, cy   # focus, fraction of world
        self.sx = self.sy = 0.0     # shake px

    def apply(self, world):
        z = max(1e-3, self.zoom)
        cw, ch = W / z, H / z
        cx = self.cx * self.ww + self.sx
        cy = self.cy * self.wh + self.sy
        x0 = int(clamp(cx - cw / 2, 0, self.ww - cw))
        y0 = int(clamp(cy - ch / 2, 0, self.wh - ch))
        crop = world.crop((x0, y0, int(x0 + cw), int(y0 + ch)))
        return crop.resize((W, H), Image.LANCZOS)


def shake_at(t, events, decay=9.0, freq=34.0):
    """events: list of (t0, amplitude). Returns (sx, sy) at time t."""
    x = y = 0.0
    for i, (t0, amp) in enumerate(events):
        if t >= t0:
            dt = t - t0
            m = amp * math.exp(-decay * dt)
            x += m * math.sin(freq * dt + i * 1.7)
            y += m * math.cos(freq * 1.31 * dt + i * 2.3)
    return x, y
