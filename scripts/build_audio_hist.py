# -*- coding: utf-8 -*-
"""build_audio_hist.py — мастер-аудио «300 000 ЛЕТ»: 48 блоков озвучки + новая тема + SFX."""
import subprocess, wave, os
import numpy as np
from imageio_ffmpeg import get_ffmpeg_exe

FF = get_ffmpeg_exe()
SR = 44100
LEAD = 2.2
TAIL = 3.5
B = 48

def dec(path):
    out = subprocess.run([FF, "-i", path, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                         capture_output=True).stdout
    return np.frombuffer(out, np.float32).copy()

clips = []
for b in range(1, B + 1):
    clips.append(dec(f"work/vo_raw/b{b:02d}.wav"))
durs = [len(c) / SR for c in clips]
TOTAL = LEAD + sum(durs) + TAIL
N = int(TOTAL * SR)
master = np.zeros((N, 2))
t_all = np.arange(N) / SR

def place(sig, t0, gain=1.0, pan=0.0):
    a = int(t0 * SR)
    n = min(len(sig), N - a)
    if n <= 0: return
    l = gain * (1 - max(0, pan)); r = gain * (1 + min(0, pan))
    master[a:a+n, 0] += sig[:n] * l
    master[a:a+n, 1] += sig[:n] * r

def rms(x): return float(np.sqrt(np.mean(x**2)) + 1e-9)

# --- озвучка: RMS-выравнивание (наши правила) ---
starts = []
t = LEAD
for c in clips:
    starts.append(t)
    t += len(c) / SR
TGT = 0.14
for c, st in zip(clips, starts):
    g = min(2.4, max(0.5, TGT / rms(c)))
    s = c * g
    pk = np.abs(s).max()
    if pk > 0.92: s *= 0.92 / pk
    place(s, st)

# --- музыка: новая тема (Am F C G, флейта+пэд) ---
def note(f, dur, kind="sin", amp=0.1, attack=0.02, release=0.3):
    n = int(dur * SR); tt = np.arange(n) / SR
    w = np.sin(2*np.pi*f*tt) if kind == "sin" else (
        2*np.abs(2*(tt*f - np.floor(tt*f+0.5))) - 1 if kind == "tri" else np.sign(np.sin(2*np.pi*f*tt))*0.4)
    env = np.minimum(1, tt/attack) * np.clip((dur - tt)/release, 0, 1)
    return w * env * amp

CH = [(220.0, "Am"), (174.61, "F"), (261.63, "C"), (196.0, "G")]
bar = 4.0
nb = int(TOTAL / bar) + 1
for bi in range(nb):
    t0 = bi * bar
    f, name = CH[bi % 4]
    # пэд (низ+квинта)
    place(note(f, bar + .5, "sin", .075, .6, .8), t0)
    place(note(f * 1.5, bar + .5, "sin", .045, .8, .8), t0)
    place(note(f / 2, bar + .5, "sin", .05, .5, .8), t0)

# флейта-мелодия: простые фразы (Am пентатоника)
MEL = [(440, .55), (523.25, .55), (659.25, .8), (523.25, .55), (440, 1.1),
       (392, .55), (440, .55), (523.25, .8), (392, .55), (329.63, 1.4)]
mel_pos = [0, 16, 32, 48, 64, 80, 96, 112, 128, 144, 160, 176, 192, 208, 224, 240, 256, 272, 288, 304, 320, 336, 352, 368, 384]
for mi, mp in enumerate(mel_pos):
    tt0 = mp * 1.0
    if tt0 > TOTAL - 2: break
    if LEAD - 1 <= tt0 <= LEAD + 1 or True:
        seq = MEL if mi % 2 == 0 else MEL[2:] + MEL[:2]
        cur = tt0
        for f, d in seq:
            if cur + d > TOTAL: break
            vib = note(f, d * .96, "sin", .05, .06, .25)
            tt = np.arange(len(vib)) / SR
            vib = vib * (1 + 0.012 * np.sin(2*np.pi*5.2*tt))
            place(vib, cur, pan=-0.25 if mi % 2 else 0.25)
            cur += d

# мягкий пульс (тихий барабан)
k = 0
while k * 1.0 < TOTAL:
    tk = k * 1.0
    n = int(0.09*SR); tt = np.arange(n)/SR
    amp = 0.055 if tk >= LEAD else 0.03
    place(np.sin(2*np.pi*(85-190*tt)*tt) * np.exp(-tt*38) * amp, tk)
    k += 1

# --- SFX ---
def crackle(at, amp=0.05, dur=0.9, seed=0):
    rs = np.random.RandomState(seed)
    n = int(dur*SR); tt = np.arange(n)/SR
    base = rs.randn(n) * np.exp(-tt*2.2)
    pops = np.zeros(n)
    for _ in range(14):
        p = rs.randint(0, n-200)
        pops[p:p+200] += rs.randn(200) * np.exp(-np.arange(200)/30) * rs.uniform(.4, 1)
    place((base*.5 + pops*.9) * amp, at)

def wind(at, amp=0.035, dur=2.0, seed=1):
    rs = np.random.RandomState(seed)
    n = int(dur*SR); tt = np.arange(n)/SR
    x = rs.randn(n)
    # грубый «ветер»: огибающая + низкочастотный сдвиг через усреднение
    env = np.sin(np.pi*tt/dur)**1.5 * (0.6 + 0.4*np.sin(2*np.pi*0.7*tt))
    x = np.convolve(x, np.ones(90)/90, mode="same")
    place(x * env * amp * 8, at)

def hammer(at, amp=0.12):
    n = int(0.16*SR); tt = np.arange(n)/SR
    place((np.sin(2*np.pi*(1400-2400*tt)*tt) * .6 + np.random.RandomState(int(at*9)).randn(n)*.4) * np.exp(-tt*32) * amp, at)

def whoosh(at, amp=0.05, seed=2):
    rs = np.random.RandomState(seed)
    n = int(0.5*SR); tt = np.arange(n)/SR
    place(rs.randn(n) * np.exp(-((tt-0.18)**2)*70) * amp, at)

# огонь: блоки 7-8, 38 (пещера), 10-11 (семья)
for i, st in enumerate(starts):
    b = i + 1
    if b in (7, 8, 10, 11, 38):
        crackle(st, 0.05, min(durs[i], 3.0), seed=b)
        crackle(st + durs[i]*0.5, 0.04, 1.2, seed=b+50)
# ветер/метель 9
wind(starts[8], 0.045, min(durs[8], 6.0), 11)
wind(starts[8] + 3, 0.035, 4, 12)
# молоты 33 (металл)
for k_ in range(6):
    hammer(starts[32] + 0.4 + k_ * 1.4, 0.10)
# whoosh на переходы глав
for b in (1, 3, 7, 9, 12, 14, 17, 19, 21, 23, 26, 28, 30, 33, 34, 36, 38, 40, 42, 44, 47, 48):
    whoosh(starts[b-1] - 0.15, 0.045, seed=b)

# финал: тихий аккорд
place(note(220, 3.2, "sin", .09, .5, 1.2), TOTAL - 3.2)
place(note(329.63, 3.2, "sin", .06, .7, 1.2), TOTAL - 3.2)

pk = np.abs(master).max()
if pk > 0.94: master *= 0.94 / pk
w = wave.open("work/audio/audio_hist.wav", "wb")
w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((master * 32767).astype(np.int16).tobytes())
w.close()
import json
json.dump({"lead": LEAD, "starts": starts, "durs": durs, "total": TOTAL},
          open("work/memory/hist_times.json", "w"))
print("audio_hist.wav", round(TOTAL, 2), "s")
