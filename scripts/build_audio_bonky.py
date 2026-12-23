# -*- coding: utf-8 -*-
"""build_audio_bonky.py — звук «Пульт, который останавливал время» (41 TTS-реплика).
Микс: VO (RMS .14) + тёмный синт-пэд Am-F-C-G + пульс/сердцебиение + SFX.
Плюс караоке-синк p(t) по энергии речи -> work/bonky/times.json."""
import os, json, wave, subprocess
import numpy as np
from imageio_ffmpeg import get_ffmpeg_exe

FF = get_ffmpeg_exe()
SR = 44100
NB = 41
os.makedirs("work/bonky/wav", exist_ok=True)
os.makedirs("work/bonky/audio", exist_ok=True)

def decode(path, out_wav):
    subprocess.run([FF, "-y", "-loglevel", "error", "-i", path, "-ar", str(SR), "-ac", "1", out_wav], check=True)
    w = wave.open(out_wav); n = w.getnframes()
    x = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float32) / 32768.0
    w.close()
    return x

clips = []
for b in range(1, NB + 1):
    x = decode(f"work/bonky/vo/v{b:02d}.mp3", f"work/bonky/wav/v{b:02d}.wav")
    clips.append(x)
print("clips decoded", len(clips))

LEAD, GAP = 0.8, 0.22
durs = [len(x) / SR for x in clips]
starts, t = [], LEAD
for d in durs:
    starts.append(t)
    t += d + GAP
TOTAL = t - GAP + 2.8
print("total", round(TOTAL, 1))

# ---- караоке-синк (гейт активности -> 'часы речи') ----
def progress(x):
    win = max(1, int(SR * 0.03))
    m = len(x) // win
    if m < 2:
        return [0.0, 1.0]
    rms = np.sqrt((x[: m * win].reshape(m, win) ** 2).mean(1))
    r = np.convolve(rms, np.ones(3) / 3, mode="same")
    floor = np.percentile(r, 10); peak = r.max()
    lo = floor + 0.05 * (peak - floor); hi = floor + 0.20 * (peak - floor)
    g = np.clip((r - lo) / max(1e-9, hi - lo), 0, 1)
    kw = max(1, int(0.25 / 0.03))
    g = np.convolve(g, np.ones(kw) / kw, mode="same")
    cum = np.concatenate([[0.0], np.cumsum(g)])
    tot = cum[-1]
    dur = len(x) / SR
    grid = np.arange(0.0, dur + 0.05, 0.05)
    wt = np.concatenate([[0.0], (np.arange(m) + 1.0) * win / SR])
    if tot <= 1e-9:
        p = np.linspace(0, 1, len(grid))
    else:
        p = np.clip(np.interp(grid, wt, cum / tot), 0, 1); p[-1] = 1.0
    return [round(float(v), 5) for v in p]

sync = {str(b): progress(clips[b - 1]) for b in range(1, NB + 1)}

# ---- микс ----
mix = np.zeros(int(TOTAL * SR) + SR, dtype=np.float32)

def place(x, t0, gain=1.0):
    i0 = int(t0 * SR)
    if i0 >= len(mix):
        return
    n = min(len(x), len(mix) - i0)
    mix[i0:i0 + n] += x[:n] * gain

for b, x in enumerate(clips, 1):
    r = np.sqrt((x ** 2).mean())
    place(x, starts[b - 1], 0.14 / max(r, 1e-6))

# музыка: пэды Am-F-C-G (тёмные, 2-й порядок гармоник), бас-пульс
CH = {"Am": (110.0, 130.81, 164.81), "F": (87.31, 110.0, 130.81),
      "C": (130.81, 164.81, 196.0), "G": (98.0, 123.47, 146.83)}
seq = ["Am", "F", "C", "G"] * (int(TOTAL / 16) + 1)
tcur, ci = 0.0, 0
while tcur < TOTAL:
    name = seq[ci % len(seq)]; ci += 1
    seg = 4.0
    tt = np.arange(int(seg * SR)) / SR
    env = np.minimum(1, tt / 1.2) * np.minimum(1, (seg - tt) / 1.2)
    pad = np.zeros_like(tt)
    for f in CH[name]:
        pad += np.sin(2 * np.pi * f * tt) * 0.32
        pad += np.sin(2 * np.pi * f * 2 * tt) * 0.10
        pad += np.sin(2 * np.pi * f * 3 * tt) * 0.04
    bass = np.sin(2 * np.pi * (CH[name][0] / 2) * tt) * 0.22
    pulse = (np.sin(2 * np.pi * tt * 1.1) > 0.92).astype(np.float32) * np.sin(2 * np.pi * CH[name][0] / 2 * tt) * 0.12
    place((pad + bass + pulse).astype(np.float32) * env, tcur, 0.05)
    tcur += seg

# сердцебиение в хоррор-секциях (b18-21 и b38-41)
def heart(t0, t1):
    tt0 = tcur if False else t0
    y = tt0
    while y < t1:
        for off in (0.0, 0.28):
            n = int(0.22 * SR)
            tt = np.arange(n) / SR
            th = np.sin(2 * np.pi * 55 * tt) * np.exp(-tt * 22) * 0.20
            place(th.astype(np.float32), y + off)
        y += 1.1

heart(starts[17] - 0.4, starts[20] + durs[20])
heart(starts[37] - 0.4, starts[40] + durs[40])

# рисер перед «Посмотри» (b18)
n = int(2.2 * SR)
tt = np.arange(n) / SR
noise = np.random.RandomState(7).randn(n).astype(np.float32)
riser = noise * (tt / 2.2) ** 2 * 0.09
place(riser, starts[17] - 2.2)

# whoosh/удары/SFX
def whoosh(t0, amp=0.12, dur=0.7, seed=3):
    n = int(dur * SR)
    tt = np.arange(n) / SR
    nz = np.random.RandomState(seed).randn(n).astype(np.float32)
    env = np.sin(np.pi * tt / dur) ** 2
    place(nz * env * amp, t0)

def thump(t0, f=80, amp=0.25, dur=0.25):
    n = int(dur * SR)
    tt = np.arange(n) / SR
    place((np.sin(2 * np.pi * f * tt) * np.exp(-tt * 12) * amp).astype(np.float32), t0)

whoosh(starts[17] - 0.5, 0.10, 0.8, 11)     # «Посмотри» -> гигант
whoosh(starts[21] - 0.3, 0.10, 0.7, 12)     # «Не слушай его»
thump(starts[9] + 0.15, 75, 0.22); thump(starts[9] + 0.75, 70, 0.20)  # шаги
whoosh(starts[31], 0.16, 0.5, 13)           # швырнул пульт
thump(starts[31] + 0.25, 60, 0.30, 0.35)    # удар о пол
whoosh(starts[32], 0.14, 1.2, 14)           # фонтан ожил
whoosh(starts[37], 0.12, 0.4, 15)           # хруст стекла
whoosh(starts[40] - 0.4, 0.12, 0.8, 16)     # финальный удар
# тихий звон стекла на конце
n = int(1.2 * SR); tt = np.arange(n) / SR
ring = (np.sin(2 * np.pi * 3200 * tt) + np.sin(2 * np.pi * 5100 * tt)) * np.exp(-tt * 3) * 0.05
place(ring.astype(np.float32), starts[37])

# фейды
mix = mix[: int(TOTAL * SR)]
fade = int(1.2 * SR)
mix[:fade] *= np.linspace(0, 1, fade)
mix[-fade:] *= np.linspace(1, 0, fade)
peak = np.abs(mix).max()
if peak > 0.97:
    mix *= 0.97 / peak

w = wave.open("work/bonky/audio/audio_bonky.wav", "wb")
w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((mix * 32767).astype(np.int16).tobytes())
w.close()
json.dump({"lead": LEAD, "starts": starts, "durs": durs, "total": TOTAL, "sync": sync},
          open("work/bonky/times.json", "w"))
print("audio_bonky.wav", round(TOTAL, 1), "s  RMS", round(float(np.sqrt((mix**2).mean())), 3))
