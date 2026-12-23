# -*- coding: utf-8 -*-
"""render_bonky.py — «Пульт, который останавливал время» 1080x1920@30.
BONKY-формат: кино-3D кадры по 2-3 сек, караоке-субтитры по словам
с цветом настроения (жёлтый/голубой/красный), энд-карта CTA."""
import json, os, math, re, bisect
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 1080, 1920
FPS = 30
T = json.load(open("work/bonky/times.json"))
LEAD, STARTS, DURS, TOTAL = T["lead"], T["starts"], T["durs"], T["total"]
SYNC = T["sync"]
DUR = math.ceil(TOTAL * FPS) / FPS

F_SUB = ImageFont.truetype("work/fonts/RubikBold.ttf", 54)
F_END1 = ImageFont.truetype("work/fonts/RubikBold.ttf", 76)
F_END2 = ImageFont.truetype("work/fonts/RubikBold.ttf", 46)

raw = open("work/memory/bonky_script.txt", encoding="utf-8").read()
blocks = re.findall(r"^(\d+)\.\s+(.+?)\s*$", raw, re.M)
TEXTS = {int(k): t for k, t in blocks}

SCENE = {
    1: ["s02_pickup", "s03_remote_dark"],
    2: ["s03_remote_dark", "s30b_button_glow"],
    3: ["s01_remote"],
    4: ["s04_classroom"],
    5: ["s05_teacher"],
    6: ["s06_football"],
    7: ["s07_bouquets"],
    8: ["s08_mall_frozen", "s08b_mall_wide"],
    9: ["s09_fountain"],
    10: ["s10_steps"],
    11: ["s11_nin_shout", "s11b_nin_back"],
    12: ["s12_oldman", "s12b_two_shot"],
    13: ["s14_broken_remote"],
    14: ["s26_oldman_sad", "s14_broken_remote"],
    15: ["s15_nin_please"],
    16: ["s13_oldman", "s16_ceiling"],
    17: ["s17_nin_lookup"],
    18: ["s16_ceiling", "s18_giant"],
    19: ["s19_nin_horror", "s20_giant_words"],
    20: ["s20_giant_words", "s18_giant"],
    21: ["s19_nin_horror"],
    22: ["s31_oldman_shout", "s12b_two_shot"],
    23: ["s22_nin_name"],
    24: ["s23b_stadium", "s24_sign_blank"],
    25: ["s25_sign_hands"],
    26: ["s26_oldman_sad"],
    27: ["s27_reflection", "s27b_reflection_close"],
    28: ["s28_nin_crouch"],
    29: ["s29_hands_control"],
    30: ["s30_hand_button", "s30b_button_glow"],
    31: ["s31_oldman_shout"],
    32: ["s32_smash", "s33_shatter"],
    33: ["s34_fountain_alive", "s08b_mall_wide"],
    34: ["s35_water_boy"],
    35: ["s36_boy_face"],
    36: ["s37_nin_thirteen"],
    37: ["s38_point_boy"],
    38: ["s39_glass_crack"],
    39: ["s40_pov_down"],
    40: ["s41_finger"],
    41: ["s42_face_final"],
}
YELLOW = (255, 210, 40)
CYAN = (120, 220, 255)
RED = (255, 80, 70)

def mood_color(b):
    if b <= 9: return YELLOW
    if b <= 18: return CYAN
    if b <= 21: return RED
    if b <= 23: return CYAN
    if b <= 26: return YELLOW
    if b <= 30: return CYAN
    if b == 31: return RED
    if b <= 37: return YELLOW
    return RED

MAXSHOT = 2.8
XF = 0.28

SHOTS = []
SHOTS.append(dict(b=1, name="s02_pickup", t0=0.0, dur=STARTS[0], idx=0))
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
# энд-карта
end_t0 = STARTS[-1] + DURS[-1] + 0.25
SHOTS.append(dict(b=42, name="s43_endcard", t0=end_t0, dur=max(1.0, TOTAL - end_t0), idx=0))
SHOT_T0 = [s["t0"] for s in SHOTS]
print("shots:", len(SHOTS), "max:", round(max(s["dur"] for s in SHOTS), 2), flush=True)

def cam_for(seed):
    rs = np.random.RandomState(seed * 7 + 3)
    kind = seed % 4
    dx0, dy0 = rs.uniform(-16, 16), rs.uniform(-30, 30)
    dx1, dy1 = rs.uniform(-16, 16), rs.uniform(-30, 30)
    if kind == 0: return (1.0, 1.05, dx0, dy0, dx1, dy1)
    if kind == 1: return (1.05, 1.0, dx0, dy0, dx1, dy1)
    if kind == 2: return (1.0, 1.05, dx0, dy0, -dx0, -dy0)
    return (1.02, 1.02, dx0, dy0, dx1, dy1)

CACHE = {}
def scene(name):
    if name not in CACHE:
        im = Image.open(f"work/bonky/art/{name}.jpg").convert("RGB")
        w, h = im.size
        sc = max(W / w, H / h)
        bg = im.resize((int(w * sc) + 2, int(h * sc) + 2), Image.LANCZOS)
        x = (bg.size[0] - W) // 2; y = (bg.size[1] - H) // 2
        bg = bg.crop((x, y, x + W, y + H)).filter(ImageFilter.GaussianBlur(30))
        bg = bg.point(lambda p: int(p * 0.8))
        sc2 = min(W / w, H / h)  # CONTAIN: кадр целиком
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
    arr = SYNC[str(b)]
    idx = tl / 0.05
    if idx <= 0: p = 0.0
    elif idx >= len(arr) - 1: p = 1.0
    else:
        i0 = int(idx); frac = idx - i0
        p = arr[i0] * (1 - frac) + arr[i0 + 1] * frac
    p = max(0.0, min(1.0, p))
    text = TEXTS[b].upper()
    words = text.split(" ")
    k = min(len(words), max(1, int(math.ceil(p * len(words) - 1e-6))))
    shown = words[:k]
    cur_word = shown[-1] if k < len(words) else None
    font = F_SUB
    lines = wrap(d, " ".join(shown), font, 880)
    while len(lines) > 2 and font.size > 36:
        font = ImageFont.truetype("work/fonts/RubikBold.ttf", font.size - 6)
        lines = wrap(d, " ".join(shown), font, 920)
    col_m = mood_color(b)
    lh = int(font.size * 1.16)
    y0 = int(H * 0.72) - (len(lines) * lh) // 2
    for li, line in enumerate(lines):
        ws = [d.textlength(w_, font=font) for w_ in line]
        total = sum(ws) + 10 * (len(line) - 1)
        cx = (W - total) / 2
        y = y0 + li * lh
        for wi, w_ in enumerate(line):
            col = col_m if w_ == cur_word else (255, 255, 255)
            d.text((cx, y), w_, font=font, fill=col, anchor="lm", stroke_width=6, stroke_fill=(10, 10, 10))
            cx += ws[wi] + 10

os.makedirs("work/bonky/video", exist_ok=True)
import imageio
writer = imageio.get_writer("work/bonky/video/pult_raw.mp4", fps=FPS, codec="libx264",
                            quality=7, macro_block_size=None, ffmpeg_params=["-pix_fmt", "yuv420p", "-preset", "fast"])
NF = int(DUR * FPS)
for fi in range(NF):
    t = fi / FPS
    si = max(0, bisect.bisect_right(SHOT_T0, t) - 1)
    s = SHOTS[si]
    p = (t - s["t0"]) / max(0.05, s["dur"])
    p = max(0.0, min(1.0, p))
    img = shot_img(s, p)
    if si > 0 and t < s["t0"] + XF:
        prev = SHOTS[si - 1]
        img_p = shot_img(prev, 1.0)
        a = max(0.0, min(1.0, (t - s["t0"]) / XF))
        img = Image.blend(img_p, img, a)
    d = ImageDraw.Draw(img)
    b = s["b"]
    if b == 42:
        # энд-карта CTA
        t1 = "ТЫ БЫ НАЖАЛ?"
        t2 = "ПИШИ В КОММЕНТАРИЯХ"
        tw = d.textlength(t1, font=F_END1)
        d.text(((W - tw) / 2, int(H * 0.30)), t1, font=F_END1, fill=YELLOW, stroke_width=8, stroke_fill=(10, 10, 10))
        tw2 = d.textlength(t2, font=F_END2)
        d.text(((W - tw2) / 2, int(H * 0.30) + 110), t2, font=F_END2, fill=(255, 255, 255), stroke_width=7, stroke_fill=(10, 10, 10))
    elif b <= 41:
        draw_subs(d, b, t)
    a = np.asarray(img).astype(np.float32)
    if t < 1.4:
        a *= (t / 1.4)
    if t > DUR - 2.2:
        a *= max(0.0, (DUR - t) / 2.2)
    writer.append_data(a.astype(np.uint8))
    if fi % 1200 == 0:
        print("frame", fi, flush=True)
writer.close()
print("frames", NF)

from imageio_ffmpeg import get_ffmpeg_exe
import subprocess
FF = get_ffmpeg_exe()
subprocess.run([FF, "-y", "-loglevel", "error", "-i", "work/bonky/video/pult_raw.mp4",
                "-i", "work/bonky/audio/audio_bonky.wav", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                "-shortest", "work/bonky/video/pult_final.mp4"], check=True)
print("final ok")
