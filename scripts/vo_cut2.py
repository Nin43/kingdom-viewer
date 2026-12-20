# -*- coding: utf-8 -*-
"""vo_cut2.py — нарезка озвучки: границы блоков пропорциональны длине текста,
со снапом на ближайшие паузы речи (±1.8с), иначе точный срез."""
import subprocess, re, os, wave
import numpy as np
from imageio_ffmpeg import get_ffmpeg_exe

FF = get_ffmpeg_exe()
SR = 44100
SRC = "dropbox/FskIFD3CSsxO7AU5wdjmDst8Zr6JhPMCgeSEKMJXc9U.mp3"

out = subprocess.run([FF, "-i", SRC, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                     capture_output=True).stdout
x = np.frombuffer(out, np.float32).copy()
N = len(x)

raw = open("work/memory/hist_record_text.txt", encoding="utf-8").read()
blocks = re.findall(r"^(\d+)\.\s+(.+?)\s*$", raw, re.M)
assert len(blocks) == 48, len(blocks)
chars = np.array([len(re.findall(r"[A-Za-zА-Яа-яЁё]", t)) for _, t in blocks], float)
cum = np.concatenate([[0], np.cumsum(chars)])
total_c = cum[-1]

# маска речи (окно 20мс) → сквозное "говорёное" время
win = SR // 20
n = N // win
rms = np.sqrt((x[:n*win].reshape(n, win)**2).mean(1))
thr = max(rms.max() * 0.05, 0.006)
voiced = rms > thr
# сглаживание
k = 3
vs = np.convolve(voiced.astype(float), np.ones(k)/k, mode="same") > 0.4
vcum = np.concatenate([[0], np.cumsum(vs)]) / 20.0   # говорёное время к каждому окну
vtotal = vcum[-1]

# паузы: середины интервалов тишины >= 0.22с между речью
gaps = []
i = 0
while i < n:
    if not vs[i]:
        j = i
        while j < n and not vs[j]:
            j += 1
        if j - i >= int(0.22 * 20) and i > 0 and j < n:
            gaps.append(((i + j) / 2) / 20.0)
        i = j
    else:
        i += 1

def vtime_to_wall(t):
    idx = int(np.searchsorted(vcum, t))
    return min(idx / 20.0, N / SR)

t_start = vtime_to_wall(0.0)
t_end = vtime_to_wall(vtotal)
bounds_wall = [t_start]
used = set()
for k in range(1, 48):
    tgt = vtime_to_wall(vtotal * cum[k] / total_c)
    best, best_d = None, 1.8
    for gi, g in enumerate(gaps):
        if gi in used:
            continue
        d = abs(g - tgt)
        if d < best_d:
            best, best_d = gi, d
    if best is not None:
        used.add(best)
        b = gaps[best]
    else:
        b = tgt
    bounds_wall.append(b)
bounds_wall.append(t_end)
# монотонность + минимальная длина блока 1.2с
for k in range(1, 49):
    if bounds_wall[k] < bounds_wall[k-1] + 1.2:
        bounds_wall[k] = bounds_wall[k-1] + 1.2

os.makedirs("work/vo_raw", exist_ok=True)
peak = float(np.abs(x).max())
gain = 0.95 / peak if peak > 0.95 else 1.0
rep = []
for b in range(48):
    a, z = int(bounds_wall[b] * SR), int(bounds_wall[b+1] * SR)
    clip = x[a:z].copy() * gain
    f = int(0.04 * SR)
    if len(clip) > 2 * f:
        clip[:f] *= np.linspace(0, 1, f)
        clip[-f:] *= np.linspace(1, 0, f)
    w = wave.open(f"work/vo_raw/b{b+1:02d}.wav", "wb")
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((clip * 32767).astype(np.int16).tobytes())
    w.close()
    d = bounds_wall[b+1] - bounds_wall[b]
    r = d / (chars[b] / 15.5) if chars[b] else 1
    rep.append((b + 1, round(bounds_wall[b], 2), round(bounds_wall[b+1], 2), round(d, 2), int(chars[b]), round(r, 2)))
for r in rep:
    flag = " <<<" if (r[5] < 0.55 or r[5] > 1.9) else ""
    print(f"b{r[0]:02d}  {r[1]:7.2f}-{r[2]:7.2f}  {r[3]:5.2f}s  ch={r[4]:3d}  ratio={r[5]:.2f}{flag}")
print("TOTAL", round(bounds_wall[-1] - bounds_wall[0], 1), "s")
