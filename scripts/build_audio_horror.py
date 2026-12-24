# -*- coding: utf-8 -*-
"""build_audio_horror.py — звуковая дорожка «Не открывай дверь», ровно 90с, 44.1k.
Тихая тревожная музыка + SFX: тиканье часов, скрип половицы, вибрация телефона,
шаги, скрип двери, удар-стинг у глазка, бум твиста. VO миксуется отдельно."""
import wave
import numpy as np
from scipy.signal import butter, lfilter

SR = 44100
DUR = 90.0
N = int(SR * DUR)
mix = np.zeros(N, dtype=np.float32)
rs = np.random.RandomState(13)

def place(x, t0, gain=1.0):
    i0 = int(t0 * SR)
    if i0 >= N or i0 < 0: return
    n = min(len(x), N - i0)
    mix[i0:i0 + n] += x[:n] * gain

def lp(x, f):
    b, a = butter(2, f / (SR / 2), 'low'); return lfilter(b, a, x).astype(np.float32)

def bp(x, f0, f1):
    b, a = butter(2, [f0 / (SR / 2), f1 / (SR / 2)], 'band'); return lfilter(b, a, x).astype(np.float32)

# ---- МУЗЫКА: тёмный дрон + тревожные обертоны ----
tt = np.arange(N) / SR
drone = (np.sin(2 * np.pi * 73.42 * tt) * 0.5 + np.sin(2 * np.pi * 73.42 * 1.5 * tt) * 0.22 +
         np.sin(2 * np.pi * 77.78 * tt) * 0.16 + np.sin(2 * np.pi * 36.71 * tt) * 0.4)  # D + диссонанс
# медленные волны громкости (дыхание музыки)
lfo = 0.55 + 0.45 * np.sin(2 * np.pi * tt / 11.0) * np.sin(2 * np.pi * tt / 5.3 + 1.2)
drone = lp(drone * lfo, 300)
# тише в начале, громче к напряжённым сценам
env = np.ones(N, dtype=np.float32)
def ramp(t0, t1, v0, v1):
    i0, i1 = int(t0 * SR), int(t1 * SR)
    env[i0:i1] = np.linspace(v0, v1, i1 - i0)
ramp(0, 3, 0.0, 0.5); ramp(3, 42, 0.5, 0.75); ramp(42, 61, 0.75, 1.0); ramp(61, 71, 1.0, 1.25)
ramp(71, 86, 1.0, 1.15); ramp(86, 87, 1.2, 1.6); ramp(87, 90, 1.6, 0.0)
place(drone * env, 0, 0.16)

# редкие высокие тревожные ноты
for (t0, f) in [(5, 587.3), (13, 554.4), (21, 622.3), (29, 587.3), (37, 554.4), (45, 622.3),
                (53, 587.3), (62, 659.3), (75, 554.4), (82, 622.3)]:
    n = int(2.2 * SR); x = np.arange(n) / SR
    note = (np.sin(2 * np.pi * f * x) + 0.3 * np.sin(2 * np.pi * f * 2.01 * x)) * np.exp(-x * 2.2) * 0.05
    place(note.astype(np.float32), t0)

# ---- SFX ----
# тиканье часов (15-23 + фоном в спальне 3-15 тише)
def tick(t0, tock=False, gain=0.5):
    n = int(0.05 * SR); x = np.arange(n) / SR
    f = 1900 if not tock else 1200
    click = (np.sin(2 * np.pi * f * x) * 0.6 + rs.randn(n) * 0.4) * np.exp(-x * 90) * gain
    place(click.astype(np.float32), t0)
for k in range(3, 23):
    g = 0.18 if k < 15 else 0.5
    tick(k + 0.02, k % 2 == 1, g)

# скрип половицы (~7.2)
n = int(0.7 * SR); x = np.arange(n) / SR
creak = np.sin(2 * np.pi * (160 + 40 * np.sin(2 * np.pi * 3 * x)) * x) * (np.sin(2 * np.pi * 17 * x) * 0.5 + 0.5)
creak = lp(creak * np.exp(-x * 3), 900) * 0.5
place(creak, 7.1)

# вибрация телефона (23.4-24.6 и 80.2-81.4)
def buzz(t0, dur=1.1):
    n = int(dur * SR); x = np.arange(n) / SR
    b = np.sign(np.sin(2 * np.pi * 165 * x)) * (0.5 + 0.5 * np.sin(2 * np.pi * 14 * x))
    b = lp(b, 1200) * 0.16
    place(b.astype(np.float32), t0)
buzz(23.4); buzz(80.2)

# уведомление-сообщение (25.0, 32.2, 80.6)
def ping(t0, f=880):
    n = int(0.5 * SR); x = np.arange(n) / SR
    p = (np.sin(2 * np.pi * f * x) + 0.5 * np.sin(2 * np.pi * f * 1.5 * x)) * np.exp(-x * 9) * 0.10
    place(p.astype(np.float32), t0)
ping(25.0); ping(32.2); ping(80.6)

# шаги в коридоре (42.3 - 50.5, ~2 шага/сек)
def step(t0, gain=0.4):
    n = int(0.16 * SR); x = np.arange(n) / SR
    s = (np.sin(2 * np.pi * 68 * x) * 0.8 + rs.randn(n) * 0.25) * np.exp(-x * 34) * gain
    place(lp(s, 400).astype(np.float32), t0)
for k in range(17):
    step(42.3 + k * 0.5, 0.30 + k * 0.012)

# скрип двери (72.5 - 79.0, медленно открывается)
n = int(6.5 * SR); x = np.arange(n) / SR
f = 90 + 60 * np.sin(2 * np.pi * 0.45 * x) + 25 * np.sin(2 * np.pi * 2.2 * x)
ph = 2 * np.pi * np.cumsum(f) / SR
creak2 = np.sin(ph) * (0.4 + 0.6 * np.abs(np.sin(2 * np.pi * 6.5 * x)))
creak2 += bp(rs.randn(n).astype(np.float32), 300, 1400) * 0.25 * np.abs(np.sin(2 * np.pi * 6.5 * x))
creak2 = lp(creak2, 1600) * 0.5 * np.minimum(1, x / 0.8) * np.minimum(1, (6.5 - x) / 1.2)
place(creak2.astype(np.float32), 72.5)

# сердцебиение (51-71 напряжённо, 86-90 твист)
def heart(t0, gain=0.5):
    for off, gg in ((0, 1.0), (0.32, 0.7)):
        n = int(0.2 * SR); x = np.arange(n) / SR
        h = np.sin(2 * np.pi * 52 * x) * np.exp(-x * 26) * 0.5 * gg * gain
        place(h.astype(np.float32), t0 + off)
tb = 51.0
while tb < 70.5:
    heart(tb, 0.28); tb += 1.15
tb = 86.0
while tb < 89.0:
    heart(tb, 0.55); tb += 0.8

# стинг: глаз в глазке (69.4) — короткий диссонансный удар
n = int(1.2 * SR); x = np.arange(n) / SR
sting = (np.sin(2 * np.pi * 110 * x) + np.sin(2 * np.pi * 116.5 * x) + np.sin(2 * np.pi * 466 * x) * 0.4) * np.exp(-x * 5) * 0.30
place(sting.astype(np.float32), 69.4)

# глухой голос за дверью (54.5, 56.5) — низкий гул
for t0 in (54.5, 56.6):
    n = int(0.9 * SR); x = np.arange(n) / SR
    v = np.sin(2 * np.pi * 98 * x) * (0.6 + 0.4 * np.sin(2 * np.pi * 5 * x))
    v = lp(v, 500) * np.exp(-x * 2.5) * 0.22
    place(v.astype(np.float32), t0)

# БУМ твиста (86.0) + reverse swell перед ним
n = int(0.6 * SR); x = np.arange(n) / SR
rev = lp(rs.randn(n).astype(np.float32), 900) * (x / 0.6) ** 2 * 0.12
place(rev, 85.4)
n = int(2.4 * SR); x = np.arange(n) / SR
boom = np.sin(2 * np.pi * 48 * x) * np.exp(-x * 2.2) * 0.55
boom += lp(rs.randn(n).astype(np.float32), 200) * np.exp(-x * 4) * 0.3
place(boom.astype(np.float32), 86.0)

# финальный фейд
fade = int(1.2 * SR)
mix[-fade:] *= np.linspace(1, 0, fade)
peak = np.abs(mix).max()
mix *= 0.85 / max(peak, 1e-6)
w = wave.open("work/horror/audio/horror_sfx.wav", "wb")
w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((mix * 32767).astype(np.int16).tobytes())
w.close()
print("horror_sfx.wav 90s RMS", round(float(np.sqrt((mix ** 2).mean())), 4))
