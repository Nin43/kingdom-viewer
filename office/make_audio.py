"""Build mix.wav + timing.json from voice clips.
- trims silence, peak-normalizes clips
- detects sentence-gap silence inside clips and snaps part boundaries (by nsent)
- computes per-frame RMS envelope (normalized) for mouth animation"""
import json, wave, os, subprocess
import numpy as np
import imageio_ffmpeg

FF = imageio_ffmpeg.get_ffmpeg_exe()
SR = 44100
FPS = 24
TEMPO = 1.25        # voice speed-up toward the original's brisk pace
GAP = 0.30          # pause between phrases
START = 0.30        # initial offset
MIN_DUR = 1.05      # quick beats ("Свадьба.", "Видел.") still get ~1s of screen time
BASE = os.path.dirname(os.path.abspath(__file__))

def load_wav(path):
    """Load clip, applying pitch-preserving atempo via ffmpeg (cached)."""
    cache = os.path.join(os.path.dirname(path), "spd", os.path.basename(path))
    if not os.path.exists(cache) or os.path.getmtime(cache) < os.path.getmtime(path):
        os.makedirs(os.path.dirname(cache), exist_ok=True)
        subprocess.run([FF, "-y", "-i", path, "-af", f"atempo={TEMPO}",
                        "-ac", "1", "-ar", str(SR), cache], check=True, capture_output=True)
    path = cache
    with wave.open(path, "rb") as w:
        n = w.getnframes()
        data = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float32) / 32768.0
        assert w.getframerate() == SR, (path, w.getframerate())
        if w.getnchannels() == 2:
            data = data.reshape(-1, 2).mean(axis=1)
    return data

def trim(x, thr=0.02):
    peak = np.abs(x).max() or 1.0
    idx = np.where(np.abs(x) > thr * peak)[0]
    if len(idx) == 0:
        return x
    return x[max(0, idx[0] - 800): min(len(x), idx[-1] + 2400)]

def envelope(x, fps):
    win = SR // fps
    n = len(x) // win
    if n == 0:
        return np.zeros(1, dtype=np.float32)
    e = np.sqrt((x[:n * win].reshape(n, win) ** 2).mean(axis=1))
    m = e.max()
    return (e / m) if m > 0 else e

def find_gaps(x, min_len=0.09, thr_rel=0.10):
    """Return list of (t_center, t_start, t_end) silence gaps inside the clip.
    Indices of the boolean array are SAMPLES."""
    hop = int(0.01 * SR)
    rms = np.sqrt(np.convolve(x ** 2, np.ones(hop) / hop, mode="same"))
    peak = np.abs(x).max() or 1.0
    silent = rms < thr_rel * peak
    gaps = []
    i = 0
    n = len(silent)
    while i < n:
        if silent[i]:
            j = i
            while j < n and silent[j]:
                j += 1
            dur = (j - i) / SR
            if dur >= min_len and i > 0 and j < n:
                gaps.append((0.5 * (i + j) / SR, i / SR, j / SR))
            i = j
        else:
            i += 1
    return gaps

import re

def sent_chars(say):
    """Char counts (letters/digits only) per sentence of the say text."""
    sents = [s.strip() for s in re.split(r"(?<=[.!?…])\s+", say.strip()) if s.strip()]
    return [max(1, len(re.sub(r"[^0-9A-Za-zА-Яа-яЁё]", "", s))) for s in sents]

def align_bounds(gaps, est):
    """DP: ordered subsequence of gap centers aligned to expected positions est,
    minimizing sum of squared deviations; per-boundary fallback to est (penalty)."""
    PEN = 0.10          # fallback cost ~ deviation 0.32s
    S1, M = len(est), len(gaps)
    INF = float("inf")
    dp = [[INF] * (M + 1) for _ in range(S1 + 1)]
    par = [[None] * (M + 1) for _ in range(S1 + 1)]
    for g in range(M + 1):
        dp[0][g] = 0.0
    for i in range(1, S1 + 1):
        e = est[i - 1]
        for g in range(0, M + 1):
            if dp[i - 1][g] + PEN < dp[i][g]:                    # fallback, no gap used
                dp[i][g] = dp[i - 1][g] + PEN
                par[i][g] = ("fb", g)
            if g > 0 and dp[i][g - 1] < dp[i][g]:                # skip this gap
                dp[i][g] = dp[i][g - 1]
                par[i][g] = ("skip", g - 1)
            if g > 0 and dp[i - 1][g - 1] + (gaps[g - 1] - e) ** 2 < dp[i][g]:
                dp[i][g] = dp[i - 1][g - 1] + (gaps[g - 1] - e) ** 2
                par[i][g] = ("use", g - 1)
    out = []
    i, g = S1, M
    while i > 0:
        act, g2 = par[i][g]
        if act == "use":
            out.append(gaps[g2]); i -= 1; g = g2
        elif act == "fb":
            out.append(est[i - 1]); i -= 1; g = g2
        else:
            g = g2
    out.reverse()
    return out

def split_parts(x, parts, fps, say=""):
    """Assign each part (t0, dur): sentence boundaries DP-aligned to silence gaps,
    expected positions weighted by sentence char counts."""
    total_dur = len(x) / SR
    if len(parts) == 1:
        return [(0.0, total_dur)]
    ns = [p["nsent"] for p in parts]
    ch = sent_chars(say)
    if len(ch) != sum(ns):
        ch = [1] * sum(ns)
    tot_ch = sum(ch)
    est = []
    c = 0
    for cc in ch[:-1]:
        c += cc
        est.append(c / tot_ch * total_dur)
    gaps = find_gaps(x, min_len=0.06)
    bounds = align_bounds([gc for gc, _gs, _ge in gaps], est)
    for i in range(1, len(bounds)):                       # keep strict order
        bounds[i] = max(bounds[i], bounds[i - 1] + 0.2)
    cum = 0
    pb = []
    for n in ns[:-1]:
        cum += n
        pb.append(bounds[cum - 1])
    # snap speaker-switch bounds into the nearest silence gap (<=0.35s away)
    for i, b in enumerate(pb):
        spk_a = parts[i].get("spk") if i < len(parts) else None
        spk_b = parts[i + 1].get("spk") if i + 1 < len(parts) else None
        if not spk_a or not spk_b or spk_a == spk_b or spk_a == "none" or spk_b == "none":
            continue
        best = None
        for gs, ge, _gc in [(g[1], g[2], g[0]) for g in gaps]:
            d = 0.0 if gs <= b <= ge else min(abs(b - gs), abs(b - ge))
            if best is None or d < best[0]:
                best = (d, gs, ge)
        if best and best[0] <= 0.35:
            pb[i] = min(max(b, best[1] + 0.02), best[2] - 0.02)
    for i in range(1, len(pb)):
        pb[i] = max(pb[i], pb[i - 1] + 0.2)
    res = []
    prev = 0.0
    for i, p in enumerate(parts):
        end = pb[i] if i < len(pb) else total_dur
        res.append((prev, max(0.15, end - prev)))
        prev = end
    return res

import sys
PROJ = sys.argv[1] if len(sys.argv) > 1 else "."

def main():
    phrases = json.load(open(os.path.join(BASE, PROJ, "phrases.json")))["phrases"]
    mix = np.zeros(int(START * SR), dtype=np.float32)
    t = START
    out_phrases = []
    missing = []
    for ph in phrases:
        path = os.path.join(BASE, PROJ, ph["file"])
        if not os.path.exists(path):
            missing.append(ph["id"])
            continue
        x = trim(load_wav(path))
        peak = np.abs(x).max() or 1.0
        x = x * (0.85 / peak)
        env = envelope(x, FPS)
        parts_t = split_parts(x, ph["parts"], FPS, ph.get("say", ""))
        dur = len(x) / SR
        if dur < MIN_DUR:                        # pad very short clips with silence
            pad = int((MIN_DUR - dur) * SR)
            x = np.concatenate([x, np.zeros(pad, dtype=np.float32)])
            env = envelope(x, FPS)
            if len(parts_t) == 1:
                parts_t = [(parts_t[0][0], MIN_DUR)]
            else:
                parts_t[-1] = (parts_t[-1][0], parts_t[-1][1] + (MIN_DUR - dur))
            dur = MIN_DUR
        need = int((t + dur) * SR) + int(GAP * SR)
        if len(mix) < need:
            mix = np.concatenate([mix, np.zeros(need - len(mix), dtype=np.float32)])
        mix[int(t * SR): int(t * SR) + len(x)] += x
        parts = []
        for p, (pt0, pd) in zip(ph["parts"], parts_t):
            q = dict(p)
            q["t0"] = round(t + pt0, 4)
            q["dur"] = round(pd, 4)
            parts.append(q)
        out_phrases.append({"id": ph["id"], "t0": round(t, 4), "dur": round(dur, 4),
                            "env": [round(float(v), 4) for v in env], "parts": parts})
        t += dur + GAP
    total = t + 0.3
    mix = mix[: int(total * SR)]
    mix = np.clip(mix, -1, 1)
    stereo = np.stack([mix, mix], axis=1)
    with wave.open(os.path.join(BASE, PROJ, "mix.wav"), "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((stereo * 32767).astype(np.int16).tobytes())
    json.dump({"fps": FPS, "duration": round(total, 4), "phrases": out_phrases},
              open(os.path.join(BASE, PROJ, "timing.json"), "w"), ensure_ascii=False, indent=1)
    print(f"mix {total:.2f}s, phrases {len(out_phrases)}, missing: {missing or 'none'}")

if __name__ == "__main__":
    main()
