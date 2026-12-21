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

F_SUB = ImageFont.truetype("work/fonts/RubikBold.ttf", 33)
F_SM = ImageFont.truetype("work/fonts/RubikBold.ttf", 22)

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
    dx0, dy0 = rs.uniform(-14, 14), rs.uniform(-8, 8)
    dx1, dy1 = rs.uniform(-14, 14), rs.uniform(-8, 8)
    if kind == 0: return (1.0, 1.04, dx0, dy0, dx1, dy1)
    if kind == 1: return (1.04, 1.0, dx0, dy0, dx1, dy1)
    if kind == 2: return (1.0, 1.04, dx0, dy0, -dx0, -dy0)
    return (1.02, 1.02, dx0, dy0, dx1, dy1)

CACHE = {}
def scene(name):
    if name not in CACHE:
        im = Image.open(f"work/assets_hist2/{name}.jpg").convert("RGB")
        w, h = im.size
        sc = max(W / w, H / h)
        bg = im.resize((int(w * sc) + 2, int(h * sc) + 2), Image.LANCZOS)
        x = (bg.size[0] - W) // 2; y = (bg.size[1] - H) // 2
        bg = bg.crop((x, y, x + W, y + H)).filter(__import__("PIL.ImageFilter", fromlist=["ImageFilter"]).GaussianBlur(26))
        bg = bg.point(lambda p: int(p * 0.82))
        sc2 = min(W / w, H / h)
        fg = im.resize((max(1, int(w * sc2)), max(1, int(h * sc2))), Image.LANCZOS)
        CACHE[name] = (fg, bg)
    return CACHE[name]

def camera(imgs, z0, z1, dx0, dy0, dx1, dy1, p):
    fg, bg = imgs
    z = z0 + (z1 - z0) * p
    dx = dx0 + (dx1 - dx0) * p
    dy = dy0 + (dy1 - dy0) * p
    canvas = bg.copy()
    fw, fh = int(fg.size[0] * z), int(fg.size[1] * z)
    fgr = fg.resize((fw, fh), Image.LANCZOS)
    canvas.paste(fgr, ((W - fw) // 2 + int(dx), (H - fh) // 2 + int(dy)))
    return canvas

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
    lines = wrap(d, " ".join(shown), F_SUB, 900)
    if len(lines) > 3:
        fl = ImageFont.truetype("work/fonts/RubikBold.ttf", 27)
        lines = wrap(d, " ".join(shown), fl, 980)
        font = fl
    else:
        font = F_SUB
    lh = int(font.size * 1.22)
    y0 = H - 40 - len(lines) * lh
    for li, line in enumerate(lines):
        ws = [d.textlength(w_, font=font) for w_ in line]
        total = sum(ws) + 12 * (len(line) - 1)
        cx = (W - total) / 2
        y = y0 + li * lh
        for wi, w_ in enumerate(line):
            col = (255, 210, 40) if w_ == cur_word else (255, 255, 255)
            d.text((cx, y), w_, font=font, fill=col, anchor="lm", stroke_width=5, stroke_fill=(10, 10, 10))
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
        F_TTL = ImageFont.truetype("work/fonts/RubikBold.ttf", 46)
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
