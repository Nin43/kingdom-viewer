#!/usr/bin/env python3
"""v7 Python/PIL renderer — twin of the Remotion v7 build.
Shared scene data: work/memory/v7_scenes.json. Assets: work/assets7/, work/assets7/cut7/.
Output: work/videos/kingdom_v7.mp4 (720x1280@30, CRF18 yuv420p BT.709).
"""
import json
import math
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from imageio_ffmpeg import get_ffmpeg_exe

FF = get_ffmpeg_exe()
W, H, FPS = 720, 1280, 30
DUR = 45.6
NF = int(DUR * FPS)
A7 = Path("work/assets7")
CUT = A7 / "cut7"
SC = json.loads(Path("work/memory/v7_scenes.json").read_text())
SLOTS = SC["slots"]

F_SUB = ImageFont.truetype("work/fonts/NunitoExtraBold.ttf", 44)
F_SUB_S = ImageFont.truetype("work/fonts/NunitoExtraBold.ttf", 36)
F_TITLE = ImageFont.truetype("work/fonts/RubikBold.ttf", 30)
F_CVAL = ImageFont.truetype("work/fonts/RubikBold.ttf", 38)
F_BUB = ImageFont.truetype("work/fonts/RubikBold.ttf", 42)
F_GIANT = ImageFont.truetype("work/fonts/NunitoExtraBold.ttf", 300)
F_CTA = ImageFont.truetype("work/fonts/RubikBold.ttf", 44)
F_CARD = ImageFont.truetype("work/fonts/NunitoExtraBold.ttf", 44)
F_W = ImageFont.truetype("work/fonts/RubikBold.ttf", 26)

S_CACHE = {}
BG_CACHE = {}
XC = 0.12


def load_bg(name):
    if name not in BG_CACHE:
        p = A7 / f"{name}.png"
        if not p.exists():
            p = A7 / f"{name}.jpg"
        im = Image.open(p).convert("RGB").resize((W, H), Image.LANCZOS)
        BG_CACHE[name] = im
    return BG_CACHE[name]


def load_spr(name):
    if name not in S_CACHE:
        S_CACHE[name] = Image.open(CUT / f"{name}.png").convert("RGBA")
    return S_CACHE[name]


def rounded_rect(dr, box, r, fill=None, outline=None, width=1):
    dr.rounded_rectangle(box, radius=r, fill=fill, outline=outline, width=width)


def heart(dr, cx, cy, s, fill, outline=None, width=2):
    pts = [(cx, cy + s * 0.32), (cx - s * 0.5, cy - s * 0.12), (cx - s * 0.5, cy - s * 0.34),
           (cx - s * 0.27, cy - s * 0.5), (cx, cy - s * 0.26), (cx + s * 0.27, cy - s * 0.5),
           (cx + s * 0.5, cy - s * 0.34), (cx + s * 0.5, cy - s * 0.12)]
    dr.polygon(pts, fill=fill, outline=outline, width=width)


def draw_counter(frame, cx, cy, val, scale=1.0):
    if scale <= 0.01:
        return
    dr = ImageDraw.Draw(frame)
    w, h = int(128 * scale), int(58 * scale)
    x0, y0 = cx - w // 2, cy - h // 2
    rounded_rect(dr, (x0, y0, x0 + w, y0 + h), int(16 * scale), fill=(255, 46, 99), outline=(20, 10, 14), width=max(2, int(3 * scale)))
    heart(dr, x0 + int(26 * scale), cy, int(26 * scale), (255, 255, 255))
    dr.text((x0 + int(46 * scale), cy), val, font=F_CVAL, fill=(255, 255, 255), anchor="lm")


def draw_title(frame):
    dr = ImageDraw.Draw(frame)
    txt = "КТО О ТЕБЕ ДУМАЕТ?"
    bb = dr.textbbox((0, 0), txt, font=F_TITLE)
    w, h = bb[2] - bb[0] + 44, bb[3] - bb[1] + 26
    rounded_rect(dr, (22, 22, 22 + w, 22 + h), 22, fill=(255, 255, 255), outline=(30, 12, 18), width=3)
    dr.text((22 + w // 2 - bb[0] // 2, 22 + h // 2), txt, font=F_TITLE, fill=(28, 12, 18), anchor="mm")


def draw_watermark(frame):
    dr = ImageDraw.Draw(frame)
    dr.text((694, 1252), "[Nin]", font=F_W, fill=(255, 255, 255, 140), anchor="rb")


def draw_sub(frame, slot, t):
    dr = ImageDraw.Draw(frame)
    words = slot["text"].split()
    n = len(words)
    prog = (t - slot["t0"]) / max(0.2, 0.82 * (slot["t1"] - slot["t0"]))
    k = max(1, min(n, int(prog * n) + (1 if prog < 1 else 0)))
    font = F_SUB if len(slot["text"]) < 30 else F_SUB_S
    # wrap to 2 lines
    lines, cur = [], []
    for wd in words:
        trial = " ".join(cur + [wd])
        if dr.textbbox((0, 0), trial, font=font)[2] > W - 80 and cur:
            lines.append(cur); cur = [wd]
        else:
            cur.append(wd)
    if cur:
        lines.append(cur)
    y0 = 1188 - (len(lines) - 1) * 58
    idx = 0
    for li, line in enumerate(lines):
        widths = [dr.textbbox((0, 0), w, font=font)[2] for w in line]
        gap = 14
        total = sum(widths) + gap * (len(line) - 1)
        x = (W - total) // 2
        for wi, wd in enumerate(line):
            shown = idx < k
            if shown:
                dr.text((x, y0 + li * 58), wd, font=font, fill=(255, 210, 63),
                        stroke_width=5, stroke_fill=(30, 12, 18))
            x += widths[wi] + gap
            idx += 1


def mouth_pos(spr_name, x, y, h):
    spr = load_spr(spr_name)
    a = np.array(spr)[:, :, 3] > 128
    ys, xs = np.where(a)
    if len(ys) == 0:
        return x + h * 0.3, y + h * 0.28
    bx0, bx1, by0, by1 = xs.min(), xs.max(), ys.min(), ys.max()
    fw, fh = bx1 - bx0, by1 - by0
    rel_w = spr.width / h  # px per unit
    mx = x + (bx0 + fw * 0.5) * (h / spr.height)
    frac = {"lika7": 0.124, "nin7": 0.140, "silver7": 0.120, "orange7": 0.130}
    key = next((k for k in frac if spr_name.startswith(k)), "lika7")
    my = y + (by0 + fh * frac[key]) * (h / spr.height)
    return mx, my


def draw_lips(frame, spr_name, x, y, h, t):
    mx, my = mouth_pos(spr_name, x, y, h)
    flap = abs(math.sin(2 * math.pi * 6 * t))
    dr = ImageDraw.Draw(frame)
    mw = h * 0.030
    mh = h * (0.004 + 0.013 * flap)
    dr.ellipse((mx - mw, my - mh, mx + mw, my + mh), fill=(86, 32, 28))


def draw_scene(t, sc):
    frame = load_bg(sc["bg"]).copy()
    # ken burns drift
    dur = sc["e"] - sc["s"]
    p = (t - sc["s"]) / max(0.1, dur)
    dx, dy = math.sin(p * math.pi) * 7, math.cos(p * math.pi * 0.7) * 5
    fx = sc.get("fx", [])
    if "title" in fx and t < 13.3:
        draw_title(frame)
    if "crowd" in fx:
        dr = ImageDraw.Draw(frame)
        for i, (cx, hgt) in enumerate([(60, 300), (175, 340), (300, 310), (430, 345), (555, 315), (655, 290)]):
            col = (24, 20, 40)
            dr.rounded_rectangle((cx - 42 + dx * 0.4, H - hgt + dy * 0.4, cx + 42 + dx * 0.4, H), 30, fill=col)
            dr.ellipse((cx - 30 + dx * 0.4, H - hgt - 52 + dy * 0.4, cx + 30 + dx * 0.4, H - hgt + 8 + dy * 0.4), fill=col)
        if t >= 25.15:
            for cx, hgt in [(60, 300), (175, 340), (300, 310), (430, 345), (555, 315)]:
                draw_counter(frame, cx, H - hgt - 96, "0", scale=0.82)
    if "clock" in fx:
        dr = ImageDraw.Draw(frame)
        cx, cy, r = 360, 470, 190
        dr.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(16, 14, 34), outline=(232, 226, 210), width=8)
        for a in range(12):
            ang = a / 12 * 2 * math.pi
            x1, y1 = cx + math.sin(ang) * (r - 22), cy - math.cos(ang) * (r - 22)
            x2, y2 = cx + math.sin(ang) * (r - 48), cy - math.cos(ang) * (r - 48)
            dr.line((x1, y1, x2, y2), fill=(232, 226, 210), width=7)
        p = (t - sc["s"]) / max(0.1, sc["e"] - sc["s"])
        min_ang = p * 2 * 2 * math.pi  # two sweeps to midnight
        hr_ang = min_ang / 12 + math.pi * 1.98
        dr.line((cx, cy, cx + math.sin(hr_ang) * (r * 0.45), cy - math.cos(hr_ang) * (r * 0.45)), fill=(232, 226, 210), width=14)
        dr.line((cx, cy, cx + math.sin(min_ang) * (r * 0.72), cy - math.cos(min_ang) * (r * 0.72)), fill=(255, 210, 63), width=9)
        dr.ellipse((cx - 14, cy - 14, cx + 14, cy + 14), fill=(255, 210, 63))
    if "burst8" in fx:
        dr = ImageDraw.Draw(frame)
        cx, cy = 360, 420
        for a in range(14):
            ang = a / 14 * 2 * math.pi + (t - sc["s"]) * 1.2
            dr.line((cx + math.sin(ang) * 120, cy - math.cos(ang) * 120,
                     cx + math.sin(ang) * (200 + 26 * math.sin(t * 18)), cy - math.cos(ang) * (200 + 26 * math.sin(t * 18))),
                    fill=(255, 255, 255), width=9)
        pulse = 1 + 0.07 * math.sin((t - sc["s"]) * 22)
        dr.text((cx, cy), "8", font=F_GIANT, fill=(255, 232, 107), anchor="mm",
                stroke_width=8, stroke_fill=(30, 12, 18))
    # chars
    shake = 0
    if "drop" in fx and 25.0 <= t <= 25.35:
        k = (t - 25.0) / 0.35
        shake = (1 - k) * 11
    rngs = np.random.default_rng(int(t * FPS))
    sdx = float(rngs.uniform(-shake, shake)) if shake else 0
    for c in sc.get("chars", []):
        if not (c["on"] <= t < c["off"]):
            continue
        spr = load_spr(c["spr"])
        hh = c["h"]
        ww = int(spr.width * hh / spr.height)
        im = spr.resize((ww, hh), Image.LANCZOS)
        frame.paste(im, (int(c["x"] + dx + sdx), int(c["y"] + dy)), im)
    for c in sc.get("counters", []):
        if not (c["on"] <= t < c["off"]):
            continue
        pop = min(1.0, (t - c["on"]) / 0.22)
        pop = 1 - (1 - pop) ** 3
        draw_counter(frame, int(c["x"] + dx * 0.6), int(c["y"] + dy * 0.6), c["val"], scale=pop)
    if "hearts" in fx:
        dr = ImageDraw.Draw(frame)
        rng2 = np.random.default_rng(42)
        for i in range(9):
            hx = 60 + (i * 79 + rng2.uniform(0, 60)) % 620
            speed = 60 + (i * 37) % 90
            hy = H - ((t - sc["s"]) * speed + i * 130) % (H + 120)
            s = 16 + (i * 13) % 22
            heart(dr, hx, hy, s, (255, 105, 150))
    if "drop" in fx and t >= 25.0:
        fade = max(0.0, 0.42 - (t - 25.0) * 1.6)
        if fade > 0:
            ov = Image.new("RGB", (W, H), (8, 6, 16))
            frame = Image.blend(frame, ov, fade)
    # lips
    for slot in SLOTS:
        if "lips_sprite" in slot and slot["t0"] <= t < slot["t1"]:
            for c in sc.get("chars", []):
                if c["spr"] == slot["lips_sprite"] and c["on"] <= t < c["off"]:
                    spr = load_spr(c["spr"])
                    ww = int(spr.width * c["h"] / spr.height)
                    draw_lips(frame, c["spr"], c["x"] + dx + sdx, c["y"] + dy, c["h"], t)
    # endcard
    if "endcard" in fx:
        dr = ImageDraw.Draw(frame)

        def pop(at):
            p = (t - at) / 0.28
            return max(0.0, min(1.0, p)) ** 0.5 if p > 0 else 0.0

        def card(x, y, w, h, grad1, grad2, letter, spr_name, l1, l2, c1, c2, at):
            s = pop(at)
            if s <= 0:
                return
            w2, h2 = int(w * s), int(h * s)
            x2, y2 = x + (w - w2) // 2, y + (h - h2) // 2
            for i in range(h2):
                f = i / max(1, h2)
                col = tuple(int(grad1[k] + (grad2[k] - grad1[k]) * f) for k in range(3))
                dr.line((x2, y2 + i, x2 + w2, y2 + i), fill=col)
            rounded_rect(dr, (x2, y2, x2 + w2, y2 + h2), 28, outline=(255, 255, 255), width=5)
            if s > 0.85:
                spr = load_spr(spr_name)
                a = np.array(spr)[:, :, 3] > 128
                ys, xs = np.where(a)
                bx0, bx1, by0, by1 = xs.min(), xs.max(), ys.min(), ys.max()
                fw, fh = bx1 - bx0, by1 - by0
                fc = spr.crop((int(bx0 + fw * 0.14), int(by0), int(bx1 - fw * 0.14), int(by0 + fh * 0.52)))
                fc = fc.resize((w - 44, int((w - 44) * fc.height / fc.width)), Image.LANCZOS)
                frame.paste(fc, (x + 22, y + 92), fc)
                rounded_rect(dr, (x - 8 + w // 2 - 44, y - 22, x - 8 + w // 2 + 44, y + 66), 44, fill=(255, 46, 99), outline=(255, 255, 255), width=5)
                dr.text((x + w // 2 - 8, y + 22), letter, font=F_CTA, fill=(255, 255, 255), anchor="mm")
                dr.rectangle((x + 8, y + h - 168, x + w - 8, y + h - 8), fill=(20, 10, 30))
                dr.text((x + w // 2, y + h - 118), l1, font=F_CARD, fill=c1, anchor="mm")
                dr.text((x + w // 2, y + h - 56), l2, font=F_CARD, fill=c2, anchor="mm")

        card(52, 300, 288, 560, (255, 150, 180), (240, 80, 130), "А", "lika7_neutral_cut",
             "ВЕРНУТЬ", "ЛИКУ", (255, 255, 255), (255, 232, 107), 34.95)
        card(380, 300, 288, 560, (150, 130, 220), (80, 60, 170), "Б", "silver7_smile_cut",
             "УЗНАТЬ,", "ЗАЧЕМ ЕЙ ∞", (255, 255, 255), (255, 232, 107), 35.25)
        s = pop(35.7)
        if s > 0:
            w2 = int(520 * s)
            x0 = 360 - w2 // 2
            rounded_rect(dr, (x0, 946, x0 + w2, 946 + 92), 46, fill=(255, 210, 63), outline=(30, 12, 18), width=4)
            if s > 0.8:
                dr.text((360, 992), "ПИШИ: А ИЛИ Б", font=F_CTA, fill=(28, 12, 18), anchor="mm")
    # subs + watermark
    for slot in SLOTS:
        if slot["t0"] <= t < slot["t1"]:
            draw_sub(frame, slot, t)
            break
    draw_watermark(frame)
    return frame


def find_scene(t):
    for i, sc in enumerate(SC["scenes"]):
        if sc["s"] <= t < sc["e"] + 1e-6:
            return i
    return len(SC["scenes"]) - 1


def main():
    out = Path("work/videos/kingdom_v7.mp4")
    out.parent.mkdir(exist_ok=True)
    cmd = [FF, "-y", "-hide_banner", "-loglevel", "error",
           "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-i", "work/audio/audio8.wav",
           "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p",
           "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
           "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(out)]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for f in range(NF):
        t = f / FPS
        si = find_scene(t)
        sc = SC["scenes"][si]
        frame = draw_scene(t, sc)
        if si > 0 and t - sc["s"] < XC:
            prev = draw_scene(t, SC["scenes"][si - 1])
            a = (t - sc["s"]) / XC
            frame = Image.blend(prev, frame, max(0.0, min(1.0, a)))
        proc.stdin.write(np.asarray(frame, dtype=np.uint8).tobytes())
        if f % 150 == 0:
            print(f"frame {f}/{NF}", flush=True)
    proc.stdin.close()
    proc.wait()
    print("done:", out, out.stat().st_size)


if __name__ == "__main__":
    main()
