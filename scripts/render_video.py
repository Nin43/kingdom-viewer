#!/usr/bin/env python3
"""Render the Nin reel: 8 scene images + bubbles + subtitles + watermark + particles,
crossfades + Ken Burns, muxed with the original reference audio. Output 720x1280@30, CRF18."""
import math
import subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageFilter

W, H = 720, 1280
FPS = 30
DUR = 10.10
N_FRAMES = int(round(DUR * FPS))  # 303

# ---- timeline: phrase starts (audio-accurate) ----
STARTS = [0.00, 0.97, 2.13, 3.12, 4.14, 4.85, 5.81, 7.34]
ENDS = STARTS[1:] + [DUR]
XF = 0.2  # crossfade duration

PHRASES = [
    "I'm BIG!", "I'm big!", "I'm BRAVE!", "I'm brave!",
    "I'm BEAUTIFUL!", "I'm bububu!", "Come here!", "Lemme give u a hug!",
]

# bubble sets per scene: list of dicts {lines:[(text,size)], center:(x,y), tail:(x,y)}
# centers/tails tuned so bubbles stay in empty sky area and point at the speaker.
BUBBLES = [
    # S1: boy center-left speaks
    [dict(lines=[("I'm", 58), ("BIG!", 104)], center=(505, 195), tail=(430, 285))],
    # S2: boy (big) + girl right (small)
    [dict(lines=[("I'm", 56), ("BIG!", 100)], center=(255, 175), tail=(275, 285)),
     dict(lines=[("I'm", 40), ("big!", 68)], center=(588, 350), tail=(555, 430))],
    # S3: boy right speaks -> bubble upper-center pointing right-down
    [dict(lines=[("I'm", 56), ("BRAVE!", 84)], center=(385, 185), tail=(455, 275))],
    # S4: boy left (big) + girl right (small)
    [dict(lines=[("I'm", 54), ("BRAVE!", 78)], center=(245, 175), tail=(255, 285)),
     dict(lines=[("I'm", 38), ("brave!", 60)], center=(595, 345), tail=(565, 425))],
    # S5: boy left speaks
    [dict(lines=[("I'm", 56), ("BEAUTIFUL!", 62)], center=(430, 185), tail=(345, 275))],
    # S6: boy big + girl right small
    [dict(lines=[("I'm", 52), ("BEAUTIFUL!", 58)], center=(235, 175), tail=(225, 285)),
     dict(lines=[("I'm", 38), ("bububu!", 56)], center=(592, 350), tail=(562, 430))],
    # S7: boy left speaks
    [dict(lines=[("Come", 62), ("here!", 88)], center=(395, 195), tail=(330, 300))],
    # S8: both center
    [dict(lines=[("Lemme", 54), ("give u", 54), ("a hug!", 72)], center=(430, 215), tail=(375, 320))],
]

FONT_DIR = "work/fonts"
F_BUBBLE = f"{FONT_DIR}/ComicNeueBold.ttf"
F_SUB = f"{FONT_DIR}/NunitoExtraBold.ttf"

ASSET = "work/assets/scene{}.jpg"
AUDIO = "work/audio/audio.wav"
OUT = "work/out/nin_reel_v2.mp4"

MASTER = (810, 1440)  # Ken Burns headroom (9:16)


def smooth(u):
    return u * u * (3 - 2 * u)


def load_masters():
    masters = []
    for i in range(1, 9):
        im = Image.open(ASSET.format(i)).convert("RGB")
        im = ImageOps.fit(im, MASTER, Image.LANCZOS, centering=(0.5, 0.5))
        masters.append(im)
    return masters


def ken_burns(master, u, zoom_in):
    s0, s1 = (1.00, 1.068) if zoom_in else (1.068, 1.00)
    s = s0 + (s1 - s0) * smooth(min(max(u, 0.0), 1.0))
    cw, ch = W / s, H / s
    cx, cy = MASTER[0] / 2, MASTER[1] / 2
    box = (cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2)
    return master.resize((W, H), Image.LANCZOS, box=box)


def scene_index(t):
    idx = 0
    for i, s in enumerate(STARTS):
        if t >= s - 1e-9:
            idx = i
    return idx


# ---------- bubbles ----------
def text_size(font, s):
    b = font.getbbox(s)
    return b[2] - b[0], b[3] - b[1]


def draw_bubble(base_rgba, spec):
    pad_x, pad_y = 46, 34
    fonts = {}
    line_dims = []
    for text, size in spec["lines"]:
        f = fonts.get(size) or ImageFont.truetype(F_BUBBLE, size)
        fonts[size] = f
        w, h = text_size(f, text)
        line_dims.append((text, f, w, h))
    bw = max(d[2] for d in line_dims) + 2 * pad_x
    bh = sum(d[3] for d in line_dims) + 2 * pad_y + 8 * (len(line_dims) - 1)
    cx, cy = spec["center"]
    tx, ty = spec["tail"]
    x0, y0 = int(cx - bw / 2), int(cy - bh / 2)
    x1, y1 = int(cx + bw / 2), int(cy + bh / 2)

    layer = Image.new("RGBA", base_rgba.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    r = min(70, bh // 2)

    # tail triangle: from bubble EDGE outward toward target direction
    ang = math.atan2(ty - cy, tx - cx)
    dx, dy = math.cos(ang), math.sin(ang)
    # ray/rect edge intersection (rect half-extents minus inset)
    hx, hy = bw / 2 - 14, bh / 2 - 10
    t_edge = min(hx / max(1e-6, abs(dx)), hy / max(1e-6, abs(dy)))
    bx, by = cx + t_edge * dx, cy + t_edge * dy
    tail_len = 58
    p3 = (bx + tail_len * dx, by + tail_len * dy)
    perp = ang + math.pi / 2
    half = 26
    p1 = (bx + half * math.cos(perp), by + half * math.sin(perp))
    p2 = (bx - half * math.cos(perp), by - half * math.sin(perp))

    # shadow
    sh = Image.new("RGBA", base_rgba.size, (0, 0, 0, 0))
    ds = ImageDraw.Draw(sh)
    ds.rounded_rectangle([x0 + 5, y0 + 8, x1 + 5, y1 + 8], radius=r, fill=(80, 60, 30, 70))
    ds.polygon([(p1[0] + 5, p1[1] + 8), (p2[0] + 5, p2[1] + 8), (p3[0] + 5, p3[1] + 8)], fill=(80, 60, 30, 70))
    base_rgba.alpha_composite(sh.filter(ImageFilter.GaussianBlur(4)))

    # black outline shapes
    d.rounded_rectangle([x0, y0, x1, y1], radius=r, fill=(25, 18, 12, 255))
    d.polygon([p1, p2, p3], fill=(25, 18, 12, 255))
    # white inset shapes
    ins = 7
    d.rounded_rectangle([x0 + ins, y0 + ins, x1 - ins, y1 - ins], radius=max(4, r - ins), fill=(255, 255, 255, 255))
    def shrink(p, c, k):
        return (c[0] + (p[0] - c[0]) * k, c[1] + (p[1] - c[1]) * k)
    cen = ((p1[0] + p2[0] + p3[0]) / 3, (p1[1] + p2[1] + p3[1]) / 3)
    d.polygon([shrink(p1, cen, 0.86), shrink(p2, cen, 0.86), shrink(p3, cen, 0.94)], fill=(255, 255, 255, 255))

    # text
    yy = y0 + pad_y
    for text, f, tw, th in line_dims:
        d.text((cx - tw / 2, yy), text, font=f, fill=(25, 18, 12, 255))
        yy += th + 8
    base_rgba.alpha_composite(layer)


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


def leaf_sprite(size=76, color=(230, 120, 40)):
    s = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(s)
    # simple oval leaf with pointed tip + stem
    d.ellipse([size * 0.18, size * 0.10, size * 0.82, size * 0.74], fill=color + (235,))
    d.polygon([(size * 0.5, size * 0.02), (size * 0.30, size * 0.30), (size * 0.70, size * 0.30)], fill=color + (235,))
    d.line([(size * 0.5, size * 0.72), (size * 0.5, size * 0.98)], fill=color + (235,), width=max(2, size // 18))
    return s


class Particles:
    def __init__(self, seed):
        self.rng = np.random.default_rng(seed)

    def hearts(self, t, scene_dur):
        img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        if not hasattr(self, "_hearts"):
            self._hearts = []
            for _ in range(9):
                self._hearts.append(dict(
                    x=self.rng.uniform(30, W - 30), y=self.rng.uniform(200, H - 200),
                    vy=self.rng.uniform(22, 46), sway=self.rng.uniform(14, 30),
                    ph=self.rng.uniform(0, 6.28), sc=self.rng.uniform(0.35, 0.85),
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
            # soften hearts over the character band so they don't sit hard on faces
            sp2 = sp.copy()
            if 540 < y < 1000:
                a = sp2.getchannel("A").point(lambda v: int(v * 0.55))
                sp2.putalpha(a)
            img.alpha_composite(sp2, (int(x), int(y)))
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

    def leaves(self, t, dt_global):
        # v2: flat cream indoor-style background (ref2) — no falling leaves
        return Image.new("RGBA", (W, H), (0, 0, 0, 0))
        if not hasattr(self, "_leaves"):
            self._leaves = []
            cols = [(230, 120, 40), (240, 170, 60), (200, 90, 60), (245, 195, 80)]
            for _ in range(6):
                self._leaves.append(dict(
                    x=self.rng.uniform(20, W - 40), y0=self.rng.uniform(-H, H),
                    vy=self.rng.uniform(40, 80), sway=self.rng.uniform(18, 40),
                    ph=self.rng.uniform(0, 6.28), sc=self.rng.uniform(0.45, 0.8),
                    col=cols[self.rng.integers(0, 4)], rot=self.rng.uniform(0, 360),
                ))
        cache = {}
        for lf in self._leaves:
            y = (lf["y0"] + dt_global * lf["vy"]) % (H + 160) - 80
            x = lf["x"] + math.sin(dt_global * 1.1 + lf["ph"]) * lf["sway"]
            key = lf["col"]
            if key not in cache:
                cache[key] = leaf_sprite(color=lf["col"])
            sp = cache[key].resize((int(64 * lf["sc"]), int(64 * lf["sc"])), Image.LANCZOS)
            sp = sp.rotate(lf["rot"] + dt_global * 28, expand=True)
            if 540 < y < 1010:
                a = sp.getchannel("A").point(lambda v: int(v * 0.45))
                sp.putalpha(a)
            img.alpha_composite(sp, (int(x), int(y)))
        return img


def draw_subtitles(img, idx):
    t0 = STARTS[idx]
    f = ImageFont.truetype(F_SUB, 44)
    txt = PHRASES[idx]
    d = ImageDraw.Draw(img)
    b = d.textbbox((0, 0), txt, font=f, stroke_width=5)
    tw, th = b[2] - b[0], b[3] - b[1]
    x, y = (W - tw) / 2 - b[0], 1146 - b[1]
    d.text((x, y), txt, font=f, fill=(255, 255, 255, 255),
           stroke_width=5, stroke_fill=(43, 32, 24, 255))


def draw_watermark(img):
    f = ImageFont.truetype(F_SUB, 27)
    d = ImageDraw.Draw(img)
    txt = "[Nin]"
    b = d.textbbox((0, 0), txt, font=f, stroke_width=2)
    tw, th = b[2] - b[0], b[3] - b[1]
    x, y = W - 26 - tw - b[0], H - 26 - th - b[1]
    # semi-transparent white with soft dark shadow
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

    # crossfade with previous scene
    if idx > 0:
        b = STARTS[idx]
        if t < b + XF / 2:
            a = (t - (b - XF / 2)) / XF
            a = smooth(min(max(a, 0.0), 1.0))
            prev = idx - 1
            up = (t - STARTS[prev]) / max(1e-6, ENDS[prev] - STARTS[prev])
            f_prev = ken_burns(masters[prev], up, zoom_in=(prev % 2 == 0)).convert("RGBA")
            frame = Image.blend(f_prev, frame, a)

    # particles behind bubbles
    frame.alpha_composite(particles.leaves(t, t))
    if idx >= 4:
        frame.alpha_composite(particles.hearts(t - STARTS[idx], ENDS[idx] - STARTS[idx]))
    if idx <= 3:
        frame.alpha_composite(particles.sparkles(t - STARTS[idx]))

    for spec in BUBBLES[idx]:
        draw_bubble(frame, spec)
    draw_subtitles(frame, idx)
    draw_watermark(frame)

    # global fade-in / fade-out
    g = 1.0
    if t < 0.25:
        g = smooth(t / 0.25)
    if t > DUR - 0.32:
        g = smooth((DUR - t) / 0.32)
    if g < 1.0:
        arr = np.array(frame.convert("RGB")).astype(np.float32) * g
        return Image.fromarray(arr.astype(np.uint8))
    return frame.convert("RGB")


def main():
    import os
    os.makedirs("work/out", exist_ok=True)
    masters = load_masters()
    particles = Particles(7)

    cmd = [
        "python3", "-c", "import imageio_ffmpeg,sys; sys.stdout.write(imageio_ffmpeg.get_ffmpeg_exe())",
    ]
    ff = subprocess.check_output(cmd).decode()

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
        fr = render_frame(t, masters, particles)
        enc.stdin.write(fr.tobytes())
        if i % 60 == 0:
            print(f"frame {i}/{N_FRAMES}")
    enc.stdin.close()
    enc.wait()
    print("done", OUT, "rc", enc.returncode)


if __name__ == "__main__":
    main()
