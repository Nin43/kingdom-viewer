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
    1: "sc_valley", 2: "sc_cliff_close", 3: "sl_skullbrain", 4: "sc_rubilo", 5: "sc_rubilo", 6: "sc_rubilo",
    7: "sc_fire", 8: "sc_fire_close", 9: "sc_blizzard_walk", 10: "sc_snow", 11: "sc_winter_forest", 12: "sl_network",
    13: "sl_network", 14: "sl_invent", 15: "sl_bones", 16: "sc_spear_hunt", 17: "sl_climate", 18: "sc_dawn_valley",
    19: "sc_caravan", 20: "sc_river_cross", 21: "sc_house", 22: "sc_sunset_village", 23: "sc_market", 24: "sc_market_close",
    25: "sc_workshop", 26: "sl_chain", 27: "sc_grain_field", 28: "sc_kiln_close", 29: "sl_food_row", 30: "sl_materials",
    31: "sl_materials", 32: "sc_metal", 33: "sl_tools_progress", 34: "sl_writing", 35: "sl_writing",
    36: "sl_gear", 37: "sl_gear", 38: "sc_cave_entrance", 39: "sc_painting_hand", 40: "sc_caveart", 41: "sc_teaching_close",
    42: "sl_network", 43: "sc_family_close", 44: "sc_forgecity", 45: "sc_city_close", 46: "sc_city_night",
    47: "sc_night_stars", 48: "sc_valley"}
SLIDES = {"sl_skullbrain", "sl_network", "sl_invent", "sl_bones", "sl_climate", "sl_chain",
          "sl_materials", "sl_writing", "sl_gear", "sl_tools_progress", "sl_food_row"}

# камера (z0,z1,cx0,cy0,cx1,cy1) — центр в долях кадра
def cam_for(b):
    rs = np.random.RandomState(b * 7 + 3)
    kind = b % 4
    if b == 1: return (1.0, 1.14, .5, .48, .51, .5)
    if b == 9: return (1.18, 1.02, .46, .55, .5, .5)
    if b in (12, 13, 42): return (1.02, 1.16, .5, .5, .53, .5)
    if b == 33: return (1.16, 1.05, .45, .55, .48, .52)
    if b == 44: return (1.04, 1.18, .58, .5, .68, .44)
    if b == 45: return (1.10, 1.22, .68, .42, .76, .38)
    if b == 46: return (1.20, 1.03, .72, .4, .6, .45)
    if b == 47: return (1.14, 1.0, .53, .5, .5, .49)
    if b == 48: return (1.10, 1.0, .51, .5, .5, .5)
    dx, dy = rs.uniform(-.05, .05), rs.uniform(-.04, .04)
    if kind == 0: return (1.02, 1.17, .5, .5, .5 + dx, .5 + dy)
    if kind == 1: return (1.18, 1.05, .5 + dx, .5 + dy, .5, .5)
    if kind == 2: return (1.05, 1.05, .44, .52, .56, .48)
    return (1.11, 1.15, .5, .47, .5, .52)

CACHE = {}
def scene(name):
    if name not in CACHE:
        im = Image.open(f"work/assets_hist2/{name}.jpg").convert("RGB")
        w, h = im.size
        want = 16 / 9
        if w / h > want:
            nw = int(h * want)
            im = im.crop(((w - nw) // 2, 0, (w - nw) // 2 + nw, h))
        else:
            nh = int(w / want)
            im = im.crop((0, (h - nh) // 2, w, (h - nh) // 2 + nh))
        CACHE[name] = im.resize((2560, 1440), Image.LANCZOS)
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
writer = imageio.get_writer("work/videos/hist_300k_v2.mp4", fps=FPS, codec="libx264",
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
    if b in (1, 48) and t < LEAD + 8:
        ttl = "300 000 ЛЕТ"
        F_TTL = ImageFont.truetype("work/fonts/RubikBold.ttf", 64)
        tw = d.textlength(ttl, font=F_TTL)
        d.rounded_rectangle((W/2 - tw/2 - 36, 92, W/2 + tw/2 + 36, 182), 18,
                            fill=(255, 252, 244), outline=(30, 26, 20), width=5)
        d.text((W/2, 137), ttl, font=F_TTL, fill=(60, 46, 30), anchor="mm")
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
subprocess.run([FF, "-y", "-loglevel", "error", "-i", "work/videos/hist_300k_v2.mp4",
                "-i", "work/audio/audio_hist.wav", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                "-shortest", "work/videos/hist_300k_v2_final.mp4"], check=True)
print("final ok")
