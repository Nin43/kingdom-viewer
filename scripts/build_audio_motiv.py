# -*- coding: utf-8 -*-
"""build_audio_motiv.py — саундтрек «Работа подождёт» (~47с, без диктора).
Тёмный электронный пульс (офис) -> напряжение (марш/против потока) ->
тёплый мажорный резолв (дом, закат) с музыкальным финалом."""
import wave, math
import numpy as np

SR = 44100
SHOT_DURS = [3.0, 3.0, 2.6, 2.8, 2.6, 2.8, 2.6, 3.0, 2.8, 3.0, 2.4, 2.6, 2.6, 2.8, 2.8, 3.4]
STARTS = []
t = 0.0
for d in SHOT_DURS:
    STARTS.append(t)
    t += d
TOTAL = t
print("total", TOTAL)

mix = np.zeros(int(TOTAL * SR) + SR, dtype=np.float32)

def place(x, t0, gain=1.0):
    i0 = int(t0 * SR)
    if i0 >= len(mix) or i0 < 0:
        return
    n = min(len(x), len(mix) - i0)
    mix[i0:i0 + n] += x[:n] * gain

def kick(t0, amp=0.9):
    n = int(0.24 * SR); tt = np.arange(n) / SR
    f = 105 * np.exp(-tt * 26) + 42
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 16) * amp
    place(x.astype(np.float32), t0, 0.5)

def hat(t0, amp=0.10, seed=1):
    n = int(0.06 * SR); tt = np.arange(n) / SR
    x = np.random.RandomState(seed).randn(n) * np.exp(-tt * 90) * amp
    place(x.astype(np.float32), t0)

def snare(t0, amp=0.16, seed=2):
    n = int(0.16 * SR); tt = np.arange(n) / SR
    x = np.random.RandomState(seed).randn(n) * np.exp(-tt * 30) * amp
    x += np.sin(2 * np.pi * 190 * tt) * np.exp(-tt * 28) * amp * 0.5
    place(x.astype(np.float32), t0)

def bass(t0, f, dur=0.22, amp=0.30):
    n = int(dur * SR); tt = np.arange(n) / SR
    x = (np.sin(2 * np.pi * f * tt) + 0.4 * np.sin(2 * np.pi * f * 2 * tt)) * np.exp(-tt * 7) * amp
    place(x.astype(np.float32), t0)

def pluck(t0, f, dur=0.9, amp=0.20):
    n = int(dur * SR); tt = np.arange(n) / SR
    x = (np.sin(2 * np.pi * f * tt) + 0.35 * np.sin(2 * np.pi * f * 2 * tt) + 0.12 * np.sin(2 * np.pi * f * 3 * tt))
    x *= np.exp(-tt * 4.2) * amp
    place(x.astype(np.float32), t0)

def padchord(t0, freqs, dur, amp=0.06):
    n = int(dur * SR); tt = np.arange(n) / SR
    env = np.minimum(1, tt / 0.8) * np.minimum(1, (dur - tt) / 0.8)
    x = np.zeros(n)
    for f in freqs:
        x += np.sin(2 * np.pi * f * tt) * 0.5 + np.sin(2 * np.pi * f * 2 * tt) * 0.15
    place((x * env * amp).astype(np.float32), t0)

A1, C2, D2, E2, F2, G2, A2 = 55.0, 65.41, 73.42, 82.41, 87.31, 98.0, 110.0
E4, D4, C4, G4, A4, F4, C5, E5 = 329.63, 293.66, 261.63, 392.0, 440.0, 349.23, 523.25, 659.26

BEAT = 60 / 112  # тёмный пульс

# секция 1: офис (0 .. 20.4) — тёмный электронный пульс
t1 = STARTS[8]
bt = 0.5
i = 0
while bt < t1:
    kick(bt, 0.85)
    if i % 2 == 1:
        hat(bt + BEAT / 2, 0.07, i)
    bass(bt, A1, 0.20, 0.26)
    if i % 4 == 2:
        bass(bt + BEAT / 2, E2 / 2, 0.16, 0.18)
    # арпеджио Am тихо
    seq = [A4, E4, C4, E4, A4, G4, E4, C4]
    pluck(bt + BEAT / 2, seq[i % 8] / 2, 0.4, 0.05)
    bt += BEAT
    i += 1
padchord(0.0, [A2, 130.81, 164.81], 8.0, 0.05)
padchord(8.0, [87.31, 110.0, 130.81], 6.0, 0.05)
padchord(14.0, [98.0, 123.47, 146.83], 6.4, 0.05)

# секция 2: марш / против потока (20.4 .. 31.8)
t2a, t2b = STARTS[8], STARTS[13]
bt = t2a
i = 0
while bt < t2b:
    kick(bt, 1.0)
    snare(bt + BEAT, 0.15, i)
    hat(bt + BEAT / 2, 0.09, i + 100)
    bass(bt, A1, 0.22, 0.30)
    bass(bt + BEAT / 2, A1 * 1.5, 0.14, 0.20)
    seq = [A4, C5, G4, E4, A4, C5, G4, E5]
    pluck(bt + BEAT / 2, seq[i % 8], 0.35, 0.06)
    bt += BEAT
    i += 1
# рисер в ключевой кадр «против потока» (s10)
n = int(1.6 * SR); tt = np.arange(n) / SR
riser = np.random.RandomState(5).randn(n).astype(np.float32) * (tt / 1.6) ** 2 * 0.12
place(riser, STARTS[9] - 1.6)
kick(STARTS[9], 1.3)
# «переступил линию» — электро- swept
n = int(0.5 * SR); tt = np.arange(n) / SR
zap = np.sin(2 * np.pi * (1800 * np.exp(-tt * 6) + 200) * tt) * np.exp(-tt * 8) * 0.10
place(zap.astype(np.float32), STARTS[10] + 1.0)

# секция 3: тёплый дом (31.8 .. конец) — мажор, мелодия, финал
t3 = STARTS[13]
CH = [(87.31, 130.81, 174.61), (130.81, 164.81, 196.0), (196.0, 246.94, 293.66), (110.0, 164.81, 220.0)]
MELODY = [E4, G4, A4, G4, E4, D4, C4, D4, E4, G4, C5, A4, G4, E4, D4, C4]
ct = t3
ci = 0
while ct < TOTAL - 1.5:
    padchord(ct, CH[ci % 4], 2.4, 0.075)
    ct += 2.2
    ci += 1
mt = t3 + 0.4
for k, f in enumerate(MELODY):
    if mt > TOTAL - 1.2:
        break
    pluck(mt, f, 1.1, 0.16)
    mt += 0.72
# мягкое «домашнее» сердцебиение-тепло
for k in range(6):
    n = int(0.3 * SR); tt = np.arange(n) / SR
    th = np.sin(2 * np.pi * 72 * tt) * np.exp(-tt * 14) * 0.12
    place(th.astype(np.float32), t3 + 0.2 + k * 1.15)
# финальный аккорд C major — музыкальная концовка
pluck(TOTAL - 2.2, C4, 2.4, 0.22)
pluck(TOTAL - 2.2, E4, 2.4, 0.18)
pluck(TOTAL - 2.2, G4, 2.4, 0.18)
pluck(TOTAL - 2.2, C5, 2.4, 0.14)

# фейды и лимит
fade = int(1.0 * SR)
mix[:fade] *= np.linspace(0, 1, fade)
mix[-int(1.6 * SR):] *= np.linspace(1, 0, int(1.6 * SR))
peak = np.abs(mix).max()
mix *= 0.9 / max(peak, 1e-6)
w = wave.open("work/motiv/audio/motiv.wav", "wb")
w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((mix * 32767).astype(np.int16).tobytes())
w.close()
print("motiv.wav", round(TOTAL, 1), "s RMS", round(float(np.sqrt((mix ** 2).mean())), 3))
