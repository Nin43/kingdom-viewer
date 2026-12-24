# -*- coding: utf-8 -*-
"""rebrand_deathnote2.py — бейдж Nin с ТРЕКИНГОМ груди (ECC affine) + водяной знак.
Потоковая обработка (без загрузки всех кадров в RAM)."""
import cv2, json, math
import numpy as np
from PIL import Image

SRC = "dropbox/4_5853963037727263888.mp4"
OUT = "work/an/rebrand_raw2.mp4"
cuts = json.load(open("work/an/cuts.json"))["cuts"]
CCTV_SHOTS = {22, 25, 30, 34, 37, 41}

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
badge_cache = {}
def badge_scaled(d):
    d = max(30, int(round(d / 2) * 2))
    if d not in badge_cache:
        badge_cache[d] = badge_src.resize((d, int(d * badge_src.height / badge_src.width)), Image.LANCZOS)
    return badge_cache[d]
WM_D = 150
wm_img = wm_src.resize((WM_D, int(WM_D * wm_src.height / wm_src.width)), Image.LANCZOS)

cap = cv2.VideoCapture(SRC)
fps = cap.get(cv2.CAP_PROP_FPS)
W0 = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
H0 = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
SM = 0.5

def shot_of(t):
    si = 0
    for j in range(len(cuts) - 1):
        if t >= cuts[j]: si = j
    return si

# ---- ПРОХОД 1 (потоком): ECC-варпы mid->кадр для шотов с бейджами ----
ecc_criteria = (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 40, 1e-5)
warps = {}          # shot -> (f0, [(warp, scale), ...])
buf = {}            # shot -> list of small gray (только пока шот идёт)
shot_frames = {}    # shot -> list of frame indices
t = 0.0
fi = 0
print("pass1: ECC tracking", flush=True)
while True:
    ok, fr = cap.read()
    if not ok: break
    si = shot_of(t)
    if si in BADGES:
        g = cv2.cvtColor(cv2.resize(fr, None, fx=SM, fy=SM), cv2.COLOR_BGR2GRAY)
        g = cv2.GaussianBlur(g, (3, 3), 0)
        buf.setdefault(si, []).append(g)
        shot_frames.setdefault(si, []).append(fi)
    t += 1.0 / fps
    fi += 1
N = fi
cap.release()
print("frames:", N, flush=True)

for si in sorted(buf.keys()):
    gl = buf[si]
    fl = shot_frames[si]
    fm = len(gl) // 2
    mid = gl[fm]
    warp = np.eye(2, 3, dtype=np.float32)
    wlist = []
    for k in range(len(gl)):
        cur = gl[k]
        try:
            cc, warp = cv2.findTransformECC(mid, cur, warp.copy(), cv2.MOTION_AFFINE, ecc_criteria)
        except cv2.error:
            warp = wlist[-1][0] if wlist else np.eye(2, 3, dtype=np.float32)
        s = math.sqrt(abs(np.linalg.det(warp[:, :2]))) or 1.0
        wlist.append((warp.copy(), s))
    warps[si] = (fl[0], wlist)
    print("shot", si, "ecc ok,", len(gl), "frames", flush=True)
    buf[si] = None  # освободить

# ---- ПРОХОД 2 (потоком): рендер с трекингом ----
def paste(frame_bgr, pil_img, cx, cy, alpha=1.0):
    h, w = pil_img.height, pil_img.width
    x0, y0 = int(cx - w / 2), int(cy - h / 2)
    x1, y1 = x0 + w, y0 + h
    if x1 <= 0 or y1 <= 0 or x0 >= W0 or y0 >= H0: return
    fx0, fy0 = max(0, x0), max(0, y0)
    fx1, fy1 = min(W0, x1), min(H0, y1)
    crop = np.array(pil_img)[fy0 - y0:fy1 - y0, fx0 - x0:fx1 - x0]
    a = (crop[..., 3:4].astype(np.float32) / 255.0) * alpha
    roi = frame_bgr[fy0:fy1, fx0:fx1].astype(np.float32)
    rgb = crop[..., :3][:, :, ::-1].astype(np.float32)
    frame_bgr[fy0:fy1, fx0:fx1] = (roi * (1 - a) + rgb * a).astype(np.uint8)

writer = cv2.VideoWriter(OUT, cv2.VideoWriter_fourcc(*"mp4v"), fps, (W0, H0))
cap = cv2.VideoCapture(SRC)
t = 0.0
last_pos = {}
for fi in range(N):
    ok, fr = cap.read()
    if not ok: break
    si = shot_of(t)
    if si in BADGES and si in warps:
        f0, wlist = warps[si]
        idx = fi - f0
        if 0 <= idx < len(wlist):
            warp, s = wlist[idx]
        else:
            warp, s = np.eye(2, 3, dtype=np.float32), 1.0
        sh_t0, sh_t1 = cuts[si], cuts[si + 1]
        fade = max(0.0, min(1.0, (t - sh_t0) / 0.18, (sh_t1 - t) / 0.18))
        for bi, (bx, by, bd) in enumerate(BADGES[si]):
            p = np.array([bx * SM, by * SM, 1.0])
            q = warp @ p
            nx, ny = q[0] / SM, q[1] / SM
            key = (si, bi)
            if key in last_pos:
                px, py = last_pos[key]
                if abs(nx - px) < 60 and abs(ny - py) < 60:
                    nx, ny = px * 0.35 + nx * 0.65, py * 0.35 + ny * 0.65
                else:
                    nx, ny = px, py
            last_pos[key] = (nx, ny)
            paste(fr, badge_scaled(bd * s), nx, ny, fade)
    if si in CCTV_SHOTS:
        paste(fr, wm_img, W0 - WM_D / 2 - 24, H0 - 120, 0.55)
    else:
        paste(fr, wm_img, W0 - WM_D / 2 - 24, 88, 0.55)
    writer.write(fr)
    t += 1.0 / fps
    if fi % 1000 == 0:
        print("frame", fi, flush=True)
cap.release()
writer.release()
print("done", N)
