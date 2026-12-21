# -*- coding: utf-8 -*-
"""render_hist.py — «300 000 ЛЕТ» v3: 1280x720@30.
Каждый кадр на экране <=3.8 c (120 иллюстраций), иллюстрации целиком
(contain + blur-подложка), мелкие субтитры 33px, живая камера."""
import json, os, math, re, bisect
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 1280, 720
FPS = 30
T = json.load(open("work/memory/hist_times.json"))
LEAD, STARTS, DURS, TOTAL = T["lead"], T["starts"], T["durs"], T["total"]
DUR = math.ceil(TOTAL * FPS) / FPS

F_SUB = ImageFont.truetype("work/fonts/RubikBold.ttf", 33)
F_SM = ImageFont.truetype("work/fonts/RubikBold.ttf", 22)
F_TTL = ImageFont.truetype("work/fonts/RubikBold.ttf", 46)

raw = open("work/memory/hist_record_text.txt", encoding="utf-8").read()
blocks = re.findall(r"^(\d+)\.\s+(.+?)\s*$", raw, re.M)
TEXTS = {int(k): t for k, t in blocks}

# караоке-синк к реальному голосу (энергия речи, паузы стопорят)
SYNC = None
if os.path.exists("work/memory/hist_sync.json"):
    SYNC = json.load(open("work/memory/hist_sync.json"))

SCENE = {
    1: ["sc_valley", "sc_valley2", "sc_mountains"],
    2: ["sc_cliff_close", "sc_cliff_wide", "sc_observer_view", "sc_footprints_trail"],
    3: ["sl_skullbrain", "sc_nin_gesture"],
    4: ["sc_rubilo", "sl_handaxe2"],
    5: ["sl_flakes", "sl_handaxe_palm"],
    6: ["sc_spear_close", "sc_hunters_rest", "sc_nin_walk"],
    7: ["sc_fire", "sc_fire_group", "sc_hearth_stones"],
    8: ["sc_fire_close", "sc_fire_sparks"],
    9: ["sc_blizzard_walk", "sc_blizzard2", "sc_nin_cold"],
    10: ["sc_snow", "sc_snow_footprints"],
    11: ["sc_winter_forest", "sc_glacier", "sc_ice_river"],
    12: ["sl_network", "sc_mammoth_snow"],
    13: ["sl_network", "sc_snow_camp", "sc_cave_fire_wide"],
    14: ["sl_invent", "sc_riverbank"],
    15: ["sl_bones", "sl_skullbrain"],
    16: ["sc_spear_hunt", "sc_mammoth_herd"],
    17: ["sl_climate", "sc_hills_wide"],
    18: ["sc_dawn_valley", "sc_dawn_river"],
    19: ["sc_caravan", "sc_migration_ridge", "sc_sunset_walk"],
    20: ["sc_river_cross", "sc_river_ford2"],
    21: ["sc_house", "sc_hide_tent", "sc_drying_fish"],
    22: ["sc_sunset_village", "sc_path_village", "sc_village_dogs"],
    23: ["sc_market", "sc_market_dusk", "sc_market_children"],
    24: ["sc_market_close", "sc_pottery_stall", "sc_fruit_baskets"],
    25: ["sc_workshop", "sc_potter_hands", "sc_basket_weaving", "sl_pottery_wheel"],
    26: ["sl_chain", "sc_scale_trade"],
    27: ["sc_grain_field", "sc_wheat_close", "sc_sickle_close", "sc_irrigation"],
    28: ["sc_kiln_close", "sc_kiln", "sc_brickyard"],
    29: ["sl_food_row", "sc_granary", "sc_grain_store"],
    30: ["sl_materials", "sc_clay_pots"],
    31: ["sl_materials", "sc_copper_ore"],
    32: ["sc_metal", "sc_early_smelt", "sc_forge_sparks"],
    33: ["sl_tools_progress", "sc_anvil", "sc_bronze_axe"],
    34: ["sl_writing", "sc_clay_tablet", "sc_nin_write"],
    35: ["sc_scribe", "sc_seals", "sc_pictograms"],
    36: ["sl_gear", "sl_wheel", "sl_plow"],
    37: ["sl_gear", "sl_bow", "sl_boat", "sc_nin_forge"],
    38: ["sc_cave_entrance", "sc_torch_cave"],
    39: ["sc_painting_hand", "sc_cave_wall"],
    40: ["sc_caveart", "sc_cave_wall"],
    41: ["sc_teaching_close", "sc_children_play", "sc_nin_observe"],
    42: ["sl_network", "sc_nin_gesture"],
    43: ["sc_family_close", "sc_hut_inside"],
    44: ["sc_forgecity", "sc_city_gate", "sc_nin_market"],
    45: ["sc_city_close", "sc_city_street2"],
    46: ["sc_city_night", "sc_city_rooftops", "sc_city_temple"],
    47: ["sc_night_stars", "sc_starfield2", "sc_moon"],
    48: ["sc_comet", "sc_camp_night", "sc_nin_stars"],
}
SLIDES = {"sl_skullbrain", "sl_network", "sl_invent", "sl_bones", "sl_climate", "sl_chain",
          "sl_materials", "sl_writing", "sl_gear", "sl_tools_progress", "sl_food_row",
          "sl_handaxe2", "sl_flakes", "sl_handaxe_palm"}

MAXSHOT = 3.8  # секунд на один кадр
XF = 0.33      # кроссфейд между кадрами

# ---- таймлайн кадров ----
SHOTS = []
SHOTS.append(dict(b=1, name="sc_valley", t0=0.0, dur=STARTS[0], idx=0))
for bi in range(len(STARTS)):
    b = bi + 1
    t0, dur = STARTS[bi], DURS[bi]
    names = SCENE[b]
    n = max(1, int(math.ceil(dur / MAXSHOT)))
    if n <= len(names):
        picks = [names[min(len(names) - 1, (i * len(names)) // n)] for i in range(n)]
    else:
        picks = [names[i % len(names)] for i in range(n)]
    seg = dur / n
    for i in range(n):
        SHOTS.append(dict(b=b, name=picks[i], t0=t0 + i * seg, dur=seg, idx=i))
SHOT_T0 = [s["t0"] for s in SHOTS]
print("shots:", len(SHOTS), "max seg:", round(max(s["dur"] for s in SHOTS), 2), flush=True)

# ---- камера (z0,z1,dx0,dy0,dx1,dy1), центр в пикселях ----
def cam_for(seed):
    rs = np.random.RandomState(seed * 7 + 3)
    kind = seed % 4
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
        bg = bg.crop((x, y, x + W, y + H)).filter(ImageFilter.GaussianBlur(26))
        bg = bg.point(lambda p: int(p * 0.82))
        sc2 = min(W / w, H / h)  # CONTAIN: вся иллюстрация целиком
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

def shot_img(s, p):
    z0, z1, cx0, cy0, cx1, cy1 = cam_for(s["b"] * 100 + s["idx"])
    return camera(scene(s["name"]), z0, z1, cx0, cy0, cx1, cy1, p)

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
    t0, dur = STARTS[b - 1], DURS[b - 1]
    tl = t - t0
    if SYNC and str(b) in SYNC.get("blocks", {}):
        arr = SYNC["blocks"][str(b)]
        dt = SYNC["dt"]
        idx = tl / dt
        if idx <= 0:
            p = 0.0
        elif idx >= len(arr) - 1:
            p = 1.0
        else:
            i0 = int(idx)
            frac = idx - i0
            p = arr[i0] * (1 - frac) + arr[i0 + 1] * frac
    else:
        p = tl / max(0.1, dur * 0.86)
    p = max(0.0, min(1.0, p))
    text = TEXTS[b].upper()
    words = text.split(" ")
    import math as _m
    k = min(len(words), max(1, int(_m.ceil(p * len(words) - 1e-6))))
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

def draw_timer(d):
    label = "300 000 ЛЕТ"
    tw = d.textlength(label, font=F_SM)
    x0 = W / 2 - tw / 2 - 26
    d.rounded_rectangle((x0, 18, x0 + tw + 52, 66), 14, fill=(255, 252, 244), outline=(30, 26, 20), width=3)
    d.text((W / 2, 42), label, font=F_SM, fill=(60, 46, 30), anchor="mm")

os.makedirs("work/videos", exist_ok=True)
import imageio
writer = imageio.get_writer("work/videos/hist_300k_v3.mp4", fps=FPS, codec="libx264",
                            quality=7, macro_block_size=None, ffmpeg_params=["-pix_fmt", "yuv420p", "-preset", "fast"])
NF = int(DUR * FPS)
for fi in range(NF):
    t = fi / FPS
    si = max(0, bisect.bisect_right(SHOT_T0, t) - 1)
    s = SHOTS[si]
    p = (t - s["t0"]) / max(0.05, s["dur"])
    p = max(0.0, min(1.0, p))
    img = shot_img(s, p)
    # кроссфейд с предыдущим кадром
    if si > 0 and t < s["t0"] + XF:
        prev = SHOTS[si - 1]
        img_p = shot_img(prev, 1.0)
        a = (t - s["t0"]) / XF
        img = Image.blend(img_p, img, max(0.0, min(1.0, a)))
    d = ImageDraw.Draw(img)
    b = s["b"]
    if SCENE[b][0] not in SLIDES and t >= LEAD + 8:
        draw_timer(d)
    if t < LEAD + 8:
        ttl = "300 000 ЛЕТ"
        tw = d.textlength(ttl, font=F_TTL)
        d.rounded_rectangle((W / 2 - tw / 2 - 36, 92, W / 2 + tw / 2 + 36, 182), 18,
                            fill=(255, 252, 244), outline=(30, 26, 20), width=5)
        d.text((W / 2, 137), ttl, font=F_TTL, fill=(60, 46, 30), anchor="mm")
    if t >= STARTS[0] - 0.01:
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

from imageio_ffmpeg import get_ffmpeg_exe
import subprocess
FF = get_ffmpeg_exe()
subprocess.run([FF, "-y", "-loglevel", "error", "-i", "work/videos/hist_300k_v3.mp4",
                "-i", "work/audio/audio_hist.wav", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                "-shortest", "work/videos/hist_300k_v3_final.mp4"], check=True)
print("final ok")
