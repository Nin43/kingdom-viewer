# -*- coding: utf-8 -*-
"""vo_cut.py — нарезка пользовательской озвучки «300 000 ЛЕТ» на 48 блоков.
Сегменты речи сопоставляются блокам через DP: ожидаемая длительность ~ длина текста."""
import subprocess, re, os
import numpy as np
from imageio_ffmpeg import get_ffmpeg_exe

FF = get_ffmpeg_exe()
SR = 44100
SRC = "dropbox/FskIFD3CSsxO7AU5wdjmDst8Zr6JhPMCgeSEKMJXc9U.mp3"

def dec(path):
    out = subprocess.run([FF, "-i", path, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                         capture_output=True).stdout
    return np.frombuffer(out, np.float32).copy()

# 1. тексты 48 блоков
raw = open("work/memory/hist_record_text.txt", encoding="utf-8").read()
blocks = re.findall(r"^(\d+)\.\s+(.+?)\s*$", raw, re.M)
assert len(blocks) == 48, len(blocks)
def letters(t):
    return len(re.findall(r"[A-Za-zА-Яа-яЁё]", t))
chars = [letters(t) for _, t in blocks]

# 2. калибровка скорости речи по TTS (30 файлов)
tts_files = sorted(f for f in os.listdir("work/tts_hist") if f.endswith(".mp3"))
rates = []
for f in tts_files:
    key = f[:-4]  # p01 / n01 ...
    # текст блока: pNN и nNN именованы по исходным id — берём из hist_plan.md
    pass
# проще: скорость = буквы/сек из ocr-файла TTS нет — используем эмпирику 15.5 буквы/с
RATE = 15.5
exp_dur = [c / RATE for c in chars]

# 3. сегментация
x = dec(SRC)
win = SR // 20
n = len(x) // win
rms = np.sqrt((x[:n*win].reshape(n, win)**2).mean(1))
thr = max(rms.max() * 0.06, 0.008)
voiced = rms > thr
min_gap = int(0.35 * 20)
segs = []
i = 0
while i < n:
    if voiced[i]:
        j = i
        while j < n and (voiced[j] or (j + min_gap < n and voiced[j:j+min_gap].any())):
            j += 1
        segs.append([i/20.0, j/20.0])
        i = j
    else:
        i += 1
# хвостовой артефакт
if segs and segs[-1][1] - segs[-1][0] < 0.15:
    segs.pop()
NS = len(segs)
seg_dur = [b - a for a, b in segs]

# 4. DP: блок b (0..47) берёт подряд segs[i..j]
INF = float("inf")
K = 48
prev = [INF] * (NS + 1)
prev[0] = 0.0
choice = [[None] * (NS + 1) for _ in range(K)]
for b in range(K):
    cur = [INF] * (NS + 1)
    for j in range(1, NS + 1):
        for i in range(j):  # segs[i..j-1]
            if prev[i] == INF:
                continue
            d = sum(seg_dur[i:j])
            cost = prev[i] + abs(d - exp_dur[b]) + 0.25 * (j - i - 1)
            if cost < cur[j]:
                cur[j] = cost
                choice[b][j] = i
    prev = cur
# восстановление
groups = []
j = NS
for b in range(K - 1, -1, -1):
    i = choice[b][j]
    groups.append((i, j))
    j = i
groups.reverse()

# 5. нарезка + нормализация пики
os.makedirs("work/vo_raw", exist_ok=True)
report = []
peak = float(np.abs(x).max())
for b, (i, j) in enumerate(groups):
    t0 = segs[i][0]
    t1 = segs[j - 1][1]
    a, z = int(t0 * SR), int(t1 * SR)
    clip = x[a:z].copy()
    # микро-фейды
    f = int(0.05 * SR)
    if len(clip) > 2 * f:
        clip[:f] *= np.linspace(0, 1, f)
        clip[-f:] *= np.linspace(1, 0, f)
    if peak > 0.95:
        clip *= 0.95 / peak
    import wave
    w = wave.open(f"work/vo_raw/b{b+1:02d}.wav", "wb")
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((clip * 32767).astype(np.int16).tobytes())
    w.close()
    report.append((b + 1, i + 1, j, round(t0, 2), round(t1, 2), round(t1 - t0, 2),
                   round(exp_dur[b], 2), chars[b]))

for r in report:
    print(f"b{r[0]:02d} segs {r[1]}-{r[2]:<3} {r[3]:7.2f}-{r[4]:7.2f} = {r[5]:5.2f}s (exp {r[6]:5.2f}) ch={r[7]}")
total = sum(r[5] for r in report)
print("TOTAL", round(total, 1), "s  segs", NS, " blocks", K)
