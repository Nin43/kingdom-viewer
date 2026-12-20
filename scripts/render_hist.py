# -*- coding: utf-8 -*-
"""render_hist.py — финальный рендер «300 000 ЛЕТ» 1280x720@30."""
import json, os, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H = 1280, 720
FPS = 30
T = json.load(open("work/memory/hist_times.json"))
LEAD, STARTS, DURS, TOTAL = T["lead"], T["starts"], T["durs"], T["total"]
DUR = math.ceil(TOTAL * FPS) / FPS

F_SUB = ImageFont.truetype("work/fonts/RubikBold.ttf", 50)
F_SM = ImageFont.truetype("work/fonts/RubikBold.ttf", 30)

raw = open("work/memory/hist_record_text.txt", encoding="utf-8").read()
import re
blocks = re.findall(r"^(\d+)\.\s+(.+?)\s*$", raw, re.M)
TEXTS = {int(k): t for k, t in blocks}

SCENE = {
    1: "sc_title", 2: "sc_valley", 3: "sl_skullbrain", 4: "sc_rubilo", 5: "sc_rubilo", 6: "sc_rubilo",
    7: "sc_fire", 8: "sc_fire", 9: "sc_blizzard", 10: "sc_family", 11: "sc_family", 12: "sl_network",
    13: "sl_network", 14: "sl_invent", 15: "sc_rubilo", 16: "sc_caveart", 17: "sl_climate", 18: "sl_climate",
    19: "sc_caravan", 20: "sc_caravan", 21: "sc_house", 22: "sc_house", 23: "sc_market", 24: "sc_market",
    25: "sc_market", 26: "sl_chain", 27: "sl_chain", 28: "sc_workshop", 29: "sc_workshop", 30: "sl_materials",
    31: "sl_materials", 32: "sl_materials", 33: "sc_forgecity", 34: "sl_writing", 35: "sl_writing",
    36: "sl_gear", 37: "sl_gear", 38: "sc_cave", 39: "sc_caveart", 40: "sc_caveart", 41: "sc_caveart",
    42: "sl_network", 43: "sc_family", 44: "sc_forgecity", 45: "sc_forgecity", 46: "sc_forgecity",
    47: "sc_valley", 48: "sc_title"}
SLIDES = {"sl_skullbrain", "sl_network", "sl_invent", "sl_climate", "sl_chain", "sl_materials",
          "sl_writing", "sl_gear"}

# камера (z0,z1,cx0,cy0,cx1,cy1) — центр в долях кадра
def cam_for(b):
    rs = np.random.RandomState(b * 7 + 3)
    kind = b % 4
    if b == 1: return (1.0, 1.22, .5, .45, .52, .5)
    if b == 9: return (1.30, 1.02, .45, .55, .5, .5)
    if b in (12, 13, 42): return (1.02, 1.25, .5, .5, .55, .5)   # схема
    if b == 33: return (1.32, 1.12, .38, .58, .42, .55)
    if b == 44: return (1.05, 1.30, .62, .5, .78, .42)
    if b == 45: return (1.12, 1.34, .75, .38, .82, .32)
    if b == 46: return (1.32, 1.02, .78, .35, .6, .42)
    if b == 47: return (1.22, 1.0, .55, .5, .5, .48)
    if b == 48: return (1.12, 1.0, .52, .5, .5, .5)
    if kind == 0: return (1.02, 1.26, .5, .5, .5 + rs.uniform(-.08, .08), .5 + rs.uniform(-.06, .06))
    if kind == 1: return (1.28, 1.06, .5 + rs.uniform(-.1, .1), .5, .5, .5)
    if kind == 2: return (1.06, 1.06, .38 + rs.uniform(0, .1), .55, .62 - rs.uniform(0, .1), .45)
    return (1.18, 1.22, .5, .42, .5, .55)

CACHE = {}
def scene(name):
    if name not in CACHE:
        CACHE[name] = Image.open(f"work/assets_hist/{name}.jpg").convert("RGB")
    return CACHE[name]

def camera(img, z0, z1, cx0, cy0, cx1, cy1, p):
    z = z0 + (z1 - z0) * p
    cx = cx0 + (cx1 - cx0) * p
    cy = cy0 + (cy1 - cy0) * p
    w, h = W / z, H / z
    x = cx * W - w / 2
    y = cy * H - h / 2
    x = max(0, min(W - w, x)); y = max(0, min(H - h, y))
    return img.crop((x, y, x + w, y + h)).resize((W, H), Image.LANCZOS)

def wrap(d, text, font, maxw):
    words = text.split(" ")
    lines, cur = [], []
    for wd in words:
        tr = " ".join(cur + [wd])
        if d.textlength(tr, font=font) > maxw and cur:
            lines.append(cur); cur = [wd]
        else:
            cur.append(wd)
    if cur: lines.append(cur)
    return lines

def draw_subs(d, b, t):
    t0, dur = STARTS[b-1], DURS[b-1]
    p = (t - t0) / max(0.1, dur * 0.86)
    p = max(0.0, min(1.0, p))
    text = TEXTS[b].upper()
    words = text.split(" ")
    k = max(1, int(p * len(words) + 0.999)) if p < 1 else len(words)
    shown = words[:k]
    cur_word = shown[-1] if p < 1 else None
    lines = wrap(d, " ".join(shown), F_SUB, 1150)
    if len(lines) > 4:
        fl = ImageFont.truetype("work/fonts/RubikBold.ttf", 38)
        lines = wrap(d, " ".join(shown), fl, 1180)
        font = fl
    else:
        font = F_SUB
    lh = int(font.size * 1.22)
    y0 = H - 60 - len(lines) * lh
    for li, line in enumerate(lines):
        ws = [d.textlength(w_, font=font) for w_ in line]
        total = sum(ws) + 12 * (len(line) - 1)
        cx = (W - total) / 2
        y = y0 + li * lh
        for wi, w_ in enumerate(line):
            col = (255, 210, 40) if w_ == cur_word else (255, 255, 255)
            d.text((cx, y), w_, font=font, fill=col, anchor="lm", stroke_width=7, stroke_fill=(10, 10, 10))
            cx += ws[wi] + 12

def draw_timer(d, t):
    label = "300 000 ЛЕТ"
    tw = d.textlength(label, font=F_SM)
    x0 = W / 2 - tw / 2 - 26
    d.rounded_rectangle((x0, 18, x0 + tw + 52, 66), 14, fill=(255, 252, 244), outline=(30, 26, 20), width=3)
    d.text((W / 2, 42), label, font=F_SM, fill=(60, 46, 30), anchor="mm")

import imageio
writer = imageio.get_writer("work/videos/hist_300k.mp4", fps=FPS, codec="libx264",
                            quality=7, macro_block_size=None, ffmpeg_params=["-pix_fmt", "yuv420p", "-preset", "fast"])
NF = int(DUR * FPS)
for fi in range(NF):
    t = fi / FPS
    # блок
    b = 1
    for i, st in enumerate(STARTS):
        if t >= st:
            b = i + 1
    if t < STARTS[0]:
        b = 1
    t0, dur = STARTS[b-1], DURS[b-1]
    p = (t - t0) / max(0.05, dur)
    p = max(0.0, min(1.0, p))
    name = SCENE[b]
    z0, z1, cx0, cy0, cx1, cy1 = cam_for(b)
    img = camera(scene(name), z0, z1, cx0, cy0, cx1, cy1, p)
    d = ImageDraw.Draw(img)
    if name not in SLIDES:
        draw_timer(d, t)
    if t >= LEAD - 0.2:
        draw_subs(d, b, t)
    # фейды
    a = np.asarray(img).astype(np.float32)
    if t < 1.6:
        a *= (t / 1.6)
    if t > DUR - 2.6:
        a *= max(0.0, (DUR - t) / 2.6)
    writer.append_data(a.astype(np.uint8))
    if fi % 1500 == 0:
        print("frame", fi, flush=True)
writer.close()
print("video frames", NF)

# муксинг
from imageio_ffmpeg import get_ffmpeg_exe
import subprocess
FF = get_ffmpeg_exe()
subprocess.run([FF, "-y", "-loglevel", "error", "-i", "work/videos/hist_300k.mp4",
                "-i", "work/audio/audio_hist.wav", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                "-shortest", "work/videos/hist_300k_final.mp4"], check=True)
print("final ok")
