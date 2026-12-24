# -*- coding: utf-8 -*-
"""rebrand_deathnote.py — бейдж Nin на костюмы + водяной знак Nin.
Сюжет не трогаем (по требованию юзера), чужой брендинг в видео отсутствует.
Таблица: shот -> список (x, y, d) центров бейджа на груди персонажей."""
import cv2, json, math
import numpy as np
from PIL import Image

SRC = "dropbox/4_5853963037727263888.mp4"
OUT = "work/an/rebrand_raw.mp4"
cuts = json.load(open("work/an/cuts.json"))["cuts"]

# шоты с CCTV-таймкодом справа сверху -> водяной знак вниз-право
CCTV_SHOTS = {22, 25, 30, 34, 37, 41}

# бейджи: shot -> [(x, y, diameter)]  (персонажи: герой / L / Лайт)
BADGES = {
    2:  [(425, 800, 95)],
    4:  [(420, 800, 85)],
    7:  [(400, 720, 75)],
    8:  [(640, 1150, 95)],
    10: [(430, 640, 80)],
    11: [(280, 950, 75)],
    12: [(620, 1170, 100)],
    13: [(390, 700, 70)],
    18: [(460, 1150, 110)],
    19: [(240, 1000, 80)],
    20: [(620, 1160, 100)],
    21: [(430, 800, 85)],
    24: [(450, 720, 95)],
    26: [(310, 860, 95)],
    27: [(460, 760, 85)],
    28: [(470, 680, 85)],
    29: [(310, 860, 95)],
    31: [(450, 780, 95)],
    32: [(430, 760, 90)],
    33: [(480, 700, 85)],
    35: [(470, 760, 95)],
    36: [(410, 770, 95)],
    38: [(430, 770, 95)],
    39: [(390, 720, 95)],
    40: [(420, 780, 95)],
    42: [(460, 730, 100)],
    44: [(320, 720, 70), (560, 700, 70)],
    46: [(470, 730, 100)],
    47: [(510, 720, 90)],
    48: [(420, 780, 95)],
    49: [(230, 830, 75)],
    50: [(460, 820, 95)],
    51: [(470, 800, 100)],
    52: [(330, 900, 85)],
}

badge_src = Image.open("work/logo/badge_nin.png").convert("RGBA")
wm_src = Image.open("work/logo/watermark_nin.png").convert("RGBA")

def prep(im, d):
    return im.resize((d, int(d * im.height / im.width)), Image.LANCZOS)

badge_cache = {d: prep(badge_src, d) for entries in BADGES.values() for (_, _, d) in entries}
WM_D = 150
wm_top = prep(wm_src, WM_D)
wm_bot = prep(wm_src, WM_D)

cap = cv2.VideoCapture(SRC)
fps = cap.get(cv2.CAP_PROP_FPS)
W0 = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
H0 = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
writer = cv2.VideoWriter(OUT, cv2.VideoWriter_fourcc(*"mp4v"), fps, (W0, H0))

def paste(frame_bgr, pil_img, cx, cy, alpha=1.0):
    """вставка RGBA с центром (cx,cy) поверх BGR-кадра"""
    h, w = pil_img.shape[:2] if False else (pil_img.height, pil_img.width)
    x0, y0 = int(cx - w / 2), int(cy - h / 2)
    x1, y1 = x0 + w, y0 + h
    if x1 <= 0 or y1 <= 0 or x0 >= W0 or y0 >= H0:
        return
    fx0, fy0 = max(0, x0), max(0, y0)
    fx1, fy1 = min(W0, x1), min(H0, y1)
    crop = np.array(pil_img)[fy0 - y0:fy1 - y0, fx0 - x0:fx1 - x0]
    a = (crop[..., 3:4].astype(np.float32) / 255.0) * alpha
    roi = frame_bgr[fy0:fy1, fx0:fx1].astype(np.float32)
    rgb = crop[..., :3][:, :, ::-1].astype(np.float32)  # RGBA->BGR
    frame_bgr[fy0:fy1, fx0:fx1] = (roi * (1 - a) + rgb * a).astype(np.uint8)

t = 0.0
fi = 0
while True:
    ok, fr = cap.read()
    if not ok:
        break
    # текущий шот
    si = 0
    for j in range(len(cuts) - 1):
        if t >= cuts[j]:
            si = j
    # бейджи с фейдом на границах шота
    if si in BADGES:
        sh_t0, sh_t1 = cuts[si], cuts[si + 1]
        fade = min(1.0, (t - sh_t0) / 0.18, (sh_t1 - t) / 0.18)
        fade = max(0.0, fade)
        for (bx, by, bd) in BADGES[si]:
            paste(fr, badge_cache[bd], bx, by, fade)
    # водяной знак
    if si in CCTV_SHOTS:
        paste(fr, wm_bot, W0 - WM_D / 2 - 24, H0 - 120, 0.55)
    else:
        paste(fr, wm_top, W0 - WM_D / 2 - 24, 88, 0.55)
    writer.write(fr)
    t += 1.0 / fps
    fi += 1
    if fi % 1000 == 0:
        print("frame", fi, flush=True)
cap.release()
writer.release()
print("done", fi, "frames")
