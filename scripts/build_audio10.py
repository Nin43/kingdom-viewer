# -*- coding: utf-8 -*-
"""build_audio10.py — v9 "Ферма деда" master audio: VO (RMS-balanced) + chiptune + SFX."""
import subprocess, numpy as np
from imageio_ffmpeg import get_ffmpeg_exe

FF = get_ffmpeg_exe()
SR = 44100
DUR = 43.0
N = int(SR * DUR)
master = np.zeros((N, 2))

def dec(path):
    out = subprocess.run([FF, "-i", path, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                         capture_output=True).stdout
    return np.frombuffer(out, np.float32).copy()

def place(sig, t0, gain=1.0, pan=0.0):
    a = int(t0 * SR)
    n = min(len(sig), N - a)
    if n <= 0: return
    l = gain * (1 - max(0.0, pan)); r = gain * (1 + min(0.0, pan))
    master[a:a+n, 0] += sig[:n] * l
    master[a:a+n, 1] += sig[:n] * r

def rms(x): return float(np.sqrt(np.mean(x**2)) + 1e-9)

# ---------------- VO ----------------
SLOTS = [
    ("vo01", 0.20), ("vo03", 3.20), ("vo11", 5.60), ("vo12", 8.35),
    ("vo13", 10.80), ("vo14", 14.25), ("vo15", 17.70), ("vo16", 20.50),
    ("vo17", 23.65), ("vo18", 26.45), ("vo19", 29.90),
]
TGT = 0.16
for vo, t0 in SLOTS:
    sig = dec(f"work/tts9/{vo}.mp3")
    g = min(2.2, max(0.55, TGT / rms(sig)))
    sig = sig * g
    peak = np.abs(sig).max()
    if peak > 0.85: sig *= 0.85 / peak
    place(sig, t0, 1.0)
    print(vo, t0, round(g, 2))

# ---------------- chiptune music ----------------
t = np.arange(N) / SR
def note(f, dur, kind="sq", amp=0.10, at=0.0, vib=0.0):
    n = int(dur * SR)
    tt = np.arange(n) / SR
    if kind == "sq":
        w = np.sign(np.sin(2*np.pi*f*(tt))) * 0.5 + 0.5*np.sin(2*np.pi*f*tt)
    elif kind == "tri":
        w = 2*np.abs(2*(tt*f - np.floor(tt*f+0.5))) - 1
    else:
        w = np.sin(2*np.pi*f*tt)
    if vib: w *= 1 + vib*np.sin(2*np.pi*5.5*tt)
    env = np.minimum(1, tt*60) * np.exp(-tt*1.2)
    return w * env * amp

MEL = [  # (freq, start, dur)
    (523.25, 0.2, 0.45), (659.25, 0.65, 0.45), (783.99, 1.1, 0.45), (659.25, 1.55, 0.45),
    (587.33, 2.2, 0.45), (698.46, 2.65, 0.45), (880.0, 3.1, 0.9),
    (523.25, 4.2, 0.45), (659.25, 4.65, 0.45), (783.99, 5.1, 0.45), (1046.5, 5.55, 0.9),
    (880.0, 6.6, 0.45), (783.99, 7.05, 0.45), (659.25, 7.5, 0.45), (587.33, 7.95, 0.9),
]
BASS = [(130.81, 0.0, 0.9), (146.83, 1.1, 0.9), (110.0, 2.2, 0.9), (123.47, 3.3, 0.9),
        (130.81, 4.4, 0.9), (146.83, 5.5, 0.9), (110.0, 6.6, 0.9), (123.47, 7.7, 0.9)]
mel_buf = np.zeros(int(8.8 * SR) + SR)
for f, at, d in MEL:
    s = note(f, d, "sq", amp=0.075, vib=0.004)
    a = int(at * SR); mel_buf[a:a+len(s)] += s[:len(mel_buf)-a]
for f, at, d in BASS:
    s = note(f, d, "tri", amp=0.11)
    a = int(at * SR); mel_buf[a:a+len(s)] += s[:len(mel_buf)-a]

# music level envelope over the reel
def music_gain(x):
    g = np.full_like(x, 0.10)
    g[(x >= 0.0) & (x < 3.2)] = 0.07            # title soft
    g[(x >= 20.5) & (x < 23.65)] = 0.085        # counter tenser
    g[(x >= 23.65) & (x < 29.9)] = 0.11         # choice bright
    g[(x >= 32.4)] = 0.13                       # finale theme
    fade = np.clip((43.0 - x) / 2.2, 0, 1)
    return g * fade

loop_len = len(mel_buf)
rep = np.tile(mel_buf, N // loop_len + 1)[:N]
mg = music_gain(t)
master[:, 0] += rep * mg
master[:, 1] += np.roll(rep, 300) * mg

# drums: kick + hat
beat = 0.5
k = 0
while k * beat < DUR:
    tk = k * beat
    n = int(0.08 * SR); tt = np.arange(n) / SR
    kick = np.sin(2*np.pi*(80 - 200*tt)*tt) * np.exp(-tt*40) * (0.16 if tk >= 3.2 else 0.05)
    place(kick, tk)
    if tk >= 3.2:
        hn = int(0.03 * SR); th = np.arange(hn)/SR
        hat = (np.random.RandomState(k).randn(hn)) * np.exp(-th*90) * 0.035
        place(hat, tk + beat/2)
    k += 1

# ---------------- SFX ----------------
def coin(at, f0=1180, f1=1760, amp=0.14):
    n = int(0.18*SR); tt = np.arange(n)/SR
    s = np.sin(2*np.pi*(f0 + (f1-f0)*tt/0.18)*tt) * np.exp(-tt*16) * amp
    place(s, at)

def pop(at, amp=0.12):
    n = int(0.07*SR); tt = np.arange(n)/SR
    s = (np.random.RandomState(int(at*100)).randn(n)*0.5 + np.sin(2*np.pi*420*tt)) * np.exp(-tt*45) * amp
    place(s, at)

def sparkle(at, amp=0.08):
    for i, f in enumerate([1320, 1560, 1760, 2093]):
        n = int(0.12*SR); tt = np.arange(n)/SR
        s = np.sin(2*np.pi*f*tt) * np.exp(-tt*22) * amp
        place(s, at + i*0.07)

def thump(at, amp=0.10):
    n = int(0.06*SR); tt = np.arange(n)/SR
    s = np.sin(2*np.pi*(120-140*tt)*tt) * np.exp(-tt*50) * amp
    place(s, at)

def whoosh(at, amp=0.07):
    n = int(0.35*SR); tt = np.arange(n)/SR
    s = np.random.RandomState(int(at*77)).randn(n) * np.exp(-((tt-0.12)**2)*60) * amp
    place(s, at)

# banner pops
for at in (0.3, 5.75, 14.4): pop(at)
# dig thumps (restore scene)
for at in np.arange(5.9, 8.2, 0.55): thump(float(at))
# money preview + harvest sparkle
sparkle(8.6); sparkle(17.0, 0.06)
# coin ticks during big counter 20.7..23.3
for at in np.arange(20.7, 23.35, 0.22): coin(float(at), amp=0.06)
# choice pops
pop(23.85, 0.13); pop(24.6, 0.11)
# visitor coins
for at in np.arange(26.8, 29.6, 0.55): coin(float(at), f0=1000, f1=1500, amp=0.07)
# finale
whoosh(32.45, 0.09); sparkle(33.0, 0.10)
for at in np.arange(33.2, 40.5, 0.75): coin(float(at), amp=0.055)
whoosh(20.45, 0.06); whoosh(23.6, 0.06); whoosh(10.75, 0.06)

# ---------------- mix ----------------
mix = master
pk = np.abs(mix).max()
if pk > 0.92: mix *= 0.92 / pk
pcm = (mix * 32767).astype(np.int16)
import wave
w = wave.open("work/audio/audio10.wav", "wb")
w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes(pcm.tobytes()); w.close()
print("audio10.wav ok", round(len(pcm)/SR, 2), "s")
