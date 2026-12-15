#!/usr/bin/env python3
"""Build v6 audio: code-made music bed (3 moods) + 44 RU VO clips at VAD slots
+ rain noise (47-71s) + electric zap SFX (15.5s). Output work/audio/audio7.wav
stereo 22050 Hz, 82.66s."""
import numpy as np
import soundfile as sf

SR = 22050
DUR = 82.66
N = int(DUR * SR)
t = np.arange(N) / SR

rng = np.random.default_rng(7)

# ---------- music bed ----------
def chord_at(freqs, start, length, amp=0.16, attack=0.25):
    idx0, idx1 = int(start * SR), min(N, int((start + length) * SR))
    if idx0 >= N:
        return
    tt = np.arange(idx1 - idx0) / SR
    env = np.minimum(1.0, tt / attack) * np.minimum(1.0, (length - tt) / 0.5).clip(0)
    seg = np.zeros(idx1 - idx0)
    for f in freqs:
        for k, mul in enumerate([1.0, 2.0, 3.0]):
            seg += np.sin(2 * np.pi * f * mul * tt + rng.uniform(0, 6.28)) * (0.55 / (k + 1))
    bed[idx0:idx1] += seg / len(freqs) * env * amp

def pluck(f, start, length=0.32, amp=0.12):
    idx0, idx1 = int(start * SR), min(N, int((start + length) * SR))
    if idx0 >= N:
        return
    tt = np.arange(idx1 - idx0) / SR
    env = np.exp(-tt * 7)
    mel[idx0:idx1] += np.sin(2 * np.pi * f * tt) * env * amp

def kick(start, amp=0.34):
    idx0, idx1 = int(start * SR), min(N, int((start + 0.14) * SR))
    if idx0 >= N:
        return
    tt = np.arange(idx1 - idx0) / SR
    f = 110 * np.exp(-tt * 26) + 42
    drums[idx0:idx1] += np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 17) * amp

def shaker(start, amp=0.05):
    idx0, idx1 = int(start * SR), min(N, int((start + 0.07) * SR))
    if idx0 >= N:
        return
    tt = np.arange(idx1 - idx0) / SR
    n = rng.standard_normal(idx1 - idx0)
    n = np.diff(n, prepend=0)  # crude highpass
    drums[idx0:idx1] += n * np.exp(-tt * 55) * amp

bed = np.zeros(N)
mel = np.zeros(N)
drums = np.zeros(N)

# Am F C G progression, 4s per chord (84 bpm-ish feel)
prog = [
    (220.0, 261.6, 329.6),   # Am
    (174.6, 220.0, 261.6),   # F
    (261.6, 329.6, 392.0),   # C
    (196.0, 246.9, 293.7),   # G
]
secA_end, secB_end = 47.0, 71.0
ct = 0.0
ci = 0
while ct < DUR - 0.1:
    fr = prog[ci % 4]
    if ct >= secA_end and ct < secB_end:
        fr = tuple(f * 0.94 for f in fr)  # slightly darker in rain section
    chord_at(fr, ct, 4.0, amp=0.15 if ct < secA_end or ct >= secB_end else 0.12)
    ct += 4.0
    ci += 1

# melody: simple pentatonic plucks in A/B sections
scale = [440.0, 493.9, 554.4, 659.3, 740.0, 880.0]
for bar in np.arange(0.5, secA_end, 1.0):
    if rng.random() < 0.75:
        pluck(scale[int(rng.integers(0, len(scale)))], bar, amp=0.075)
for bar in np.arange(secA_end + 0.5, secB_end, 1.3):
    if rng.random() < 0.6:
        pluck(scale[int(rng.integers(0, len(scale)))], bar, length=0.5, amp=0.055)
for bar in np.arange(secB_end + 0.5, DUR - 1, 1.0):
    if rng.random() < 0.7:
        pluck(scale[int(rng.integers(0, len(scale)))], bar, amp=0.06)

# drums: A and C sections (soft in rain)
b = 0.714  # ~84 bpm
for ts in np.arange(0.5, DUR - 0.3, b):
    in_rain = secA_end <= ts < secB_end
    if not in_rain:
        kick(ts, amp=0.30 if ts < secA_end else 0.22)
    if ts % (b * 2) < 0.01 or in_rain:
        shaker(ts + b / 2, amp=0.045)

music = bed + mel + drums

# ---------- SFX ----------
# zap at 15.5s
z0 = int(15.45 * SR)
zl = int(0.75 * SR)
tt = np.arange(zl) / SR
zap = rng.standard_normal(zl) * np.exp(-tt * 9) * 0.30
zap += np.sin(2 * np.pi * (1700 * np.exp(-tt * 8) + 240) * tt) * np.exp(-tt * 6) * 0.22
music[z0:z0 + zl] += zap

# rain noise 46.5-71.5 (soft lowpassed noise)
r0, r1 = int(46.5 * SR), int(71.5 * SR)
noise = rng.standard_normal(r1 - r0)
k = 25
noise = np.convolve(noise, np.ones(k) / k, mode="same")  # lowpass-ish
ramp = np.minimum(1.0, np.arange(r1 - r0) / (1.2 * SR))
ramp *= np.minimum(1.0, (r1 - r0 - np.arange(r1 - r0)) / (1.2 * SR))
music[r0:r1] += noise * 0.055 * ramp

music = music / (np.abs(music).max() + 1e-9) * 0.22

# ---------- VO mix ----------
vo = np.zeros(N)
slots = [0.06,4.76,6.54,7.90,9.20,11.58,13.80,16.74,21.64,22.72,24.38,27.00,
         30.06,32.00,33.98,34.92,36.42,38.86,40.82,43.16,45.22,47.02,50.26,51.70,
         53.54,55.38,56.82,58.76,59.80,61.38,63.06,64.86,66.62,68.84,71.32,72.48,
         74.14,75.30,76.06,77.08,77.64,78.60,79.64,80.46]
prev_end = 0.0
for i, start in enumerate(slots, 1):
    y, sr = sf.read(f"work/tts6/vo{i:02d}.wav")
    if y.ndim > 1:
        y = y.mean(axis=1)
    if sr != SR:
        pass  # all 22050
    s = max(int(start * SR), int(prev_end + 0.03 * SR))
    e = min(N, s + len(y))
    if e > N:
        s = N - len(y)
        e = N
    vo[s:e] += y[: e - s]
    prev_end = e / SR

vo = vo / (np.abs(vo).max() + 1e-9) * 0.82

mix = music + vo
mix = mix / (np.abs(mix).max() + 1e-9) * 0.92
stereo = np.stack([mix, mix], axis=1)
sf.write("work/audio/audio7.wav", stereo, SR)
print("audio7:", round(len(mix) / SR, 2), "s written")
