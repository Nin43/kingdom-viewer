#!/usr/bin/env python3
"""render.py — frame loop: scenes -> subtitles -> vignette/grain -> ffmpeg pipe.
Usage: ../.venv/bin/python render.py            (full render + mux)
       ../.venv/bin/python render.py --preview 3.5,7.5,20   (dump jpgs)
"""
import json
import math
import os
import subprocess
import imageio_ffmpeg
FFBIN = imageio_ffmpeg.get_ffmpeg_exe()
import sys
import numpy as np
from PIL import Image, ImageDraw

from art import SS, W, H, LW, LH, layer, font, vignette, grain, clamp, ease_io
import scenes
from scenes import SCENES, SCENE_FNS, Ctx

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "aura_battle_nin.mp4")
FPS = 30
TOTAL = 37.82

YELLOW = (255, 210, 74, 255)
WHITE = (240, 242, 248, 255)


def load_timings():
    tj = os.path.join(HERE, "timing.json")
    if os.path.exists(tj):
        raw = json.load(open(tj))
        if "phrases" in raw:          # make_audio format -> keyed dict
            return {p["id"]: p for p in raw["phrases"]}
        return raw
    # estimate: proportional by chars inside phrase slot
    ph = json.load(open(os.path.join(HERE, "phrases.json")))["phrases"]
    out = {}
    for i, p in enumerate(ph):
        t0 = p["t0"]
        t1 = ph[i + 1]["t0"] if i + 1 < len(ph) else TOTAL - 0.4
        words = p["text"].split()
        total_chars = sum(len(w) for w in words)
        cur = t0
        ws = []
        for wd in words:
            dur = max(0.16, (t1 - t0) * len(wd) / total_chars * 0.92)
            ws.append({"w": wd, "t0": cur, "t1": min(cur + dur, t1)})
            cur += dur
        out[p["id"]] = {"t0": t0, "t1": t1, "words": ws}
    return out


def draw_subtitle(img, phrase, t):
    words = phrase["words"]
    f = font(int(46 * SS), 800)
    maxw = int(660 * SS)
    space = f.getbbox(" ")[2]
    lines = [[]]
    for wd in words:
        wtext = wd["w"].upper()
        wwidth = f.getbbox(wtext)[2]
        cur = sum(x[2] for x in lines[-1]) + space * len(lines[-1])
        if lines[-1] and cur + wwidth > maxw:
            lines.append([])
        lines[-1].append((wd, wtext, wwidth))
    n = len(lines)
    lh = int(62 * SS)
    y0 = int(1135 * SS) - n * lh
    d = ImageDraw.Draw(img)
    for li, line in enumerate(lines):
        total_w = sum(x[2] for x in line) + space * (len(line) - 1)
        x = (W - total_w) / 2
        y = y0 + li * lh
        for wd, wtext, wwidth in line:
            active = wd["t0"] <= t < wd["t1"] or \
                     (wd is words[-1] and wd["t1"] <= t < phrase["t1"] + 0.05)
            d.text((x, y), wtext, font=f, anchor="lm",
                   fill=YELLOW if active else WHITE,
                   stroke_width=int(7 * SS), stroke_fill=(10, 8, 14, 255))
            x += wwidth + space


def draw_brand(img):
    d = ImageDraw.Draw(img)
    f = font(int(26 * SS), 700)
    txt = "[Nin]"
    tw = d.textlength(txt, font=f)
    x0, y0 = W - tw - int(52 * SS), int(34 * SS)
    d.rounded_rectangle([x0 - int(16 * SS), y0 - int(10 * SS),
                         x0 + tw + int(16 * SS), y0 + int(40 * SS)],
                        radius=int(20 * SS), fill=(10, 10, 18, 140))
    d.text((x0, y0), txt, font=f, fill=(200, 206, 224, 200))


def scene_for(t):
    for name, t0, t1 in SCENES:
        if t0 <= t < t1:
            return name
    return SCENES[-1][0]


def render_frame(ctx, t, timings, brand=True):
    name = scene_for(t)
    img = SCENE_FNS[name](ctx, t)
    if img.size != (W, H):
        img = img.resize((W, H), Image.LANCZOS)
    img = img.convert("RGBA")
    for pid, ph in timings.items():
        if ph["t0"] - 0.05 <= t < ph["t1"] + 0.15:
            draw_subtitle(img, ph, t)
            break
    if brand:
        draw_brand(img)
    out = vignette(img)
    out = grain(out, 5, seed=int(t * 30))
    return out.convert("RGB").resize((LW, LH), Image.LANCZOS)


def main():
    args = sys.argv[1:]
    timings = load_timings()
    ctx = Ctx()
    if args and args[0] == "--preview":
        for ts in args[1].split(","):
            t = float(ts)
            frame = render_frame(ctx, t, timings)
            path = os.path.join(HERE, f"prev_{t}.jpg")
            frame.save(path, quality=88)
            print("saved", path)
        return
    lo, hi = 0.0, TOTAL
    if args and args[0] == "--range":
        lo, hi = float(args[1]), float(args[2])
    n_frames = int(hi * FPS) - int(lo * FPS)
    ff = subprocess.Popen([
        FFBIN,
        "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{LW}x{LH}",
        "-r", str(FPS), "-i", "-",
        "-an", "-c:v", "libx264", "-preset", "medium", "-crf", "18",
        "-pix_fmt", "yuv420p", os.path.join(HERE, "video_only.mp4")],
        stdin=subprocess.PIPE)
    for i in range(n_frames):
        t = lo + i / FPS
        frame = render_frame(ctx, t, timings)
        ff.stdin.write(np.asarray(frame, dtype=np.uint8).tobytes())
        if i % 100 == 0:
            print(f"frame {i}/{n_frames} ({100*i/n_frames:.0f}%)", flush=True)
    ff.stdin.close()
    ff.wait()
    print("video done")
    mix = os.path.join(HERE, "mix.wav")
    if os.path.exists(mix):
        subprocess.run([
            FFBIN,
            "-y", "-i", os.path.join(HERE, "video_only.mp4"), "-i", mix,
            "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-shortest", OUT],
            check=True)
        print("done:", OUT)


if __name__ == "__main__":
    main()
