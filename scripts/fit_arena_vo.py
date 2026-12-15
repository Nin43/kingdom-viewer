#!/usr/bin/env python3
"""Fit Arena TTS takes to the v6 VO slot grid.

Raw takes live in work/tts6/raw/:
  - voNN.wav  : a single slot's take
  - grpNN.wav : one take covering several consecutive slots (GROUPS below),
                split at sentence pauses (silencedetect + DP choice of splits)

For every slot the fitted clip is: silence-trimmed, time-stretched with ffmpeg
atempo to its window, resampled to 22050 Hz mono, peak-normalized, and written
to work/tts6/voNN.wav (which build_audio7.py mixes at the slot starts).

Window for slot i = [start_i, start_{i+1} - 0.06) so clips never collide
(build_audio7 also enforces prev_end + 0.03 s).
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
RAW = Path("work/tts6/raw")
OUT = Path("work/tts6")
AT_MAX = 1.50        # hard cap on atempo
AT_WARN = 1.35       # above this, quality starts to suffer -> warn
AT_MIN = 0.90        # never drawl below this; leave a small gap instead
PEAK = 0.72

# slot -> (start, limit). limit = next start - 0.06; last slot ends before 82.66
STARTS = [0.06, 4.76, 6.54, 7.90, 9.20, 11.58, 13.80, 16.74, 21.64, 22.72,
          24.38, 27.00, 30.06, 32.00, 33.98, 34.92, 36.42, 38.86, 40.82, 43.16,
          45.22, 47.02, 50.26, 51.70, 53.54, 55.38, 56.82, 58.76, 59.80, 61.38,
          63.06, 64.86, 66.62, 68.84, 71.32, 72.48, 74.14, 75.30, 76.06, 77.08,
          77.64, 78.60, 79.64, 80.46]
SLOTS = {}
for i, s in enumerate(STARTS, 1):
    lim = STARTS[i] - 0.06 if i < len(STARTS) else 82.60
    SLOTS[i] = (s, lim)

# final texts (subtitles in render_v6.py must match these)
TEXTS = {
    1: "Представь: тебе придётся слышать каждую мысль девушки,",
    2: "которая тебя ненавидит.",
    3: "Отойди от меня.",
    4: "Только не уходи...",
    5: "Это Лика, девятнадцать лет.",
    6: "А тебя она терпеть не может.",
    7: "Но утром в лифте тебя хорошенько шарахнуло током.",
    8: "И теперь её мысли звучат прямо у тебя в голове.",
    9: "Чего стоишь?",
    10: "Чё я на него любуюсь?!",
    11: "Её губы при этом не двигаются.",
    12: "Шаг назад — и в голове тишина.",
    13: "Шаг вперёд — и всё слышно.",
    14: "Ровно три метра. Её радиус.",
    15: "Смотри же!",
    16: "Опять моргает.",
    17: "Свободно место рядом с ней.",
    18: "Даже не дыши в мою сторону.",
    19: "Он меня прямо взглядом прожигает...",
    20: "Всё, Лика. Соберись.",
    21: "Ты сидишь и не дышишь.",
    22: "Вечером начинается ливень. Она стоит без зонта.",
    23: "Ты предлагаешь зонт.",
    24: "Мне от тебя ничего не нужно.",
    25: "Предложи ещё раз. Прошу.",
    26: "Ты предлагаешь снова.",
    27: "Ладно. Но идём молча.",
    28: "Вы идёте молча.",
    29: "Но ты слышишь всё.",
    30: "Как же спокойно с ним...",
    31: "Жаль, что раньше не было.",
    32: "Как я за него переживала. Зря.",
    33: "А он ведь даже не знал.",
    34: "На стене висят ваши старые фотографии.",
    35: "Ты замираешь.",
    36: "Она оборачивается.",
    37: "Стоп.",
    38: "Ты что...",
    39: "Ты меня слышишь?!",
    40: "И ты...",
    41: "киваешь.",
    42: "Скоро серия два.",
    43: "А ты бы признался?",
    44: "Пиши в комментариях.",
}

# composite takes: raw file stem -> ordered list of slots the take covers.
# Slots need not be adjacent in time (segments are placed at their own slots);
# texts are spoken in the listed order. Texts come from TEXTS above.
GROUPS = {
    "nr01": [5, 11, 12, 13, 14],          # voice-02
    "nr02": [17, 21, 22, 23, 26, 28, 29], # voice-02
    "nr03": [34, 35, 36],                 # voice-02
    "nr04": [40, 41, 42, 43, 44],         # voice-02
    "lk01": [15, 16],                     # voice-01
    "lk02": [10, 18, 19, 20],             # voice-01
    "lk03": [24, 25, 27],                 # voice-01
    "lk04": [30, 31, 32, 33],             # voice-01
    "lk05": [37, 38, 39],                 # voice-01
}


def atempo_chain(x):
    parts = []
    while x > 1.0001:
        step = min(x, 1.5)
        parts.append(f"atempo={step:.4f}")
        x /= step
    while x < 0.9999:
        step = max(x, 0.67)
        parts.append(f"atempo={step:.4f}")
        x /= step
    return ",".join(parts) if parts else "anull"


def run_ff(args):
    r = subprocess.run([FF, "-y", "-hide_banner", "-loglevel", "error", *args],
                       capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit(f"ffmpeg failed: {' '.join(args)}\n{r.stderr}")


def probe_dur(path):
    info = sf.info(str(path))
    return info.duration


def trim_and_fit(src, dst, target):
    """silence-trim src, stretch to `target` seconds, resample 22050 mono."""
    filt = ("silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.02,"
            "areverse,"
            "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.02,"
            "areverse")
    tmp = Path("/tmp/_fit_in.wav")
    run_ff(["-i", str(src), "-af", filt, "-ar", str(SR), "-ac", "1", str(tmp)])
    y, sr = sf.read(tmp)
    if y.ndim > 1:
        y = y.mean(axis=1)
    if len(y) < int(0.12 * SR):
        # trimming ate the clip (tiny segment) -> fall back to untrimmed source
        run_ff(["-i", str(src), "-ar", str(SR), "-ac", "1", str(tmp)])
        y, sr = sf.read(tmp)
        if y.ndim > 1:
            y = y.mean(axis=1)
    if len(y) < int(0.08 * SR):
        sys.exit(f"fit: segment too short after trim: {src}")
    dur = len(y) / SR
    ratio = dur / target if target > 0 else 1.0
    ratio = max(AT_MIN, min(AT_MAX, ratio))
    af = f"{atempo_chain(ratio)},aresample={SR}"
    tmp2 = Path("/tmp/_fit_out.wav")
    run_ff(["-i", str(tmp), "-af", af, "-ar", str(SR), "-ac", "1", str(tmp2)])
    y, sr = sf.read(tmp2)
    if y.ndim > 1:
        y = y.mean(axis=1)
    m = np.abs(y).max()
    if m > 0:
        y = y / m * PEAK
    sf.write(str(dst), y, SR, subtype="PCM_16")
    return ratio, probe_dur(dst), dur


def detect_silences(path):
    r = subprocess.run([FF, "-hide_banner", "-i", str(path),
                        "-af", "silencedetect=noise=-38dB:d=0.18", "-f", "null", "-"],
                       capture_output=True, text=True)
    starts, ends = [], []
    for line in r.stderr.splitlines():
        if "silence_start:" in line:
            starts.append(float(line.split("silence_start:")[1].split()[0]))
        if "silence_end:" in line:
            ends.append(float(line.split("silence_end:")[1].split()[0]))
    cands = []
    for s, e in zip(starts, ends):
        cands.append((s + e) / 2.0)
    return sorted(cands), probe_dur(path)


def split_group(src, slot_ids):
    """Return list of (slot, samples) segments by splitting at the best pauses."""
    y, sr = sf.read(str(src))
    if y.ndim > 1:
        y = y.mean(axis=1)
    cands, total = detect_silences(src)
    k = len(slot_ids)
    # never split on leading/trailing breath-silence midpoints
    cands = [c for c in cands if 0.35 < c < total - 0.35]
    if k == 1:
        return [(slot_ids[0], y)], sr
    weights = []
    for s in slot_ids:
        txt = TEXTS[s]
        # 1 pause-punctuation cluster ≈ 1 s ≈ 12 chars of speech
        npause = len(re.findall(r"[.!?…]+|[,;:—]", txt))
        weights.append(max(4, len(txt) + 12 * npause))
    wsum = sum(weights)
    props = [w / wsum for w in weights]
    if len(cands) < k - 1:
        print(f"  WARN {src.name}: only {len(cands)} pauses for {k} segments, "
              f"falling back to proportional splits")
        cum = np.cumsum([0.0] + props) * total
        bounds = list(cum)
    else:
        best = None
        for combo in combinations(cands, k - 1):
            bounds_t = [0.0] + list(combo) + [total]
            cost = 0.0
            for i in range(k):
                d = bounds_t[i + 1] - bounds_t[i]
                cost += abs(d / total - props[i])
            if best is None or cost < best[0]:
                best = (cost, bounds_t)
        bounds = best[1]
    out = []
    for i, s in enumerate(slot_ids):
        a = int(bounds[i] * sr)
        b = max(a + int(0.30 * sr), int(bounds[i + 1] * sr))
        b = min(b, len(y))
        seg = y[a:b]
        exp = props[i] * total
        got = len(seg) / sr
        txt = TEXTS[s]
        cps = len(txt) / max(got, 0.01)
        flag = "  <-- CHECK" if got < 0.75 * exp or got > 1.45 * exp else ""
        print(f"  split {src.stem}->{s:02d}: seg={got:.2f}s exp={exp:.2f}s "
              f"chars={len(txt)} cps={cps:.1f}{flag}")
        out.append((s, seg))
    return out, sr


def main():
    done = set()
    for n in range(1, 45):
        raw = RAW / f"vo{n:02d}.wav"
        if raw.exists():
            s, lim = SLOTS[n]
            target = lim - s
            ratio, d, nat = trim_and_fit(raw, OUT / f"vo{n:02d}.wav", target)
            flag = " WARN-slow" if ratio > AT_WARN else ""
            print(f"vo{n:02d}  natural={nat:.2f}s target={target:.2f}s  atempo={ratio:.2f}  out={d:.2f}s{flag}")
            done.add(n)

    for stem, slots in GROUPS.items():
        raw = RAW / f"{stem}.wav"
        if not raw.exists():
            continue
        segs, sr = split_group(raw, slots)
        for (n, y) in segs:
            s, lim = SLOTS[n]
            target = lim - s
            tmp = Path(f"/tmp/_{stem}_{n}.wav")
            sf.write(str(tmp), y, sr, subtype="PCM_16")  # native rate; trim_and_fit resamples
            ratio, d, nat = trim_and_fit(tmp, OUT / f"vo{n:02d}.wav", target)
            flag = " WARN-slow" if ratio > AT_WARN else ""
            print(f"{stem}->{n:02d}  natural={nat:.2f}s target={target:.2f}s  atempo={ratio:.2f}  out={d:.2f}s{flag}")
            done.add(n)

    missing = sorted(set(range(1, 45)) - done)
    print(f"\nfitted {len(done)}/44 slots; missing: {missing if missing else 'none'}")


if __name__ == "__main__":
    main()
