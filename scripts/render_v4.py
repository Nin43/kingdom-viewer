#!/usr/bin/env python3
"""Render Nin reel v4 — recreation of the 'morning love' reference (4_5811071896581573872.mp4):
same audio (music + words) reused as-is, visuals with Nin & Nika. 10 scenes in bed,
hearts-in-bubbles. Output 720x1280@30, CRF18, bt709."""
import math
import subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageFilter

W, H = 720, 1280
FPS = 30
DUR = 8.57
N_FRAMES = int(round(DUR * FPS))  # 257

# scene starts = original cuts (beats identical to reference)
STARTS = [0.00, 1.30, 2.40, 3.10, 3.80, 4.40, 5.40, 5.97, 6.80, 7.27]
ENDS = STARTS[1:] + [DUR]
XF = 0.18

# subtitles appear exactly at voice onsets of the original audio track
SUBS = [
    ("Good morning", 0.39, 1.27),
    ("Darling", 1.34, 2.14),
    ("Hii", 3.06, 3.46),
    ("Beautifull", 3.57, 4.09),
    ("Hii", 4.17, 4.53),
    ("Beautifooolll", 4.74, 5.48),
    ("Hii", 5.56, 5.69),
    ("Cutie pie", 5.90, 6.69),
    ("Hii", 6.92, 7.34),
    ("Cutiepieeeee", 7.63, 8.24),
]

F_BUBBLE = "work/fonts/ComicNeueBold.ttf"
F_SUB = "work/fonts/NunitoExtraBold.ttf"
F_HEART = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
ASSET = "work/assets4/scene{}.jpg"
AUDIO = "work/audio/audio3.wav"
OUT = "work/out/nin_reel_v4.mp4"
MASTER = (810, 1440)


def smooth(u):
    return u * u * (3 - 2 * u)


def load_masters():
    out = []
    for i in range(1, len(STARTS) + 1):
        im = Image.open(ASSET.format(i)).convert("RGB")
        out.append(ImageOps.fit(im, MASTER, Image.LANCZOS, centering=(0.5, 0.5)))
    return out


def ken_burns(master, u, zoom_in):
    s0, s1 = (1.00, 1.068) if zoom_in else (1.068, 1.00)
    s = s0 + (s1 - s0) * smooth(min(max(u, 0.0), 1.0))
    cw, ch = W / s, H / s
    cx, cy = MASTER[0] / 2, MASTER[1] / 2
    return master.resize((W, H), Image.LANCZOS, box=(cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2))


def scene_index(t):
    idx = 0
    for i, s in enumerate(STARTS):
        if t >= s - 1e-9:
            idx = i
    return idx


# ---------- bubbles ----------
def heart_glyph(d, x, y, s):
    """Hollow heart '♡' (dark outline, white core)."""
    dark = (25, 18, 12, 255)
    white = (255, 255, 255, 255)

    def shape(px, py, ps, col):
        rr = ps * 0.26
        d.ellipse([px + ps * 0.12, py + ps * 0.16, px + ps * 0.12 + 2 * rr, py + ps * 0.16 + 2 * rr], fill=col)
        d.ellipse([px + ps * 0.88 - 2 * rr, py + ps * 0.16, px + ps * 0.88, py + ps * 0.16 + 2 * rr], fill=col)
        d.polygon([(px + ps * 0.10, py + ps * 0.52), (px + ps * 0.90, py + ps * 0.52), (px + ps * 0.5, py + ps * 0.92)], fill=col)

    shape(x, y, s, dark)
    shape(x + s * 0.19, y + s * 0.21, s * 0.62, white)


def draw_bubble(base_rgba, spec):
    pad_x, pad_y = 46, 34
    fonts = {}
    line_dims = []
    for text, size in spec["lines"]:
        f = fonts.get(size) or ImageFont.truetype(F_BUBBLE, size)
        fonts[size] = f
        has_h = text.endswith("\u2661")
        base = text[:-1].rstrip() if has_h else text
        b = f.getbbox(base)
        tw, th = b[2] - b[0], b[3] - b[1]
        hw = int(size * 0.72) if has_h else 0
        gap = int(size * 0.18) if has_h else 0
        line_dims.append((base, f, tw + gap + hw, th, has_h, size))
    bw = max(d[2] for d in line_dims) + 2 * pad_x
    bh = sum(d[3] for d in line_dims) + 2 * pad_y + 8 * (len(line_dims) - 1)
    cx, cy = spec["center"]
    tx, ty = spec["tail"]
    x0, y0 = int(cx - bw / 2), int(cy - bh / 2)
    x1, y1 = int(cx + bw / 2), int(cy + bh / 2)

    layer = Image.new("RGBA", base_rgba.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    cloud = spec.get("cloud", False)

    # tail geometry: from bubble edge outward
    ang = math.atan2(ty - cy, tx - cx)
    dx, dy = math.cos(ang), math.sin(ang)
    hx, hy = bw / 2 - 14, bh / 2 - 10
    t_edge = min(hx / max(1e-6, abs(dx)), hy / max(1e-6, abs(dy)))
    bx, by = cx + t_edge * dx, cy + t_edge * dy
    p3 = (bx + 52 * dx, by + 52 * dy)
    perp = ang + math.pi / 2
    half = 22
    p1 = (bx + half * math.cos(perp), by + half * math.sin(perp))
    p2 = (bx - half * math.cos(perp), by - half * math.sin(perp))

    # shadow
    sh = Image.new("RGBA", base_rgba.size, (0, 0, 0, 0))
    ds = ImageDraw.Draw(sh)
    off = (5, 8)
    if cloud:
        for (ccx, ccy, r) in cloud_circles(bw, bh, cx + off[0], cy + off[1]):
            ds.ellipse([ccx - r, ccy - r, ccx + r, ccy + r], fill=(80, 60, 30, 70))
    else:
        ds.rounded_rectangle([x0 + off[0], y0 + off[1], x1 + off[0], y1 + off[1]], radius=min(70, bh // 2), fill=(80, 60, 30, 70))
    ds.polygon([(p1[0] + off[0], p1[1] + off[1]), (p2[0] + off[0], p2[1] + off[1]), (p3[0] + off[0], p3[1] + off[1])], fill=(80, 60, 30, 70))
    base_rgba.alpha_composite(sh.filter(ImageFilter.GaussianBlur(4)))

    def shrink(p, c, k):
        return (c[0] + (p[0] - c[0]) * k, c[1] + (p[1] - c[1]) * k)

    cen = ((p1[0] + p2[0] + p3[0]) / 3, (p1[1] + p2[1] + p3[1]) / 3)
    if cloud:
        for (ccx, ccy, r) in cloud_circles(bw, bh, cx, cy):
            d.ellipse([ccx - r - 6, ccy - r - 6, ccx + r + 6, ccy + r + 6], fill=(25, 18, 12, 255))
        d.polygon([p1, p2, p3], fill=(25, 18, 12, 255))
        for (ccx, ccy, r) in cloud_circles(bw, bh, cx, cy):
            d.ellipse([ccx - r + 2, ccy - r + 2, ccx + r - 2, ccy + r - 2], fill=(255, 255, 255, 255))
        d.polygon([shrink(p1, cen, 0.88), shrink(p2, cen, 0.88), shrink(p3, cen, 0.95)], fill=(255, 255, 255, 255))
    else:
        r = min(70, bh // 2)
        d.rounded_rectangle([x0, y0, x1, y1], radius=r, fill=(25, 18, 12, 255))
        d.polygon([p1, p2, p3], fill=(25, 18, 12, 255))
        ins = 7
        d.rounded_rectangle([x0 + ins, y0 + ins, x1 - ins, y1 - ins], radius=max(4, r - ins), fill=(255, 255, 255, 255))
        d.polygon([shrink(p1, cen, 0.86), shrink(p2, cen, 0.86), shrink(p3, cen, 0.94)], fill=(255, 255, 255, 255))

    yy = y0 + pad_y
    for base, f, tot_w, th, has_h, size in line_dims:
        if base == "...":
            r_dot = 10
            total = 6 * r_dot + 2 * 16
            sx = cx - total / 2 + r_dot
            for k in range(3):
                d.ellipse([sx - r_dot, cy - r_dot, sx + r_dot, cy + r_dot], fill=(25, 18, 12, 255))
                sx += 2 * r_dot + 16
        else:
            xb = cx - tot_w / 2
            d.text((xb, yy), base, font=f, fill=(25, 18, 12, 255))
            if has_h:
                hs = int(size * 0.72)
                b2 = f.getbbox(base)
                hx = xb + (b2[2] - b2[0]) + int(size * 0.18)
                hy = yy + th / 2 - hs * 0.52
                heart_glyph(d, hx, hy, hs)
        yy += th + 8
    base_rgba.alpha_composite(layer)


def cloud_circles(bw, bh, cx, cy):
    """Union-of-circles cloud shape (black circles then white circles => clean outline)."""
    rx, ry = bw / 2, bh / 2
    circ = []
    # body
    circ.append((cx, cy, min(rx, ry) * 0.92))
    for k in range(6):
        a = k * math.pi / 3 + 0.35
        circ.append((cx + rx * 0.58 * math.cos(a), cy + ry * 0.52 * math.sin(a), min(rx, ry) * 0.55))
    for k in range(4):
        a = k * math.pi / 2 + 0.9
        circ.append((cx + rx * 0.82 * math.cos(a), cy + ry * 0.74 * math.sin(a), min(rx, ry) * 0.38))
    return circ


def draw_note_bubble(base_rgba, cx, cy, r=52):
    layer = Image.new("RGBA", base_rgba.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.ellipse([cx - r + 4, cy - r + 8, cx + r + 4, cy + r + 8], fill=(80, 60, 30, 70))
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(25, 18, 12, 255))
    d.ellipse([cx - r + 7, cy - r + 7, cx + r - 7, cy + r - 7], fill=(255, 255, 255, 255))
    # eighth note
    nx, ny = cx - 12, cy + 16
    d.ellipse([nx - 17, ny - 12, nx + 17, ny + 12], fill=(25, 18, 12, 255))
    d.rectangle([nx + 11, ny - 52, nx + 21, ny - 4], fill=(25, 18, 12, 255))
    d.polygon([(nx + 21, ny - 54), (nx + 44, ny - 42), (nx + 21, ny - 32)], fill=(25, 18, 12, 255))
    # tail to girl (down-left)
    d.polygon([(cx - r * 0.7, cy + r * 0.55), (cx - r * 0.25, cy + r * 0.8), (cx - r * 1.35, cy + r * 1.5)], fill=(25, 18, 12, 255))
    d.polygon([(cx - r * 0.72, cy + r * 0.62), (cx - r * 0.36, cy + r * 0.78), (cx - r * 1.18, cy + r * 1.32)], fill=(255, 255, 255, 255))
    base_rgba.alpha_composite(layer)


def draw_accent_text(base_rgba, txt, pos, size=64, color=(226, 87, 76, 255)):
    f = ImageFont.truetype(F_SUB, size)
    layer = Image.new("RGBA", base_rgba.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.text(pos, txt, font=f, fill=color, stroke_width=8, stroke_fill=(255, 255, 255, 255))
    base_rgba.alpha_composite(layer)


def draw_strokes(base_rgba, cx, cy, ang0=-1.2, n=3, length=34, gap=18, color=(25, 18, 12, 255)):
    layer = Image.new("RGBA", base_rgba.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for k in range(n):
        a = ang0 + k * 0.28
        x0 = cx + k * gap * math.cos(ang0 + 1.2)
        y0 = cy + k * gap * math.sin(ang0 + 1.2)
        d.line([(x0, y0), (x0 + length * math.cos(a), y0 + length * math.sin(a))], fill=color, width=7)
    base_rgba.alpha_composite(layer)


def draw_scribble(base_rgba, cx, cy, scale=1.0):
    rng = np.random.default_rng(42)
    layer = Image.new("RGBA", base_rgba.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    pts = []
    x, y = cx, cy
    for k in range(22):
        x += rng.uniform(-26, 26) * scale
        y += rng.uniform(-18, 18) * scale
        pts.append((x, y))
    d.line(pts, fill=(60, 42, 30, 255), width=6, joint="curve")
    # little tail
    d.line([(pts[-1][0], pts[-1][1]), (pts[-1][0] + 26, pts[-1][1] + 30)], fill=(60, 42, 30, 255), width=5)
    base_rgba.alpha_composite(layer)


def draw_shake_marks(base_rgba, x, y, flip=False):
    layer = Image.new("RGBA", base_rgba.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for k in range(2):
        ox = x + k * 16
        pts = [(ox + 26 * math.cos(a * 0.35), y + k * 26 + 30 * math.sin(a * 0.35)) for a in range(3, 9)]
        if flip:
            pts = [(2 * x - px, py) for px, py in pts]
        d.line(pts, fill=(25, 18, 12, 255), width=6, joint="curve")
    base_rgba.alpha_composite(layer)


# ---------- bubbles per scene ----------
BUBBLES = [
    [dict(lines=[("Good morning \u2661", 58)], center=(400, 235), tail=(352, 352))],
    [dict(lines=[("Darling \u2661", 64)], center=(415, 240), tail=(368, 352))],
    [dict(lines=[("Hii \u2661", 64)], center=(430, 235), tail=(385, 350))],
    [dict(lines=[("Beautifull \u2661", 58)], center=(415, 235), tail=(352, 350))],
    [dict(lines=[("Hii \u2661", 64)], center=(425, 235), tail=(380, 350))],
    [dict(lines=[("Beautifooolll \u2661", 56)], center=(405, 235), tail=(352, 348))],
    [dict(lines=[("Hii \u2661", 64)], center=(430, 235), tail=(385, 350))],
    [dict(lines=[("Cutie pie \u2661", 60)], center=(415, 235), tail=(358, 350))],
    [dict(lines=[("Hii \u2661", 64)], center=(430, 235), tail=(385, 350))],
    [dict(lines=[("Cutiepieeeee \u2661", 52)], center=(400, 215), tail=(360, 330))],
]

# extra accents per scene index
def draw_accents(base_rgba, idx):
    if idx == 0:
        draw_strokes(base_rgba, 118, 312, ang0=-1.15)
    elif idx == 1:
        s = heart_sprite(48, (232, 96, 110))
        base_rgba.alpha_composite(s, (104, 292))
        draw_strokes(base_rgba, 604, 318, ang0=-1.15)
    elif idx == 2:
        draw_strokes(base_rgba, 118, 312, ang0=-1.15)
    elif idx == 3:
        s = heart_sprite(48, (232, 96, 110))
        base_rgba.alpha_composite(s, (104, 298))
        draw_strokes(base_rgba, 604, 314, ang0=-1.15)
    elif idx == 4:
        draw_strokes(base_rgba, 118, 316, ang0=-1.15)
    elif idx == 5:
        s1 = heart_sprite(52, (232, 96, 110))
        base_rgba.alpha_composite(s1, (100, 288))
        s2 = heart_sprite(38, (232, 96, 110))
        base_rgba.alpha_composite(s2, (170, 232))
        draw_strokes(base_rgba, 610, 318, ang0=-1.15)
    elif idx == 6:
        draw_strokes(base_rgba, 118, 312, ang0=-1.15)
    elif idx == 7:
        s1 = heart_sprite(50, (232, 96, 110))
        base_rgba.alpha_composite(s1, (100, 292))
        s2 = heart_sprite(36, (232, 96, 110))
        base_rgba.alpha_composite(s2, (168, 236))
        draw_strokes(base_rgba, 606, 316, ang0=-1.15)
    elif idx == 8:
        s1 = heart_sprite(50, (232, 96, 110))
        base_rgba.alpha_composite(s1, (100, 292))
        s2 = heart_sprite(36, (232, 96, 110))
        base_rgba.alpha_composite(s2, (168, 236))
        draw_strokes(base_rgba, 606, 316, ang0=-1.15)
    elif idx == 9:
        s1 = heart_sprite(52, (232, 96, 110))
        base_rgba.alpha_composite(s1, (98, 286))
        s2 = heart_sprite(38, (232, 96, 110))
        base_rgba.alpha_composite(s2, (168, 230))
        draw_strokes(base_rgba, 608, 312, ang0=-1.15)


# ---------- particles ----------
def heart_sprite(size=110, color=(242, 126, 157)):
    s = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(s)
    r = size * 0.26
    d.ellipse([size * 0.12, size * 0.16, size * 0.12 + 2 * r, size * 0.16 + 2 * r], fill=color + (255,))
    d.ellipse([size * 0.88 - 2 * r, size * 0.16, size * 0.88, size * 0.16 + 2 * r], fill=color + (255,))
    d.polygon([(size * 0.10, size * 0.52), (size * 0.90, size * 0.52), (size * 0.5, size * 0.92)], fill=color + (255,))
    return s


def sparkle_sprite(size=90):
    s = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(s)
    c = size / 2
    pts = []
    for k in range(4):
        a = math.pi / 2 * k
        pts.append((c + c * 0.92 * math.cos(a), c + c * 0.92 * math.sin(a)))
        a2 = a + math.pi / 4
        pts.append((c + c * 0.16 * math.cos(a2), c + c * 0.16 * math.sin(a2)))
    d.polygon(pts, fill=(255, 201, 77, 255))
    d.polygon([(x - 2.5, y - 2.5) for x, y in pts], fill=(255, 233, 160, 255))
    return s


class Particles:
    def __init__(self, seed):
        self.rng = np.random.default_rng(seed)

    def hearts(self, t):
        img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        if not hasattr(self, "_hearts"):
            self._hearts = []
            for _ in range(8):
                self._hearts.append(dict(
                    x=self.rng.uniform(30, W - 30), y=self.rng.uniform(220, H - 180),
                    vy=self.rng.uniform(22, 46), sway=self.rng.uniform(14, 30),
                    ph=self.rng.uniform(0, 6.28), sc=self.rng.uniform(0.35, 0.8),
                    rot=self.rng.uniform(-18, 18),
                ))
        spr = heart_sprite()
        for h in self._hearts:
            y = h["y"] - t * h["vy"]
            x = h["x"] + math.sin(t * 1.7 + h["ph"]) * h["sway"]
            if y < -120:
                y += H + 200
            s = h["sc"] * (1 + 0.08 * math.sin(t * 3 + h["ph"]))
            sp = spr.resize((int(110 * s), int(110 * s)), Image.LANCZOS).rotate(h["rot"] + math.sin(t + h["ph"]) * 8, expand=True)
            img.alpha_composite(sp, (int(x), int(y)))
        return img

    def sparkles(self, t):
        img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        if not hasattr(self, "_sp"):
            self._sp = []
            for _ in range(6):
                self._sp.append(dict(
                    x=self.rng.uniform(60, W - 80), y=self.rng.uniform(240, 560),
                    ph=self.rng.uniform(0, 6.28), sc=self.rng.uniform(0.5, 1.0),
                ))
        spr = sparkle_sprite()
        for s0 in self._sp:
            tw = abs(math.sin(t * 2.1 + s0["ph"]))
            s = s0["sc"] * (0.45 + 0.55 * tw)
            if s < 0.12:
                continue
            sp = spr.resize((max(2, int(90 * s)), max(2, int(90 * s))), Image.LANCZOS)
            img.alpha_composite(sp, (int(s0["x"]), int(s0["y"])))
        return img


def draw_subtitles(img, t):
    f = ImageFont.truetype(F_SUB, 44)
    txt = None
    for s, st, en in SUBS:
        end_show = max(en + 0.35, st + 0.5)
        if st <= t < end_show:
            txt = s
    if txt is None:
        return
    d = ImageDraw.Draw(img)
    b = d.textbbox((0, 0), txt, font=f, stroke_width=5)
    tw, th = b[2] - b[0], b[3] - b[1]
    x, y = (W - tw) / 2 - b[0], 1146 - b[1]
    d.text((x, y), txt, font=f, fill=(255, 255, 255, 255), stroke_width=5, stroke_fill=(43, 32, 24, 255))


def draw_watermark(img):
    f = ImageFont.truetype(F_SUB, 27)
    d = ImageDraw.Draw(img)
    txt = "[Nin]"
    b = d.textbbox((0, 0), txt, font=f, stroke_width=2)
    tw, th = b[2] - b[0], b[3] - b[1]
    x, y = W - 26 - tw - b[0], H - 26 - th - b[1]
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ds = ImageDraw.Draw(sh)
    ds.text((x, y + 2), txt, font=f, fill=(30, 22, 16, 90))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(2)))
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    dl = ImageDraw.Draw(lay)
    dl.text((x, y), txt, font=f, fill=(255, 255, 255, 118), stroke_width=2, stroke_fill=(255, 255, 255, 60))
    img.alpha_composite(lay)


def render_frame(t, masters, particles):
    idx = scene_index(t)
    u = (t - STARTS[idx]) / max(1e-6, ENDS[idx] - STARTS[idx])
    frame = ken_burns(masters[idx], u, zoom_in=(idx % 2 == 0)).convert("RGBA")

    if idx > 0:
        b = STARTS[idx]
        if t < b + XF / 2:
            a = smooth(min(max((t - (b - XF / 2)) / XF, 0.0), 1.0))
            prev = idx - 1
            up = (t - STARTS[prev]) / max(1e-6, ENDS[prev] - STARTS[prev])
            f_prev = ken_burns(masters[prev], up, zoom_in=(prev % 2 == 0)).convert("RGBA")
            frame = Image.blend(f_prev, frame, a)

    if idx in (5, 8, 9):
        frame.alpha_composite(particles.hearts(t - STARTS[idx]))

    for spec in BUBBLES[idx]:
        draw_bubble(frame, spec)
    draw_accents(frame, idx)
    draw_subtitles(frame, t)
    draw_watermark(frame)

    g = 1.0
    if t < 0.25:
        g = smooth(t / 0.25)
    if t > DUR - 0.35:
        g = smooth((DUR - t) / 0.35)
    if g < 1.0:
        arr = np.array(frame.convert("RGB")).astype(np.float32) * g
        return Image.fromarray(arr.astype(np.uint8))
    return frame.convert("RGB")


def main():
    import os
    os.makedirs("work/out", exist_ok=True)
    masters = load_masters()
    particles = Particles(11)

    ff = subprocess.check_output(
        ["python3", "-c", "import imageio_ffmpeg,sys; sys.stdout.write(imageio_ffmpeg.get_ffmpeg_exe())"]
    ).decode()

    enc = subprocess.Popen(
        [
            ff, "-y",
            "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
            "-i", AUDIO,
            "-map", "0:v:0", "-map", "1:a:0",
            "-c:v", "libx264", "-preset", "slow", "-crf", "18",
            "-pix_fmt", "yuv420p",
            "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
            "-profile:v", "high", "-level", "4.0",
            "-c:a", "aac", "-b:a", "192k",
            "-af", "apad", "-t", f"{DUR:.3f}",
            "-movflags", "+faststart",
            OUT,
        ],
        stdin=subprocess.PIPE,
    )
    for i in range(N_FRAMES):
        t = i / FPS
        enc.stdin.write(render_frame(t, masters, particles).tobytes())
        if i % 60 == 0:
            print(f"frame {i}/{N_FRAMES}")
    enc.stdin.close()
    enc.wait()
    print("done", OUT, "rc", enc.returncode)


if __name__ == "__main__":
    main()
