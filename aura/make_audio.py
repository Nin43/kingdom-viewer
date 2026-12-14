#!/usr/bin/env python3
"""Build the aura voiceover + upbeat bed + SFX.

Reads:  phrases.json (with absolute t0 per phrase), voice/pXX.wav (44100 Hz mono s16)
        scenes.py EVENTS (name, t) for SFX placement
Writes: mix.wav (44100 Hz stereo), timing.json (word karaoke timings)
"""
import json, wave, math, os
import numpy as np

SR_IN = 44100  # TTS clips are 44.1kHz mono s16
SR = 44100
TOTAL = 37.82
HERE = os.path.dirname(os.path.abspath(__file__))

data = json.load(open(os.path.join(HERE, "phrases.json")))
phrases = data["phrases"]


def read_wav(path):
    with wave.open(path) as w:
        assert w.getframerate() == SR_IN and w.getnchannels() == 1
        d = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
    return d


def trim(d, thresh=0.012, pad_ms=40):
    idx = np.where(np.abs(d) > thresh)[0]
    if len(idx) == 0:
        return d
    pad = int(SR_IN * pad_ms / 1000)
    return d[max(0, idx[0] - pad):min(len(d), idx[-1] + pad)]


def soft_clip(x, drive=1.6):
    return np.tanh(x * drive) / math.tanh(drive)


N = int(TOTAL * SR)

# ---- voice placed at absolute t0 ----
voice = np.zeros(N, dtype=np.float32)
timing = {"sr": SR, "total_s": TOTAL, "phrases": []}
for ph in phrases:
    path = os.path.join(HERE, "voice", f"{ph['id']}.wav")
    if not os.path.exists(path):
        print(f"WARNING: {path} missing, skipped")
        continue
    d = trim(read_wav(path))
    peak = np.max(np.abs(d)) or 1.0
    d = d * (0.92 / peak)
    st = ph["t0"]
    i0 = int(st * SR)
    i1 = min(N, i0 + len(d))
    voice[i0:i1] += d[:i1 - i0]
    en = st + (i1 - i0) / SR
    words = ph["text"].split()
    weights = [len(w) + 1.0 for w in words]
    sw = sum(weights)
    wt = []
    acc = st
    for w, wgt in zip(words, weights):
        dur = (en - st) * wgt / sw
        wt.append({"w": w, "t0": acc, "t1": acc + dur})
        acc += dur
    timing["phrases"].append({"id": ph["id"], "text": ph["text"],
                              "t0": st, "t1": en, "words": wt})
voice = soft_clip(voice, 1.7) * 0.95

# ---- upbeat shimmering bed ----
t = np.arange(N) / SR
rng = np.random.default_rng(11)

# warm pad: chord cycle C - G - Am - F, one bar (2s) each
chords = [(261.63, 329.63, 392.00), (196.00, 293.66, 392.00),
          (220.00, 261.63, 329.63), (174.61, 261.63, 349.23)]
pad = np.zeros(N)
bar = 2.0
for bi in range(int(TOTAL / bar) + 1):
    ch = chords[bi % 4]
    i0 = int(bi * bar * SR)
    i1 = min(N, i0 + int(bar * SR))
    tt = np.arange(i1 - i0) / SR
    env = np.sin(np.pi * np.clip(tt / bar, 0, 1)) ** 1.2
    sig = np.zeros(i1 - i0)
    for f in ch:
        sig += np.sin(2 * np.pi * f * tt) * 0.5
        sig += np.sin(2 * np.pi * (f * 2.003) * tt) * 0.12
    pad[i0:i1] += sig / len(ch) * env
pad /= np.max(np.abs(pad)) + 1e-9

# sparkle arpeggio: soft 8th-note plucks at 120bpm
arp = np.zeros(N)
notes = [523.25, 659.25, 783.99, 1046.5, 783.99, 659.25]
step = 0.25
for ni in range(int(TOTAL / step)):
    f = notes[ni % len(notes)]
    i0 = int(ni * step * SR)
    n = int(0.22 * SR)
    if i0 + n > N:
        break
    tt = np.arange(n) / SR
    sig = np.sin(2 * np.pi * f * tt) * np.exp(-tt * 16)
    arp[i0:i0 + n] += sig * 0.30
arp /= np.max(np.abs(arp)) + 1e-9

# gentle wind
noise = rng.standard_normal(N).astype(np.float32)
wind = np.zeros(N)
acc = 0.0
alpha = 0.010
for i in range(N):
    acc += alpha * (noise[i] - acc)
    wind[i] = acc
wind /= np.max(np.abs(wind)) + 1e-9

# heartbeat only in the fade scene (33.4..end)
heart = np.zeros(N)
def thump(at, amp=1.0):
    i0 = int(at * SR)
    n = int(0.14 * SR)
    if i0 + n >= N:
        return
    tt = np.arange(n) / SR
    sig = np.sin(2 * np.pi * (58 - 22 * tt) * tt) * np.exp(-tt * 30)
    heart[i0:i0 + n] += sig * amp
k = 33.4
while k < TOTAL - 0.6:
    thump(k, 0.9); thump(k + 0.24, 0.5); k += 0.78

music = pad * 0.32 + arp * 0.30 + wind * 0.20 + heart * 0.4

# sidechain-duck music under voice
env = np.abs(voice)
win = int(0.08 * SR)
env_s = np.convolve(env, np.ones(win) / win, mode="same")
duck = 1.0 - 0.55 * np.clip(env_s * 6, 0, 1)
music *= duck

# ---- SFX library ----
sfx = np.zeros(N)

def add_sfx(at_s, sig):
    i0 = int(at_s * SR)
    i1 = min(N, i0 + max(0, len(sig)))
    if i0 < 0 or i1 <= i0:
        return
    sfx[i0:i1] += sig[:i1 - i0]

def pop(amp=0.5):
    n = int(0.14 * SR); tt = np.arange(n) / SR
    f = 500 + 900 * tt / 0.14
    ph = np.cumsum(2 * np.pi * f / SR)
    return np.sin(ph) * np.exp(-tt * 22) * amp

def chime(amp=0.45):
    n = int(0.8 * SR); tt = np.arange(n) / SR
    sig = sum(np.sin(2 * np.pi * f * tt) * np.exp(-tt * 5)
              for f in (783.99, 987.77, 1174.7)) / 3
    return sig * amp

def chime_up(amp=0.5):
    out = np.zeros(int(1.0 * SR))
    for j, f in enumerate((659.25, 783.99, 987.77, 1318.5)):
        n = int(0.3 * SR); tt = np.arange(n) / SR
        sig = np.sin(2 * np.pi * f * tt) * np.exp(-tt * 7)
        i0 = int(j * 0.14 * SR)
        out[i0:i0 + n] += sig
    return out * amp * 0.6

def boom(amp=0.75):
    n = int(1.0 * SR); tt = np.arange(n) / SR
    sig = np.zeros(n)
    for f, a in [(55.0, 1.0), (82.5, 0.6), (110.0, 0.4)]:
        sig += a * np.sin(2 * np.pi * f * tt) * np.exp(-tt * 4)
    return sig * amp

def thunder(amp=0.7):
    n = int(1.6 * SR); tt = np.arange(n) / SR
    nz = np.random.default_rng(7).standard_normal(n)
    lp = np.convolve(nz, np.ones(40) / 40, mode="same")
    env_ = np.exp(-tt * 2.4) * np.clip(tt * 30, 0, 1)
    return (lp / (np.max(np.abs(lp)) + 1e-9)) * env_ * amp

def whoosh(amp=0.45, dur=0.4, seed=3):
    n = int(dur * SR); tt = np.arange(n) / n
    nz = np.random.default_rng(seed).standard_normal(n)
    nz = np.convolve(nz, np.ones(6) / 6, mode="same")
    env_ = np.sin(np.pi * tt) ** 1.5
    return (nz / (np.max(np.abs(nz)) + 1e-9)) * env_ * amp

def swish(amp=0.45, dur=0.3, seed=5):
    n = int(dur * SR); tt = np.arange(n) / n
    nz = np.random.default_rng(seed).standard_normal(n)
    nz = np.diff(nz, prepend=0.0)
    env_ = np.sin(np.pi * tt) ** 1.5
    return (nz / (np.max(np.abs(nz)) + 1e-9)) * env_ * amp

def riser(amp=0.35, dur=1.4):
    n = int(dur * SR); tt = np.arange(n) / n
    f = 240 * (2 ** (tt * 2.0))
    ph = np.cumsum(2 * np.pi * f / SR)
    return np.sin(ph) * (tt ** 2) * amp

def laugh(amp=0.5, base=300.0, bursts=5):
    out = np.zeros(int(1.8 * SR))
    for j in range(bursts):
        f0 = base - j * 22
        n = int(0.13 * SR); tt = np.arange(n) / SR
        sig = np.sign(np.sin(2 * np.pi * f0 * tt)) * 0.35 + np.sin(2 * np.pi * f0 * tt) * 0.65
        sig *= np.exp(-tt * 13)
        i0 = int(j * 0.26 * SR)
        out[i0:i0 + n] += sig
    return out * amp

def glitch(amp=0.4):
    n = int(0.2 * SR); tt = np.arange(n) / SR
    nz = np.random.default_rng(8).standard_normal(n)
    hp = np.diff(nz, prepend=0.0)
    sq = np.sign(np.sin(2 * np.pi * 900 * tt)) * 0.3
    return (hp / (np.max(np.abs(hp)) + 1e-9) * 0.7 + sq) * np.exp(-tt * 25) * amp

def tick_series(at, n_tk=12, dt=0.09, f0=1400, f1=2600, amp=0.22):
    for j in range(n_tk):
        f = f0 + (f1 - f0) * j / max(1, n_tk - 1)
        n = int(0.04 * SR); tt = np.arange(n) / SR
        add_sfx(at + j * dt, np.sin(2 * np.pi * f * tt) * np.exp(-tt * 130) * amp)

EVENT_MAP = {
    "pop": pop, "chime": chime, "chime_up": chime_up, "boom": boom,
    "thunder": thunder, "whoosh": whoosh, "swish": swish, "riser": riser,
    "laugh": lambda: laugh(0.5), "laugh2": lambda: laugh(0.42, 260, 4),
    "glitch": glitch,
    "rage_shake": lambda: thunder(0.35),
    "heart": lambda: None,      # heartbeat handled in bed
    "outro": lambda: boom(0.6),
    "count": lambda: None,      # tick series handled below
}

import scenes as SC
for name, at in SC.EVENTS:
    if name == "count":
        tick_series(at)
        continue
    fn = EVENT_MAP.get(name)
    if fn is None:
        continue
    sig = fn()
    if sig is not None:
        add_sfx(at, sig)

# ---- master mix ----
mix = voice + music * 0.9 + sfx * 0.9
mix = soft_clip(mix, 1.25) * 0.98

stereo = np.stack([mix, mix], axis=1)
pcm = (np.clip(stereo, -1, 1) * 32767).astype(np.int16)
with wave.open(os.path.join(HERE, "mix.wav"), "wb") as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes(pcm.tobytes())

json.dump(timing, open(os.path.join(HERE, "timing.json"), "w"), ensure_ascii=False)
print("mix.wav + timing.json written")
