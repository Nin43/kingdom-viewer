#!/usr/bin/env python3
"""Музыка + эффекты + закадровый голос для трейлера «Гравити Фолс × Нин»."""
import numpy as np, wave, subprocess, os, math
from imageio_ffmpeg import get_ffmpeg_exe

SR = 44100
DUR = 31.2
N = int(SR * DUR)
t = np.arange(N) / SR
rng = np.random.default_rng(7)

def env_ad(n, a, d, curve=3.0):
    a = max(1, int(a * SR)); d = max(1, int(d * SR))
    e = np.zeros(n)
    a = min(a, n); e[:a] = np.linspace(0, 1, a) ** 0.6
    rest = n - a
    if rest > 0:
        dd = min(d, rest)
        e[a:a + dd] = np.linspace(1, 0, dd) ** curve
    return e

def note(freq, dur, kind='sine', detune=0.0):
    n = int(dur * SR); tt = np.arange(n) / SR
    f = freq * (1 + detune)
    if kind == 'sine':
        w = np.sin(2 * np.pi * f * tt)
    elif kind == 'tri':
        w = 2 * np.abs(2 * ((tt * f) % 1) - 1) - 1
    elif kind == 'saw':
        w = 2 * ((tt * f) % 1) - 1
    elif kind == 'square':
        w = np.sign(np.sin(2 * np.pi * f * tt))
    else:
        w = np.sin(2 * np.pi * f * tt)
    return w

def add(buf, sig, at, gain=1.0):
    i = int(at * SR)
    if i >= len(buf): return
    n = min(len(sig), len(buf) - i)
    buf[i:i + n] += sig[:n] * gain

def lowpass_fft(x, cutoff):
    X = np.fft.rfft(x)
    freqs = np.fft.rfftfreq(len(x), 1 / SR)
    X *= 1 / (1 + (freqs / cutoff) ** 4)
    return np.fft.irfft(X, len(x))

def highpass_fft(x, cutoff):
    X = np.fft.rfft(x)
    freqs = np.fft.rfftfreq(len(x), 1 / SR)
    X *= (freqs / cutoff) ** 2 / (1 + (freqs / cutoff) ** 2)
    return np.fft.irfft(X, len(x))

# ---------- инструменты ----------
def kick(dur=0.35, punch=110, f0=120, f1=45):
    n = int(dur * SR); tt = np.arange(n) / SR
    f = f1 + (f0 - f1) * np.exp(-tt * 22)
    w = np.sin(2 * np.pi * np.cumsum(f) / SR)
    e = np.exp(-tt * 9)
    return w * e * punch

def clap(dur=0.22):
    n = int(dur * SR); tt = np.arange(n) / SR
    nz = rng.standard_normal(n)
    nz = nz * np.exp(-tt * 26)
    nz = lowpass_fft(nz, 5200); nz = highpass_fft(nz, 900)
    return nz

def hat(dur=0.06):
    n = int(dur * SR); tt = np.arange(n) / SR
    nz = rng.standard_normal(n) * np.exp(-tt * 90)
    return highpass_fft(nz, 6500) * 0.5

def boom(dur=1.6, f=42):
    n = int(dur * SR); tt = np.arange(n) / SR
    w = np.sin(2 * np.pi * f * tt * (1 + 0.6 * np.exp(-tt * 3)))
    return w * np.exp(-tt * 2.4)

def whoosh(dur=0.9):
    n = int(dur * SR); tt = np.arange(n) / SR
    nz = rng.standard_normal(n)
    sweep = 300 + 3800 * (tt / dur) ** 2
    # простой "прогон": модулируем полосу через умножение на синус
    mod = np.sin(2 * np.pi * np.cumsum(sweep) / SR)
    w = nz * (0.4 + 0.6 * mod)
    return w * np.sin(np.pi * (tt / dur)) ** 2 * 0.5

def riser(dur=2.8):
    n = int(dur * SR); tt = np.arange(n) / SR
    nz = rng.standard_normal(n)
    cut = 400 + 7000 * (tt / dur) ** 2.2
    out = np.zeros(n); step = 4096
    for i in range(0, n, step):
        seg = nz[i:i + step]
        out[i:i + len(seg)] = highpass_fft(seg, cut[i])
    sweep_tone = np.sin(2 * np.pi * np.cumsum(180 + 900 * (tt / dur) ** 2) / SR) * 0.25
    return (out * 0.55 + sweep_tone) * (tt / dur) ** 1.6

def musicbox(freq, dur=1.1):
    n = int(dur * SR); tt = np.arange(n) / SR
    w = np.sin(2 * np.pi * freq * tt) * np.exp(-tt * 4.2)
    w += 0.35 * np.sin(2 * np.pi * freq * 3.01 * tt) * np.exp(-tt * 7)
    w += 0.18 * np.sin(2 * np.pi * freq * 5.03 * tt) * np.exp(-tt * 9)
    return w

def whistle(freq, dur):
    n = int(dur * SR); tt = np.arange(n) / SR
    vib = 1 + 0.008 * np.sin(2 * np.pi * 5.2 * tt)
    w = np.sin(2 * np.pi * freq * vib * tt)
    w += 0.22 * np.sin(2 * np.pi * freq * 2 * vib * tt)
    breath = lowpass_fft(rng.standard_normal(n), 3000) * 0.05
    e = np.minimum(1, tt / 0.05) * np.minimum(1, (dur - tt) / 0.08)
    return (w * 0.5 + breath) * e

# ---------- гармония: A minor ----------
A1, C2, E2, F2, G2, A2, B2, C3, D3, E3, G3, A3, C4, D4, E4, G4, A4, B4, C5, D5, E5 = (
    55.0, 65.41, 82.41, 87.31, 98.0, 110.0, 123.47, 130.81, 146.83, 164.81,
    196.0, 220.0, 261.63, 293.66, 329.63, 392.0, 440.0, 493.88, 523.25, 587.33, 659.25)

music = np.zeros(N)
sfx = np.zeros(N)
BPM = 112.0
BEAT = 60.0 / BPM

# --- 1. низкий дрон на всём протяжении ---
drone = (note(A1, DUR, 'sine') * 0.35 + note(E2, DUR, 'sine') * 0.18 + note(C2, DUR, 'sine') * 0.12)
lfo = 0.75 + 0.25 * np.sin(2 * np.pi * 0.08 * t)
drone = lowpass_fft(drone, 220) * lfo
fade_in = np.clip(t / 1.2, 0, 1)
music += drone * fade_in * 0.5

# --- 2. сердцебиение в интро ---
for at in [0.55, 1.45, 2.1]:
    add(music, kick(0.3, 0.5, 90, 40), at, 0.55)

# --- 3. грув с 7.0 c ---
groove_start = 7.0
bar = BEAT * 4
bass_pat = [(0, A1), (0.5, A1), (1.0, A1), (1.5, C2), (2.0, A1), (2.5, A1), (3.0, G2), (3.5, G2)]
k = groove_start
bar_i = 0
while k < 27.0:
    for off, f in bass_pat:
        s = note(f, 0.26, 'saw')
        s = lowpass_fft(s, 420) * env_ad(len(s), 0.005, 0.25, 2.4)
        add(music, s, k + off * BEAT, 0.30)
    for b in range(4):
        add(music, kick(0.32, 1.0), k + b * BEAT, 0.62 if b % 2 == 0 else 0.5)
        if b in (1, 3): add(music, clap(), k + b * BEAT, 0.30)
        add(music, hat(), k + b * BEAT + BEAT / 2, 0.16)
        add(music, hat(), k + b * BEAT, 0.10)
    k += bar
    bar_i += 1

# --- 4. тема (свист) с 11.0 c ---
melody = [
    (11.0, E4, 0.42), (11.42, G4, 0.42), (11.84, A4, 0.62),
    (12.7, G4, 0.42), (13.12, E4, 0.42), (13.54, D4, 0.62),
    (14.4, C4, 0.42), (14.82, D4, 0.42), (15.24, E4, 0.9),
    (16.4, A4, 0.5), (16.9, C5, 0.5), (17.4, B4, 0.42), (17.82, A4, 0.72),
    (18.7, G4, 0.42), (19.12, E4, 0.42), (19.54, D4, 0.42), (19.96, E4, 0.7),
]
for at, f, dur in melody:
    add(music, whistle(f, dur * 1.5), at, 0.16)

# --- 5. подъём и удар на титре ---
add(sfx, riser(2.8), 20.4, 0.5)
for at in [20.4, 21.1, 21.8, 22.5]:
    add(sfx, kick(0.4, 0.9, 140, 50), at, 0.7)
add(sfx, boom(2.2, 40), 23.2, 0.9)
add(sfx, clap(0.4), 23.2, 0.35)

# --- 6. титр: широкий пад + колокольчики ---
pad = (note(A2, 4.0, 'saw') + note(E3, 4.0, 'saw') + note(C4, 4.0, 'saw'))
pad = lowpass_fft(pad, 900) * env_ad(len(pad), 0.25, 2.6, 1.6)
add(music, pad, 23.2, 0.22)
for i, f in enumerate([A4, C5, E5, A4, G4]):
    add(music, musicbox(f, 1.2), 23.6 + i * 0.55, 0.10)

# --- 7. финал: музыкальная шкатулка ---
for i, f in enumerate([A3, C4, E4, A4, G4, E4, C4, A3]):
    add(music, musicbox(f, 1.4), 27.4 + i * 0.42, 0.12)
tail = (note(A1, 3.4, 'sine') + note(E2, 3.4, 'sine') * 0.5) * env_ad(int(3.4 * SR), 0.2, 2.8, 1.4)
add(music, tail, 27.8, 0.28)

# --- 8. эффекты по сценам ---
add(sfx, whoosh(0.9), 2.15, 0.42)
add(sfx, whoosh(0.8), 6.75, 0.40)
add(sfx, whoosh(0.9), 10.7, 0.45)
add(sfx, whoosh(0.8), 16.1, 0.42)
# гром
thunder = lowpass_fft(rng.standard_normal(int(1.8 * SR)), 300) * np.exp(-np.arange(int(1.8 * SR)) / SR * 2.2)
add(sfx, thunder, 9.05, 0.55)
add(sfx, thunder * 0.8, 10.35, 0.45)
# глитчи у Билла
for at in [17.5, 18.55]:
    g = rng.standard_normal(int(0.16 * SR))
    g = np.repeat(g[: int(0.16 * SR / 24)], 24)[: int(0.16 * SR)]
    add(sfx, highpass_fft(g, 2000) * 0.6, at, 0.35)
# статика в монтаже
st = rng.standard_normal(int(0.5 * SR))
add(sfx, highpass_fft(st, 3000) * env_ad(len(st), 0.02, 0.45, 1.5), 22.45, 0.30)
# финальный "выдох"
add(sfx, whoosh(1.2), 29.9, 0.25)

# ---------- голос ----------
FF = get_ffmpeg_exe()
vo_files = [('vo1', 0.95), ('vo2', 7.15), ('vo3', 11.25), ('vo4', 16.55), ('vo5', 23.45)]
vo_new = np.zeros(N)
for name, at in vo_files:
    m4 = f'/tmp/{name}.wav'
    subprocess.run([FF, '-y', '-loglevel', 'error', '-i', f'work/gft/{name}.mp3',
                    '-ar', str(SR), '-ac', '1', m4], check=True)
    with wave.open(m4) as w:
        data = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
        if w.getnchannels() == 2: data = data.reshape(-1, 2).mean(1)
    add(vo_new, data, at, 1.0)
    print(f'{name}: {len(data)/SR:.2f} c @ {at}')

# ---------- дакинг музыки под голос ----------
envel = np.abs(vo_new)
win = int(0.25 * SR)
env = np.convolve(envel, np.ones(win) / win, mode='same')
env = env / (env.max() + 1e-9)
duck = 1 - 0.55 * np.clip(env * 3.2, 0, 1)
music *= duck
sfx *= (1 - 0.35 * np.clip(env * 3.2, 0, 1))

mix = music + sfx * 0.85 + vo_new * 1.25

# лёгкая стерео-панорама
left = mix.copy()
right = mix.copy()
# немного ширины: задержка на 8 мс у части эффектов
d8 = int(0.008 * SR)
right_shift = np.concatenate([np.zeros(d8), mix[:-d8]])
left = mix + 0.12 * np.concatenate([mix[d8:], np.zeros(d8)]) * 0 + 0.0 * mix
right = mix * 0.96 + 0.10 * right_shift

# нормализация по RMS к -14 dBFS
def rms(x): return np.sqrt(np.mean(x ** 2))
g = 10 ** (-14 / 20) / (rms(mix) + 1e-9)
mix *= g
peak = np.abs(mix).max()
if peak > 0.97: mix *= 0.97 / peak
print(f'gain {g:.2f}, peak {np.abs(mix).max():.3f}, RMS {20*np.log10(rms(mix)):.1f} dB')

stereo = np.stack([mix, mix * 0.995], axis=1)
pcm = (np.clip(stereo, -1, 1) * 32767).astype(np.int16)
with wave.open('work/gft/mix.wav', 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes(pcm.tobytes())
print('work/gft/mix.wav готов')
