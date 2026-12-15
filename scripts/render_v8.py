#!/usr/bin/env python3
"""render_v8.py — Python/PIL renderer of the chibi recreation (v8).
Assets: work/assets8/ (code-drawn sprites+bgs). Scene data: work/memory/v8_scenes.json.
Animations: entry punch, bob, blinks, mouth flaps, camera zoom, counter pops/ticks,
burst 8, clock hands, crowd drop, animated endcard. Output work/videos/kingdom_v8.mp4.
"""
import json
import math
import random
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from imageio_ffmpeg import get_ffmpeg_exe

sys.path.insert(0, "scripts")
from chibi8 import mouth_shapes, ell, rr, poly, heart_pts, OUTLINE, WTE, MOUTH_D, TONGUE

FF = get_ffmpeg_exe()
W, H, FPS = 720, 1280, 30
DUR = 45.6
NF = int(DUR * FPS)
A8 = Path("work/assets8")
SC = json.loads(Path("work/memory/v8_scenes.json").read_text())
META = json.loads((A8 / "meta.json").read_text())
SLOTS = SC["slots"]
XC = 0.12

F_SUB = ImageFont.truetype("work/fonts/NunitoExtraBold.ttf", 54)
F_SUB_S = ImageFont.truetype("work/fonts/NunitoExtraBold.ttf", 44)
F_TITLE = ImageFont.truetype("work/fonts/RubikBold.ttf", 34)
F_CVAL = ImageFont.truetype("work/fonts/RubikBold.ttf", 40)
F_GIANT = ImageFont.truetype("work/fonts/NunitoExtraBold.ttf", 330)
F_CTA = ImageFont.truetype("work/fonts/RubikBold.ttf", 46)
F_CARD = ImageFont.truetype("work/fonts/NunitoExtraBold.ttf", 46)
F_W = ImageFont.truetype("work/fonts/RubikBold.ttf", 26)

SPR_CACHE = {}
BG_CACHE = {}
SS = 2  # supersample for HUD drawing


def load_bg(name):
    if name not in BG_CACHE:
        BG_CACHE[name] = Image.open(A8 / f"{name}.jpg").convert("RGB").resize((W, H), Image.LANCZOS)
    return BG_CACHE[name]


def load_spr(name):
    if name not in SPR_CACHE:
        SPR_CACHE[name] = Image.open(A8 / f"spr_{name}.png").convert("RGBA")
    return SPR_CACHE[name]


def pop_scale(t, at, dur=0.24):
    if t < at:
        return 0.0
    p = min(1.0, (t - at) / dur)
    return 1 - (1 - p) ** 3


def draw_counter(frame, cx, cy, val, scale=1.0, wob=0.0):
    if scale <= 0.02:
        return
    dr = ImageDraw.Draw(frame)
    w, h = int(150 * scale), int(66 * scale)
    x0, y0 = cx - w // 2, cy - h // 2 + int(math.sin(wob * 12) * 3 * (wob > 0))
    dr.rounded_rectangle((x0, y0, x0 + w, y0 + h), radius=int(18 * scale),
                         fill=(255, 46, 99), outline=OUTLINE, width=max(2, int(5 * scale)))
    hp = heart_pts(x0 + 30 * scale, cy + (y0 - (cy - h // 2)), 26 * scale)
    dr.polygon(hp, fill=WTE)
    dr.text((x0 + 52 * scale, cy + (y0 - (cy - h // 2))), val, font=F_CVAL, fill=WTE, anchor="lm")


def draw_title(frame):
    dr = ImageDraw.Draw(frame)
    txt = "КТО О ТЕБЕ ДУМАЕТ?"
    bb = dr.textbbox((0, 0), txt, font=F_TITLE)
    w, h = bb[2] - bb[0] + 52, bb[3] - bb[1] + 32
    dr.rounded_rectangle((24, 24, 24 + w, 24 + h), radius=24, fill=WTE, outline=OUTLINE, width=5)
    dr.text((24 + w // 2, 24 + h // 2), txt, font=F_TITLE, fill=OUTLINE, anchor="mm")


def draw_sub(frame, slot, t):
    dr = ImageDraw.Draw(frame)
    words = slot["text"].upper().split()
    n = len(words)
    prog = (t - slot["t0"]) / max(0.2, 0.80 * (slot["t1"] - slot["t0"]))
    k = n if prog >= 1 else max(1, int(prog * n) + 1)
    font = F_SUB if len(slot["text"]) < 26 else F_SUB_S
    col = WTE if slot["who"] == "n" else (255, 214, 63)
    lines, cur = [], []
    for wd in words:
        trial = " ".join(cur + [wd])
        if dr.textbbox((0, 0), trial, font=font)[2] > W - 90 and cur:
            lines.append(cur); cur = [wd]
        else:
            cur.append(wd)
    if cur:
        lines.append(cur)
    y0 = 1000 - (len(lines) - 1) * 62
    idx = 0
    for li, line in enumerate(lines):
        widths = [dr.textbbox((0, 0), w, font=font)[2] for w in line]
        gap = 16
        total = sum(widths) + gap * (len(line) - 1)
        x = (W - total) // 2
        for wi, wd in enumerate(line):
            if idx < k:
                dr.text((x, y0 + li * 62), wd, font=font, fill=col,
                        stroke_width=7, stroke_fill=(26, 16, 30))
            x += widths[wi] + gap
            idx += 1


def paste_sprite(frame, name, x, y, h, dx=0.0, dy=0.0, mirror=False):
    spr = load_spr(name)
    ww = int(spr.width * h / spr.height)
    im = spr.resize((ww, int(h)), Image.LANCZOS)
    if mirror:
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
    px, py = int(x + dx), int(y + dy)
    frame.paste(im, (px, py), im)
    return px, py, ww, int(h), im


def sprite_face(frame, name, px, py, h, t, lips_char=None, blink_t=0.0):
    """mouth flap + blink overlays at sprite face coords."""
    m = META[name]
    k = h / m["h"]
    hx, hy, R = m["hx"] * k, m["hy"] * k, m["R"] * k
    dr = ImageDraw.Draw(frame)
    speaking = lips_char is not None and name.startswith(lips_char)
    if speaking:
        cycle = ["closed", "half", "smile", "half"]
        state = cycle[int(t * 7) % 4]
        mouth_shapes(dr, px + hx, py + hy, R, state)
    if blink_t > 0:
        for sgn in (-1, 1):
            ex = px + hx + sgn * 0.45 * R
            ey = py + (m["eye_y"]) * k
            dr.arc((ex - 0.38 * R, ey - 0.44 * R, ex + 0.38 * R, ey + 0.44 * R),
                   200, 340, fill=OUTLINE, width=max(2, int(0.10 * R)))


def get_lips_char(t):
    for slot in SLOTS:
        if "lips" in slot and slot["t0"] <= t < slot["t1"]:
            return slot["lips"]
    return None


def blink_active(name, t):
    phase = (hash(name) % 100) / 100 * 3.1
    cycle = (t + phase) % 3.4
    return 1.0 if cycle < 0.13 else 0.0


def draw_scene(t, sc):
    frame = load_bg(sc["bg"]).copy()
    fx = sc.get("fx", [])
    p = (t - sc["s"]) / max(0.1, sc["e"] - sc["s"])
    lips = get_lips_char(t)

    if "title" in fx and t < 13.3:
        draw_title(frame)

    if "crowd" in fx:
        dr = ImageDraw.Draw(frame)
        crowd = [("orange_stand_smile", 60), ("lika_stand_neutral", 170), ("nin_stand_neutral", 300),
                 ("silver_stand_smile", 430), ("lika_stand_neutral", 555), ("orange_stand_smile", 660)]
        for i, (spr, cx) in enumerate(crowd):
            bob = math.sin(2 * math.pi * t / 1.2 + i) * 4
            h = 380 + (i % 3) * 22
            paste_sprite(frame, spr, cx - 105, H - h + bob, h)
        if t >= 25.15:
            wob = max(0.0, 1 - (t - 25.15) / 0.8)
            for i, (spr, cx) in enumerate(crowd):
                if i < 5:
                    draw_counter(frame, cx, H - 380 - (i % 3) * 22 - 60, "0", scale=0.85, wob=wob)

    if "clock" in fx:
        dr = ImageDraw.Draw(frame)
        cx, cy, r = 360 * 2, 480 * 2, 118 * 2
        # animated hands over the tower clock (frame is 720p; tower drawn at 2x then downscaled -> coords in 720p)
        cx, cy, r = 360, 480, 118
        q = (t - sc["s"]) / max(0.1, sc["e"] - sc["s"])
        min_ang = q * 2 * math.pi * 1.05  # sweep to 12
        hr_ang = min_ang / 12 + math.pi * 2 * 0.991
        dr.line((cx, cy, cx + math.sin(hr_ang) * r * 0.5, cy - math.cos(hr_ang) * r * 0.5),
                fill=OUTLINE, width=10)
        dr.line((cx, cy, cx + math.sin(min_ang) * r * 0.78, cy - math.cos(min_ang) * r * 0.78),
                fill=(220, 70, 90), width=8)
        dr.ellipse((cx - 11, cy - 11, cx + 11, cy + 11), fill=OUTLINE)

    if "burst8" in fx:
        dr = ImageDraw.Draw(frame)
        cx, cy = 360, 350
        tt = t - sc["s"]
        sc8 = max(1.0, 2.8 - tt * 9)
        for a in range(16):
            ang = a / 16 * 2 * math.pi + tt * 1.6
            r1, r2 = 130, 230 + 30 * math.sin(t * 20)
            dr.line((cx + math.sin(ang) * r1, cy - math.cos(ang) * r1,
                     cx + math.sin(ang) * r2, cy - math.cos(ang) * r2), fill=WTE, width=10)
        dr.text((cx, cy), "8", font=F_GIANT, fill=(255, 232, 107), anchor="mm",
                stroke_width=9, stroke_fill=OUTLINE)

    if "flash" in fx and t - sc["s"] < 0.18:
        a = 0.55 * (1 - (t - sc["s"]) / 0.18)
        ov = Image.new("RGB", (W, H), (255, 255, 255))
        frame = Image.blend(frame, ov, a)

    if "angry_shake" in fx:
        pass  # shake handled via dx below

    if "popcorn" in fx:
        dr = ImageDraw.Draw(frame)
        for bx in (195, 470):
            poly(dr, [(bx - 55, 950), (bx + 55, 950), (bx + 42, 1110), (bx - 42, 1110)],
                 (230, 60, 70), ow=6)
            for i in range(5):
                x = bx - 44 + i * 22
                dr.line((x, 955, x + 6, 1105), fill=WTE, width=10)
            for i in range(6):
                ell(dr, (bx - 48 + i * 18, 915 + (i % 2) * 12, bx - 22 + i * 18, 955 + (i % 2) * 12),
                    (255, 220, 130), ow=4)

    # characters
    shake = 0.0
    if "drop" in fx and 25.0 <= t <= 25.4:
        shake = (1 - (t - 25.0) / 0.4) * 12
    if "angry_shake" in fx:
        shake = 3.5
    rngs = random.Random(int(t * FPS))
    sdx = rngs.uniform(-shake, shake) if shake else 0.0

    for c in sc.get("chars", []):
        if not (c["on"] <= t < c["off"]):
            continue
        bob = math.sin(2 * math.pi * t / 1.15 + c.get("bob", 0)) * 5
        punch = 1.0
        ent = pop_scale(t, c["on"], 0.26)
        dy_extra = (1 - ent) * 40
        px, py, ww, hh, im = paste_sprite(frame, c["spr"], c["x"], c["y"] + bob + dy_extra,
                                          c["h"], dx=sdx)
        sprite_face(frame, c["spr"], px, py, hh, t, lips_char=lips, blink_t=blink_active(c["spr"], t))

    for c in sc.get("counters", []):
        if not (c["on"] <= t < c["off"]):
            continue
        s = pop_scale(t, c["on"])
        draw_counter(frame, c["x"], c["y"], c["val"], scale=s,
                     wob=(t - c["on"]) if c.get("tick") else 0)

    if "hearts" in fx:
        dr = ImageDraw.Draw(frame)
        rng2 = random.Random(42)
        for i in range(10):
            hx = 50 + (i * 71 + rng2.randint(0, 60)) % 620
            speed = 70 + (i * 41) % 100
            hy = H - ((t - sc["s"]) * speed + i * 123) % (H + 140)
            s = 14 + (i * 11) % 24
            dr.polygon(heart_pts(hx, hy, s), fill=(255, 105, 150))

    if "sparkle" in fx:
        dr = ImageDraw.Draw(frame)
        rng3 = random.Random(9)
        for i in range(8):
            sx = rng3.randint(30, 690); sy = rng3.randint(30, 1200)
            ph = (t * 2.2 + i * 0.7) % 2.0
            s = 6 + 10 * abs(math.sin(ph * math.pi / 2))
            dr.polygon([(sx, sy - s), (sx + s * 0.3, sy - s * 0.3), (sx + s, sy),
                        (sx + s * 0.3, sy + s * 0.3), (sx, sy + s), (sx - s * 0.3, sy + s * 0.3),
                        (sx - s, sy), (sx - s * 0.3, sy - s * 0.3)], fill=WTE)

    if "drop" in fx and t >= 25.0:
        fade = max(0.0, 0.5 - (t - 25.0) * 1.8)
        if fade > 0:
            ov = Image.new("RGB", (W, H), (10, 8, 24))
            frame = Image.blend(frame, ov, fade)

    if "endcard" in fx:
        draw_endcard(frame, t)

    for slot in SLOTS:
        if slot["t0"] <= t < slot["t1"]:
            draw_sub(frame, slot, t)
            break
    dr = ImageDraw.Draw(frame)
    dr.text((694, 1250), "[Nin]", font=F_W, fill=(255, 255, 255), anchor="rb")
    return frame


def draw_endcard(frame, t):
    dr = ImageDraw.Draw(frame)

    def card(x, spr_name, letter, l1, l2, c1, c2, at, grad):
        s = pop_scale(t, at, 0.30)
        if s <= 0.02:
            return
        w, h = 288, 560
        w2, h2 = int(w * s), int(h * s)
        x2, y2 = x + (w - w2) // 2, 300 + (h - h2) // 2
        for i in range(h2):
            f = i / max(1, h2)
            col = tuple(int(grad[0][k] + (grad[1][k] - grad[0][k]) * f) for k in range(3))
            dr.line((x2, y2 + i, x2 + w2, y2 + i), fill=col)
        dr.rounded_rectangle((x2, y2, x2 + w2, y2 + h2), radius=30, outline=WTE, width=6)
        if s > 0.8:
            spr = load_spr(spr_name)
            a = np.array(spr)[:, :, 3] > 128
            ys, xs = np.where(a)
            bx0, bx1, by0, by1 = xs.min(), xs.max(), ys.min(), ys.max()
            fw, fh = bx1 - bx0, by1 - by0
            fc = spr.crop((int(bx0 + fw * 0.10), int(by0), int(bx1 - fw * 0.10), int(by0 + fh * 0.62)))
            fc = fc.resize((w - 40, int((w - 40) * fc.height / fc.width)), Image.LANCZOS)
            frame.paste(fc, (x + 20, 400), fc)
            dr.ellipse((x + w // 2 - 46, 262, x + w // 2 + 46, 354), fill=(255, 46, 99),
                       outline=WTE, width=6)
            dr.text((x + w // 2, 308), letter, font=F_CTA, fill=WTE, anchor="mm")
            dr.rectangle((x + 8, 300 + h - 180, x + w - 8, 300 + h - 6), fill=(26, 16, 34))
            dr.text((x + w // 2, 300 + h - 128), l1, font=F_CARD, fill=c1, anchor="mm")
            dr.text((x + w // 2, 300 + h - 58), l2, font=F_CARD, fill=c2, anchor="mm")

    card(52, "lika_closeup_neutral", "А", "ВЕРНУТЬ", "ЛИКУ", WTE, (255, 232, 107), 34.95,
         ((255, 150, 180), (240, 80, 130)))
    card(380, "silver_closeup_smile", "Б", "УЗНАТЬ,", "ЗАЧЕМ ЕЙ ∞", WTE, (255, 232, 107), 35.25,
         ((150, 130, 220), (80, 60, 170)))
    s = pop_scale(t, 35.7, 0.3)
    if s > 0.02:
        pulse = 1 + 0.025 * math.sin(2 * math.pi * 1.4 * t)
        w2 = int(520 * s * pulse)
        x0 = 360 - w2 // 2
        dr.rounded_rectangle((x0, 946, x0 + w2, 946 + 96), radius=48, fill=(255, 210, 63),
                             outline=OUTLINE, width=5)
        if s > 0.7:
            dr.text((360, 994), "ПИШИ: А ИЛИ Б", font=F_CTA, fill=(28, 16, 34), anchor="mm")


def find_scene(t):
    for i, sc in enumerate(SC["scenes"]):
        if sc["s"] <= t < sc["e"] + 1e-6:
            return i
    return len(SC["scenes"]) - 1


def main():
    out = Path("work/videos/kingdom_v8.mp4")
    out.parent.mkdir(exist_ok=True)
    cmd = [FF, "-y", "-hide_banner", "-loglevel", "error",
           "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-i", "work/audio/audio9.wav",
           "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p",
           "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
           "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(out)]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for f in range(NF):
        t = f / FPS
        si = find_scene(t)
        sc = SC["scenes"][si]
        # entry punch: scale 1.06 -> 1.0 over 0.22s
        ent = min(1.0, max(0.0, (t - sc["s"]) / 0.22))
        zoom = 1.0 + 0.05 * (1 - ent) + 0.045 * ((t - sc["s"]) / max(0.1, sc["e"] - sc["s"]))
        frame = draw_scene(t, sc)
        if si > 0 and t - sc["s"] < XC:
            prev = draw_scene(t, SC["scenes"][si - 1])
            a = (t - sc["s"]) / XC
            frame = Image.blend(prev, frame, max(0.0, min(1.0, a)))
        if zoom > 1.001:
            zw, zh = int(W * zoom), int(H * zoom)
            frame = frame.resize((zw, zh), Image.LANCZOS)
            x0, y0 = (zw - W) // 2, (zh - H) // 2
            frame = frame.crop((x0, y0, x0 + W, y0 + H))
        proc.stdin.write(np.asarray(frame, dtype=np.uint8).tobytes())
        if f % 180 == 0:
            print(f"frame {f}/{NF}", flush=True)
    proc.stdin.close()
    proc.wait()
    print("done:", out, out.stat().st_size)


if __name__ == "__main__":
    main()
