# -*- coding: utf-8 -*-
"""build_audio10b.py — v9b full «Ферма деда» master audio."""
import subprocess, numpy as np
from imageio_ffmpeg import get_ffmpeg_exe

FF = get_ffmpeg_exe()
SR = 44100
DUR = 76.0
N = int(SR * DUR)
master = np.zeros((N, 2))

def dec(path):
    out = subprocess.run([FF, "-i", path, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                         capture_output=True).stdout
    return np.frombuffer(out, np.float32).copy()

def place(sig, t0, gain=1.0):
    a = int(t0 * SR)
    n = min(len(sig), N - a)
    if n <= 0: return
    master[a:a+n, 0] += sig[:n] * gain
    master[a:a+n, 1] += sig[:n] * gain

def rms(x): return float(np.sqrt(np.mean(x**2)) + 1e-9)

SLOTS = [
    ("vo01", 0.20), ("vo03", 3.15), ("vo11", 5.45), ("c04", 8.15), ("c05", 11.45),
    ("c06", 17.30), ("c07", 21.55), ("c08", 25.50), ("c09", 29.75), ("c10", 34.00),
    ("c11", 36.65), ("c12", 42.50), ("c13", 48.35), ("vo19", 70.85),
]
TGT = 0.16
for vo, t0 in SLOTS:
    sig = dec(f"work/tts9/{vo}.mp3")
    g = min(2.2, max(0.55, TGT / rms(sig)))
    sig = sig * g
    pk = np.abs(sig).max()
    if pk > 0.85: sig *= 0.85 / pk
    place(sig, t0)
    print(vo, t0, round(g, 2))

t = np.arange(N) / SR
def note(f, dur, kind="sq", amp=0.10):
    n = int(dur * SR); tt = np.arange(n) / SR
    w = np.sign(np.sin(2*np.pi*f*tt))*0.5 + 0.5*np.sin(2*np.pi*f*tt) if kind == "sq" else \
        (2*np.abs(2*(tt*f - np.floor(tt*f+0.5))) - 1 if kind == "tri" else np.sin(2*np.pi*f*tt))
    env = np.minimum(1, tt*60) * np.exp(-tt*1.2)
    return w * env * amp

MEL = [(523.25, 0.2, 0.45), (659.25, 0.65, 0.45), (783.99, 1.1, 0.45), (659.25, 1.55, 0.45),
       (587.33, 2.2, 0.45), (698.46, 2.65, 0.45), (880.0, 3.1, 0.9),
       (523.25, 4.2, 0.45), (659.25, 4.65, 0.45), (783.99, 5.1, 0.45), (1046.5, 5.55, 0.9),
       (880.0, 6.6, 0.45), (783.99, 7.05, 0.45), (659.25, 7.5, 0.45), (587.33, 7.95, 0.9)]
BASS = [(130.81, 0, 0.9), (146.83, 1.1, 0.9), (110.0, 2.2, 0.9), (123.47, 3.3, 0.9),
        (130.81, 4.4, 0.9), (146.83, 5.5, 0.9), (110.0, 6.6, 0.9), (123.47, 7.7, 0.9)]
mb = np.zeros(int(8.8*SR) + SR)
for f, at, d in MEL:
    s = note(f, d, "sq", 0.075); a = int(at*SR); mb[a:a+len(s)] += s[:len(mb)-a]
for f, at, d in BASS:
    s = note(f, d, "tri", 0.11); a = int(at*SR); mb[a:a+len(s)] += s[:len(mb)-a]

def mg(x):
    g = np.full_like(x, 0.10)
    g[x < 3.0] = 0.065
    g[(x >= 48.2) & (x < 52.9)] = 0.07
    g[x >= 62.2] = 0.115
    g[x >= 70.7] = 0.125
    return g * np.clip((DUR - x) / 2.5, 0, 1)

rep = np.tile(mb, N // len(mb) + 1)[:N]
g = mg(t)
master[:, 0] += rep * g
master[:, 1] += np.roll(rep, 300) * g

k = 0
while k * 0.5 < DUR:
    tk = k * 0.5
    n = int(0.08*SR); tt = np.arange(n)/SR
    kick = np.sin(2*np.pi*(80-200*tt)*tt) * np.exp(-tt*40) * (0.15 if tk >= 3.0 else 0.05)
    place(kick, tk)
    if tk >= 3.0:
        hn = int(0.03*SR); th = np.arange(hn)/SR
        place(np.random.RandomState(k).randn(hn) * np.exp(-th*90) * 0.032, tk + 0.25)
    k += 1

def sfx_pop(at, amp=0.12):
    n = int(0.07*SR); tt = np.arange(n)/SR
    place((np.random.RandomState(int(at*100)).randn(n)*0.5 + np.sin(2*np.pi*420*tt)) * np.exp(-tt*45) * amp, at)

def sfx_coin(at, amp=0.12):
    n = int(0.18*SR); tt = np.arange(n)/SR
    place(np.sin(2*np.pi*(1180+580*tt/0.18)*tt) * np.exp(-tt*16) * amp, at)

def sfx_sparkle(at, amp=0.08):
    for i, f in enumerate([1320, 1560, 1760, 2093]):
        n = int(0.12*SR); tt = np.arange(n)/SR
        place(np.sin(2*np.pi*f*tt) * np.exp(-tt*22) * amp, at + i*0.07)

def sfx_whoosh(at, amp=0.07):
    n = int(0.35*SR); tt = np.arange(n)/SR
    place(np.random.RandomState(int(at*77)).randn(n) * np.exp(-((tt-0.12)**2)*60) * amp, at)

for at in (0.4, 5.7, 11.6, 17.45, 25.65, 30.2, 34.2, 36.8, 42.7, 48.5, 53.2, 56.6, 62.5, 68.3, 71.0):
    sfx_pop(at)
for at in np.arange(26.0, 29.3, 0.4): sfx_coin(float(at), 0.06)
for at in np.arange(36.9, 42.1, 0.6): sfx_coin(float(at), 0.05)
sfx_sparkle(30.6); sfx_sparkle(63.2, 0.09); sfx_whoosh(48.35, 0.08); sfx_whoosh(62.3, 0.06)
for at in np.arange(71.2, 75.0, 0.7): sfx_coin(float(at), 0.05)

mix = master
pk = np.abs(mix).max()
if pk > 0.92: mix *= 0.92 / pk
import wave
w = wave.open("work/audio/audio10b.wav", "wb")
w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((mix * 32767).astype(np.int16).tobytes()); w.close()
print("audio10b.wav ok", round(len(master)/SR, 2), "s")
