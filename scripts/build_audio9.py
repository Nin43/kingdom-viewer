#!/usr/bin/env python3
"""build_audio9.py — v8 audio: loudness-balanced VO + melodic code music + SFX.
RMS-normalizes each VO slot (fixes 3x loudness jumps), richer music with melody
and a proper endcard outro (fixes the pulsing-beat ending)."""
import numpy as np
import soundfile as sf

SR = 22050
DUR = 45.6
N = int(DUR * SR)
rng = np.random.default_rng(21)

bed = np.zeros(N); mel = np.zeros(N); drums = np.zeros(N)


def chord_at(freqs, start, length, amp=0.16, attack=0.25):
    i0, i1 = int(start * SR), min(N, int((start + length) * SR))
    if i0 >= N:
        return
    tt = np.arange(i1 - i0) / SR
    env = np.minimum(1.0, tt / attack) * np.minimum(1.0, (length - tt) / 0.5).clip(0)
    seg = np.zeros(i1 - i0)
    for f in freqs:
        for k, mul in enumerate([1.0, 2.0, 3.0]):
            seg += np.sin(2 * np.pi * f * mul * tt + rng.uniform(0, 6.28)) * (0.55 / (k + 1))
    bed[i0:i1] += seg / len(freqs) * env * amp


def note(f, start, length=0.34, amp=0.12, glide=0.0):
    i0, i1 = int(start * SR), min(N, int((start + length) * SR))
    if i0 >= N:
        return
    tt = np.arange(i1 - i0) / SR
    ff = f * (1 + glide * tt / max(0.01, length))
    s = np.sin(2 * np.pi * np.cumsum(ff) / SR) * 0.8
    s += np.sin(2 * np.pi * np.cumsum(ff * 2) / SR) * 0.2
    mel[i0:i1] += s * np.exp(-tt * 5.2) * amp


def kick(start, amp=0.30):
    i0, i1 = int(start * SR), min(N, int((start + 0.14) * SR))
    if i0 >= N:
        return
    tt = np.arange(i1 - i0) / SR
    f = 110 * np.exp(-tt * 26) + 42
    drums[i0:i1] += np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 17) * amp


def snap(start, amp=0.06):
    i0, i1 = int(start * SR), min(N, int((start + 0.08) * SR))
    if i0 >= N:
        return
    tt = np.arange(i1 - i0) / SR
    n = np.diff(rng.standard_normal(i1 - i0), prepend=0)
    drums[i0:i1] += n * np.exp(-tt * 42) * amp


def tick(start, amp=0.15):
    i0, i1 = int(start * SR), min(N, int((start + 0.05) * SR))
    if i0 >= N:
        return
    tt = np.arange(i1 - i0) / SR
    n = np.diff(rng.standard_normal(i1 - i0), prepend=0)
    drums[i0:i1] += (np.sin(2 * np.pi * 1900 * tt) * 0.6 + n * 0.8) * np.exp(-tt * 90) * amp


# chords: I–vi–IV–V in A minor-ish
prog = [(220.0, 261.6, 329.6), (174.6, 220.0, 261.6), (261.6, 329.6, 392.0), (196.0, 246.9, 293.7)]
ct, ci = 0.0, 0
while ct < DUR - 0.1:
    if 23.0 <= ct < 28.0:
        fr = tuple(f * 0.94 for f in prog[ci % 4]); amp = 0.11
    elif 28.0 <= ct < 34.7:
        fr = prog[ci % 4]; amp = 0.12
    elif 20.5 <= ct < 23.0:
        fr = prog[ci % 4]; amp = 0.13
    else:
        fr = prog[ci % 4]; amp = 0.14
    chord_at(fr, ct, 4.0, amp=amp)
    ct += 4.0; ci += 1

# melody: cheerful motif 0-20.5, soft echo 20.5-23, mysterious 28-34.7, full theme + fade 34.7-45.6
m1 = [440, 494, 554, 659, 554, 494, 440, 392]
m2 = [330, 392, 440, 494, 440, 392, 330, 294]
for bar in np.arange(1.0, 20.5, 2.0):
    for j in range(4):
        if rng.random() < 0.85:
            note(m1[(int(bar) + j) % 8], bar + j * 0.5, amp=0.085)
for bar in np.arange(20.8, 22.9, 1.5):
    note(m2[int(bar) % 8], bar, length=0.7, amp=0.055)
for bar in np.arange(28.4, 34.5, 0.75):
    if rng.random() < 0.8:
        note(m2[(int(bar * 2)) % 8] * 0.94, bar, length=0.55, amp=0.055)
theme = [440, 392, 330, 392, 440, 494, 554, 494, 440, 392, 440, 554, 659, 554, 494, 440]
for j, f in enumerate(theme):
    t0 = 35.2 + j * 0.62
    fade = 1.0 - max(0.0, (t0 - 41.5) / 4.1)
    note(f, t0, length=0.85, amp=0.10 * fade)
for j, f in enumerate([330, 392, 440, 494]):
    note(f, 41.8 + j * 0.85, length=1.2, amp=0.05)

bpm = 0.714
for ts in np.arange(0.5, 42.0, bpm):
    if not (20.5 <= ts < 28.0):
        kick(ts, amp=0.26 if ts < 34.7 else 0.18)
        if ts % (bpm * 2) < 0.01:
            snap(ts + bpm / 2)

# SFX
for tt_ in np.arange(22.9, 24.95, 0.5):
    tick(tt_)
z0 = int(25.0 * SR); zl = int(1.1 * SR); ttt = np.arange(zl) / SR
drums[z0:z0 + zl] += np.sin(2 * np.pi * np.cumsum(420 * np.exp(-ttt * 3.2) + 60) / SR) * np.exp(-ttt * 2.4) * 0.30
for k2, f in enumerate([880, 1108, 1318, 1760]):
    note(f, 30.55 + k2 * 0.09, length=0.7, amp=0.09)

music = bed + mel + drums
music = music / (np.abs(music).max() + 1e-9) * 0.20

# VO: per-slot RMS balancing (target 0.16 rms, peak-guard 0.85)
vo = np.zeros(N)
starts = [0.10, 2.90, 5.70, 7.25, 8.85, 10.55, 11.95, 13.35, 14.45, 15.75,
          16.75, 18.55, 19.65, 20.65, 22.95, 24.95, 27.05, 28.65, 30.65, 32.55]
prev_end = 0.0
TARGET_RMS = 0.16
for i, start in enumerate(starts, 1):
    y, sr = sf.read(f"work/tts7/vo{i:02d}.wav")
    if y.ndim > 1:
        y = y.mean(axis=1)
    rms = np.sqrt((y ** 2).mean()) + 1e-9
    gain = min(2.2, max(0.55, TARGET_RMS / rms))
    y = y * gain
    peak = np.abs(y).max()
    if peak > 0.85:
        y = y / peak * 0.85
    s = max(int(start * SR), int(prev_end + 0.03 * SR))
    e = min(N, s + len(y))
    if e > N:
        s = N - len(y); e = N
    vo[s:e] += y[: e - s]
    prev_end = e / SR
    print(f"slot{i:02d} gain={gain:.2f}")

mix = music + vo
mix = mix / (np.abs(mix).max() + 1e-9) * 0.92
sf.write("work/audio/audio9.wav", np.stack([mix, mix], axis=1), SR)
print("audio9:", round(len(mix) / SR, 2), "s written")
