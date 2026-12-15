#!/usr/bin/env python3
"""v7: fit Arena TTS takes to the VO slot grid (see work/memory/v7_plan.md).
Same algorithm as fit_arena_vo.py: composite takes split at sentence pauses
(silencedetect + DP with pause-aware weights), silence-trim, atempo to window,
resample 22050 mono. Raw takes in work/tts7/raw/, fitted -> work/tts7/voNN.wav.
"""
import re
import subprocess
import sys
from itertools import combinations
from pathlib import Path

import numpy as np
import soundfile as sf
from imageio_ffmpeg import get_ffmpeg_exe

FF = get_ffmpeg_exe()
SR = 22050
RAW = Path("work/tts7/raw")
OUT = Path("work/tts7")
AT_MAX, AT_WARN, AT_MIN, PEAK = 1.50, 1.35, 0.90, 0.72

STARTS = [0.10, 2.90, 5.70, 7.25, 8.85, 10.55, 11.95, 13.35, 14.45, 15.75,
          16.75, 18.55, 19.65, 20.65, 22.95, 24.95, 27.05, 28.65, 30.65, 32.55]
SLOTS = {}
for i, s in enumerate(STARTS, 1):
    lim = STARTS[i] - 0.06 if i < len(STARTS) else 34.64
    SLOTS[i] = (s, lim)

TEXTS = {
    1: "Над каждым ты видишь цифру.",
    2: "Сколько человек о нём думает сегодня.",
    3: "У лучшего друга — сто.",
    4: "А у этого — пять.",
    5: "А это — Лика.",
    6: "Она тебя ненавидит.",
    7: "Я о тебе не думаю.",
    8: "Восемь.",
    9: "Что, совсем-совсем?",
    10: "Ни разу!",
    11: "Не верь ей. Ты ошибаешься.",
    12: "Пойдём в кино?",
    13: "Во сколько?",
    14: "Это был лучший вечер в её жизни.",
    15: "Ровно до полуночи.",
    16: "В полночь счётчики упали.",
    17: "Прости... мы знакомы?",
    18: "Все забыли тебя. Кроме одной.",
    19: "Я стёрла остальных.",
    20: "Теперь о тебе думаю только я.",
}

GROUPS = {
    "nr01": [1, 2, 3, 4, 5, 6],           # voice-02
    "nr02": [9, 11, 12, 14, 15, 16, 18],  # voice-02 (12 = NIN speech)
    "lk01": [7, 8, 10, 13, 17],           # voice-01
    "sv01": [19, 20],                     # voice-03
}


def atempo_chain(x):
    parts = []
    while x > 1.0001:
        step = min(x, 1.5); parts.append(f"atempo={step:.4f}"); x /= step
    while x < 0.9999:
        step = max(x, 0.67); parts.append(f"atempo={step:.4f}"); x /= step
    return ",".join(parts) if parts else "anull"


def run_ff(args):
    r = subprocess.run([FF, "-y", "-hide_banner", "-loglevel", "error", *args],
                       capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit(f"ffmpeg failed: {' '.join(args)}\n{r.stderr}")


def probe_dur(p):
    return sf.info(str(p)).duration


def trim_and_fit(src, dst, target):
    filt = ("silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.02,"
            "areverse,silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.02,areverse")
    tmp = Path("/tmp/_f7_in.wav")
    run_ff(["-i", str(src), "-af", filt, "-ar", str(SR), "-ac", "1", str(tmp)])
    y, _ = sf.read(tmp)
    if y.ndim > 1:
        y = y.mean(axis=1)
    if len(y) < int(0.12 * SR):
        run_ff(["-i", str(src), "-ar", str(SR), "-ac", "1", str(tmp)])
        y, _ = sf.read(tmp)
        if y.ndim > 1:
            y = y.mean(axis=1)
    if len(y) < int(0.08 * SR):
        sys.exit(f"fit: segment too short: {src}")
    dur = len(y) / SR
    ratio = max(AT_MIN, min(AT_MAX, dur / target if target > 0 else 1.0))
    tmp2 = Path("/tmp/_f7_out.wav")
    run_ff(["-i", str(tmp), "-af", f"{atempo_chain(ratio)},aresample={SR}", "-ar", str(SR), "-ac", "1", str(tmp2)])
    y, _ = sf.read(tmp2)
    if y.ndim > 1:
        y = y.mean(axis=1)
    m = np.abs(y).max()
    if m > 0:
        y = y / m * PEAK
    sf.write(str(dst), y, SR, subtype="PCM_16")
    return ratio, probe_dur(dst), dur


def detect_silences(path):
    r = subprocess.run([FF, "-hide_banner", "-i", str(path),
                        "-af", "silencedetect=noise=-38dB:d=0.16", "-f", "null", "-"],
                       capture_output=True, text=True)
    starts, ends = [], []
    for line in r.stderr.splitlines():
        if "silence_start:" in line:
            starts.append(float(line.split("silence_start:")[1].split()[0]))
        if "silence_end:" in line:
            ends.append(float(line.split("silence_end:")[1].split()[0]))
    return sorted((s + e) / 2.0 for s, e in zip(starts, ends)), probe_dur(path)


def split_group(src, slot_ids):
    y, sr = sf.read(str(src))
    if y.ndim > 1:
        y = y.mean(axis=1)
    cands, total = detect_silences(src)
    k = len(slot_ids)
    cands = [c for c in cands if 0.35 < c < total - 0.35]
    if k == 1:
        return [(slot_ids[0], y)], sr
    weights = []
    for s in slot_ids:
        txt = TEXTS[s]
        npause = len(re.findall(r"[.!?…]+|[,;:—]", txt))
        weights.append(max(4, len(txt) + 12 * npause))
    wsum = sum(weights)
    props = [w / wsum for w in weights]
    if len(cands) < k - 1:
        print(f"  WARN {src.name}: {len(cands)} pauses for {k} segs, proportional fallback")
        cum = np.cumsum([0.0] + props) * total
        bounds = list(cum)
    else:
        best = None
        for combo in combinations(cands, k - 1):
            b = [0.0] + list(combo) + [total]
            cost = sum(abs((b[i + 1] - b[i]) / total - props[i]) for i in range(k))
            if best is None or cost < best[0]:
                best = (cost, b)
        bounds = best[1]
    out = []
    for i, s in enumerate(slot_ids):
        a = int(bounds[i] * sr)
        b = min(len(y), max(a + int(0.30 * sr), int(bounds[i + 1] * sr)))
        seg = y[a:b]
        got, exp, txt = len(seg) / sr, props[i] * total, TEXTS[s]
        cps = len(txt) / max(got, 0.01)
        flag = "  <-- CHECK" if got < 0.75 * exp or got > 1.45 * exp else ""
        print(f"  split {src.stem}->{s:02d}: seg={got:.2f}s exp={exp:.2f}s cps={cps:.1f}{flag}")
        out.append((s, seg))
    return out, sr


def main():
    done = set()
    for n in range(1, 21):
        raw = RAW / f"vo{n:02d}.wav"
        if raw.exists():
            s, lim = SLOTS[n]
            ratio, d, nat = trim_and_fit(raw, OUT / f"vo{n:02d}.wav", lim - s)
            print(f"vo{n:02d} nat={nat:.2f} target={lim-s:.2f} atempo={ratio:.2f} out={d:.2f}"
                  + (" WARN" if ratio > AT_WARN else ""))
            done.add(n)
    for stem, slots in GROUPS.items():
        raw = RAW / f"{stem}.wav"
        if not raw.exists():
            continue
        segs, sr = split_group(raw, slots)
        for n, y in segs:
            s, lim = SLOTS[n]
            tmp = Path(f"/tmp/_{stem}_{n}.wav")
            sf.write(str(tmp), y, sr, subtype="PCM_16")
            ratio, d, nat = trim_and_fit(tmp, OUT / f"vo{n:02d}.wav", lim - s)
            print(f"{stem}->{n:02d} nat={nat:.2f} target={lim-s:.2f} atempo={ratio:.2f} out={d:.2f}"
                  + (" WARN" if ratio > AT_WARN else ""))
            done.add(n)
    missing = sorted(set(range(1, 21)) - done)
    print(f"\nfitted {len(done)}/20; missing: {missing if missing else 'none'}")


if __name__ == "__main__":
    main()
