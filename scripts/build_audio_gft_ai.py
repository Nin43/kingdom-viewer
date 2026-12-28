#!/usr/bin/env python3
"""Музыка и эффекты для трейлера (версия из сгенерированных кадров). Без голоса."""
import numpy as np, wave

SR = 44100
DUR = 31.4
N = int(SR * DUR)
t = np.arange(N) / SR
rng = np.random.default_rng(11)
BPM = 112.0
BEAT = 60.0 / BPM


def add(buf, sig, at, gain=1.0):
    i = int(at * SR)
    if i >= len(buf):
        return
    n = min(len(sig), len(buf) - i)
    buf[i:i + n] += sig[:n] * gain


def env_ad(n, a, d, curve=3.0):
    e = np.zeros(n)
    a = max(1, min(int(a * SR), n))
    e[:a] = np.linspace(0, 1, a) ** 0.6
    rest = n - a
    if rest > 0:
        dd = min(max(1, int(d * SR)), rest)
        e[a:a + dd] = np.linspace(1, 0, dd) ** curve
    return e


def tone(f, dur, kind='sine', vib=0.0):
    n = int(dur * SR)
    tt = np.arange(n) / SR
    v = 1 + vib * np.sin(2 * np.pi * 5.0 * tt)
    ph = 2 * np.pi * f * v * tt
    if kind == 'sine':
        return np.sin(ph)
    if kind == 'saw':
        return 2 * ((ph / (2 * np.pi)) % 1) - 1
    if kind == 'tri':
        return 2 * np.abs(2 * ((ph / (2 * np.pi)) % 1) - 1) - 1
    return np.sign(np.sin(ph))


def lp(x, cut):
    X = np.fft.rfft(x)
    fr = np.fft.rfftfreq(len(x), 1 / SR)
    return np.fft.irfft(X / (1 + (fr / cut) ** 4), len(x))


def hp(x, cut):
    X = np.fft.rfft(x)
    fr = np.fft.rfftfreq(len(x), 1 / SR)
    return np.fft.irfft(X * (fr / cut) ** 2 / (1 + (fr / cut) ** 2), len(x))


def kick(dur=0.34, f0=120, f1=45, pow_=1.0):
    n = int(dur * SR)
    tt = np.arange(n) / SR
    f = f1 + (f0 - f1) * np.exp(-tt * 22)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 9) * pow_


def clap(dur=0.2):
    n = int(dur * SR)
    tt = np.arange(n) / SR
    nz = rng.standard_normal(n) * np.exp(-tt * 26)
    return hp(lp(nz, 5200), 900)


def hat(dur=0.05):
    n = int(dur * SR)
    tt = np.arange(n) / SR
    return hp(rng.standard_normal(n) * np.exp(-tt * 90), 6500) * 0.5


def boom(dur=2.0, f=40):
    n = int(dur * SR)
    tt = np.arange(n) / SR
    return np.sin(2 * np.pi * f * tt * (1 + 0.5 * np.exp(-tt * 3))) * np.exp(-tt * 1.9)


def whoosh(dur=0.9):
    n = int(dur * SR)
    tt = np.arange(n) / SR
    nz = rng.standard_normal(n)
    sweep = 300 + 3600 * (tt / dur) ** 2
    w = nz * (0.45 + 0.55 * np.sin(2 * np.pi * np.cumsum(sweep) / SR))
    return w * np.sin(np.pi * tt / dur) ** 2 * 0.5


def riser(dur=2.5):
    n = int(dur * SR)
    tt = np.arange(n) / SR
    nz = rng.standard_normal(n)
    out = np.zeros(n)
    cut = 400 + 7000 * (tt / dur) ** 2.2
    for i in range(0, n, 4096):
        seg = nz[i:i + 4096]
        out[i:i + len(seg)] = hp(seg, cut[i])
    sweep_t = np.sin(2 * np.pi * np.cumsum(180 + 950 * (tt / dur) ** 2) / SR)
    return (out * 0.5 + sweep_t * 0.3) * (tt / dur) ** 1.6


def mbox(f, dur=1.2):
    n = int(dur * SR)
    tt = np.arange(n) / SR
    w = np.sin(2 * np.pi * f * tt) * np.exp(-tt * 4)
    w += 0.32 * np.sin(2 * np.pi * f * 3.01 * tt) * np.exp(-tt * 7)
    w += 0.16 * np.sin(2 * np.pi * f * 5.03 * tt) * np.exp(-tt * 9)
    return w


def pluck(f, dur=0.6):
    n = int(dur * SR)
    tt = np.arange(n) / SR
    w = tone(f, dur, 'saw') * np.exp(-tt * 9)
    return lp(w, 2200)


A1, C2, E2, G2, A2, C3, D3, E3, F3, G3, A3, B3, C4, D4, E4, G4, A4, B4, C5, D5, E5 = (
    55.0, 65.41, 82.41, 98.0, 110.0, 130.81, 146.83, 164.81, 174.61, 196.0,
    220.0, 246.94, 261.63, 293.66, 329.63, 392.0, 440.0, 493.88, 523.25, 587.33, 659.25)

music = np.zeros(N)
sfx = np.zeros(N)

# ---- дрон на всю длину ----
drone = tone(A1, DUR) * 0.36 + tone(E2, DUR) * 0.16 + tone(C2, DUR) * 0.12
drone = lp(drone, 230) * (0.75 + 0.25 * np.sin(2 * np.pi * 0.07 * t)) * np.clip(t / 1.0, 0, 1)
music += drone * 0.5

# ---- сердцебиение в интро ----
for at in [0.6, 1.5, 2.25]:
    add(music, kick(0.3, 92, 40, 0.5), at, 0.5)

# ---- грув 7.4 → 15.6 ----
bar = BEAT * 4
bass_pat = [(0, A1), (0.5, A1), (1.0, A1), (1.5, C2), (2.0, A1), (2.5, G2), (3.0, E2), (3.5, G2)]
k = 7.4
while k < 15.4:
    for off, f in bass_pat:
        s = lp(tone(f, 0.26, 'saw'), 430) * env_ad(int(0.26 * SR), 0.005, 0.25, 2.4)
        add(music, s, k + off * BEAT, 0.30)
    for b in range(4):
        add(music, kick(0.32, 118, 45, 1.0), k + b * BEAT, 0.60 if b % 2 == 0 else 0.46)
        if b in (1, 3):
            add(music, clap(), k + b * BEAT, 0.28)
        add(music, hat(), k + b * BEAT + BEAT / 2, 0.14)
    k += bar

# ---- тема (свист) 11.4 → 15.6 ----
mel = [(11.45, E4, 0.40), (11.85, G4, 0.40), (12.25, A4, 0.60),
       (13.10, G4, 0.40), (13.50, E4, 0.40), (13.90, D4, 0.60),
       (14.70, C4, 0.35), (15.05, D4, 0.35), (15.35, E4, 0.5)]
for at, f, d in mel:
    s = tone(f, d * 1.6, 'sine', 0.008) + 0.2 * tone(f * 2, d * 1.6, 'sine', 0.008)
    s *= np.minimum(1, np.arange(len(s)) / (0.04 * SR)) * np.minimum(1, (len(s) - np.arange(len(s))) / (0.1 * SR))
    add(music, s, at, 0.16)

# ---- 15.6: провал и злой пульс ----
add(sfx, boom(1.6, 38), 15.55, 0.7)
for i, at in enumerate([15.9, 16.6, 17.3, 18.0, 18.7]):
    add(music, lp(tone(A1 * 2, 0.5, 'saw'), 260) * env_ad(int(0.5 * SR), 0.02, 0.45, 2.0), at, 0.34)
    add(sfx, hp(rng.standard_normal(int(0.12 * SR)), 2500) * 0.5, at, 0.22)
add(sfx, whoosh(0.9), 15.4, 0.4)

# ---- 19.4: тиканье дневника ----
for i in range(6):
    n = int(0.05 * SR)
    tick = hp(rng.standard_normal(n), 4000) * np.exp(-np.arange(n) / SR * 120)
    add(sfx, tick, 19.5 + i * 0.36, 0.28)

# ---- монтаж: удары 21.7 / 22.6 / 23.4 + райзер ----
add(sfx, riser(2.4), 21.0, 0.42)
for at in [21.7, 22.6, 23.4]:
    add(sfx, kick(0.42, 150, 48, 0.95), at, 0.62)
    add(sfx, clap(0.3), at, 0.22)

# ---- титр 23.4 ----
add(sfx, boom(2.4, 38), 23.4, 0.95)
pad = lp(tone(A2, 4.2, 'saw') + tone(E3, 4.2, 'saw') + tone(C4, 4.2, 'saw'), 850)
pad *= env_ad(len(pad), 0.3, 2.8, 1.5)
add(music, pad, 23.4, 0.24)
for i, f in enumerate([A4, C5, E5, A4]):
    add(music, mbox(f, 1.2), 23.7 + i * 0.62, 0.09)

# ---- финал 27.6 ----
for i, f in enumerate([A3, C4, E4, A4, G4, E4, C4, A3]):
    add(music, mbox(f, 1.3), 27.8 + i * 0.40, 0.12)
tail = (tone(A1, 3.2) + 0.5 * tone(E2, 3.2)) * env_ad(int(3.2 * SR), 0.2, 2.6, 1.4)
add(music, tail, 28.2, 0.28)

# ---- прочие эффекты ----
add(sfx, whoosh(0.8), 3.2, 0.36)
add(sfx, whoosh(0.8), 7.2, 0.34)
th = lp(rng.standard_normal(int(1.6 * SR)), 280) * np.exp(-np.arange(int(1.6 * SR)) / SR * 2.4)
add(sfx, th, 9.1, 0.5)
add(sfx, th * 0.8, 10.4, 0.42)
for at in [16.95, 17.9, 20.2]:
    g = rng.standard_normal(int(0.15 * SR))
    g = np.repeat(g[:int(0.15 * SR / 24)], 24)[:int(0.15 * SR)]
    add(sfx, hp(g, 2000) * 0.55, at, 0.28)

mix = music + sfx * 0.9

# ---- компрессия и нормализация ----
def rms(x):
    return np.sqrt(np.mean(x ** 2))

g = 10 ** (-14 / 20) / (rms(mix) + 1e-9)
y = np.tanh(mix * g * 1.15) / 1.15
y *= 10 ** (-14 / 20) / (rms(y) + 1e-9)
pk = np.abs(y).max()
if pk > 0.96:
    y *= 0.96 / pk
print(f'RMS {20*np.log10(rms(y)):.1f} dB, peak {np.abs(y).max():.3f}')

st = np.stack([y, np.concatenate([np.zeros(int(0.004 * SR)), y[:-int(0.004 * SR)]]) * 0.98], axis=1)
pcm = (np.clip(st, -1, 1) * 32767).astype(np.int16)
with wave.open('work/gft/mix_ai.wav', 'wb') as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes(pcm.tobytes())
print('work/gft/mix_ai.wav готов')
