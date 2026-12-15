#!/usr/bin/env python3
"""v7 audio: code music bed (4 moods) + 20 VO clips at slots + SFX
(clock ticks 22.9-24.9, counter drop 25.0, sparkle 30.6).
Output work/audio/audio8.wav stereo 22050 Hz, 45.6s."""
import numpy as np
import soundfile as sf

SR = 22050
DUR = 45.6
N = int(DUR * SR)
rng = np.random.default_rng(11)

bed = np.zeros(N); mel = np.zeros(N); drums = np.zeros(N)

def chord_at(freqs, start, length, amp=0.16, attack=0.25):
    i0, i1 = int(start * SR), min(N, int((start + length) * SR))
    if i0 >= N: return
    tt = np.arange(i1 - i0) / SR
    env = np.minimum(1.0, tt / attack) * np.minimum(1.0, (length - tt) / 0.5).clip(0)
    seg = np.zeros(i1 - i0)
    for f in freqs:
        for k, mul in enumerate([1.0, 2.0, 3.0]):
            seg += np.sin(2 * np.pi * f * mul * tt + rng.uniform(0, 6.28)) * (0.55 / (k + 1))
    bed[i0:i1] += seg / len(freqs) * env * amp

def pluck(f, start, length=0.32, amp=0.12):
    i0, i1 = int(start * SR), min(N, int((start + length) * SR))
    if i0 >= N: return
    tt = np.arange(i1 - i0) / SR
    mel[i0:i1] += np.sin(2 * np.pi * f * tt) * np.exp(-tt * 7) * amp

def kick(start, amp=0.32):
    i0, i1 = int(start * SR), min(N, int((start + 0.14) * SR))
    if i0 >= N: return
    tt = np.arange(i1 - i0) / SR
    f = 110 * np.exp(-tt * 26) + 42
    drums[i0:i1] += np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 17) * amp

def shaker(start, amp=0.05):
    i0, i1 = int(start * SR), min(N, int((start + 0.07) * SR))
    if i0 >= N: return
    tt = np.arange(i1 - i0) / SR
    n = np.diff(rng.standard_normal(i1 - i0), prepend=0)
    drums[i0:i1] += n * np.exp(-tt * 55) * amp

def tick(start, amp=0.16):
    i0, i1 = int(start * SR), min(N, int((start + 0.05) * SR))
    if i0 >= N: return
    tt = np.arange(i1 - i0) / SR
    n = np.diff(rng.standard_normal(i1 - i0), prepend=0)
    s = np.sin(2 * np.pi * 1900 * tt) * 0.6 + n * 0.8
    drums[i0:i1] += s * np.exp(-tt * 90) * amp

# moods: A 0-20.5 upbeat | B 20.5-23 warm | C 23-28 night | D 28-34.7 mystery | E 34.7-45.6 outro
prog = [(220.0, 261.6, 329.6), (174.6, 220.0, 261.6), (261.6, 329.6, 392.0), (196.0, 246.9, 293.7)]
dark = [(220.0, 261.6, 329.6), (174.6, 220.0, 261.6), (164.8, 207.7, 246.9), (196.0, 246.9, 293.7)]
ct, ci = 0.0, 0
while ct < DUR - 0.1:
    if 23.0 <= ct < 28.0:
        fr = tuple(f * 0.94 for f in dark[ci % 4]); amp = 0.11
    elif 28.0 <= ct < 34.7:
        fr = dark[ci % 4]; amp = 0.13
    elif 20.5 <= ct < 23.0:
        fr = prog[ci % 4]; amp = 0.13
    else:
        fr = prog[ci % 4]; amp = 0.15
    chord_at(fr, ct, 4.0, amp=amp)
    ct += 4.0; ci += 1

scale = [440.0, 493.9, 554.4, 659.3, 740.0, 880.0]
for b in np.arange(0.5, 20.5, 1.0):
    if rng.random() < 0.75: pluck(scale[int(rng.integers(0, 6))], b, amp=0.075)
for b in np.arange(20.7, 23.0, 1.3):
    if rng.random() < 0.5: pluck(scale[int(rng.integers(0, 6))], b, length=0.5, amp=0.05)
for b in np.arange(28.2, 34.7, 0.8):
    if rng.random() < 0.8: pluck(scale[int(rng.integers(0, 6))], b, length=0.6, amp=0.06)
for b in np.arange(35.0, DUR - 1, 1.0):
    if rng.random() < 0.7: pluck(scale[int(rng.integers(0, 6))], b, amp=0.065)

bpm = 0.714
for ts in np.arange(0.5, DUR - 0.3, bpm):
    in_soft = 20.5 <= ts < 28.0
    if not in_soft: kick(ts, amp=0.28 if ts < 20.5 else 0.20)
    if ts % (bpm * 2) < 0.01 or in_soft: shaker(ts + bpm / 2, amp=0.045)

# SFX: clock ticks + midnight drop + infinity sparkle
for tt_ in np.arange(22.9, 24.95, 0.5): tick(tt_)
z0 = int(25.0 * SR); zl = int(1.1 * SR); ttt = np.arange(zl) / SR
drop = np.sin(2 * np.pi * np.cumsum(420 * np.exp(-ttt * 3.2) + 60) / SR) * np.exp(-ttt * 2.4) * 0.30
drums[z0:z0 + zl] += drop
for k2, f in enumerate([880, 1108, 1318, 1760]):
    pluck(f, 30.55 + k2 * 0.09, length=0.7, amp=0.10)

music = bed + mel + drums
music = music / (np.abs(music).max() + 1e-9) * 0.22

# VO mix
vo = np.zeros(N)
starts = [0.10, 2.90, 5.70, 7.25, 8.85, 10.55, 11.95, 13.35, 14.45, 15.75,
          16.75, 18.55, 19.65, 20.65, 22.95, 24.95, 27.05, 28.65, 30.65, 32.55]
prev_end = 0.0
for i, start in enumerate(starts, 1):
    y, sr = sf.read(f"work/tts7/vo{i:02d}.wav")
    if y.ndim > 1: y = y.mean(axis=1)
    s = max(int(start * SR), int(prev_end + 0.03 * SR))
    e = min(N, s + len(y))
    if e > N: s = N - len(y); e = N
    vo[s:e] += y[: e - s]
    prev_end = e / SR
vo = vo / (np.abs(vo).max() + 1e-9) * 0.82

mix = music + vo
mix = mix / (np.abs(mix).max() + 1e-9) * 0.92
sf.write("work/audio/audio8.wav", np.stack([mix, mix], axis=1), SR)
print("audio8:", round(len(mix) / SR, 2), "s written")
