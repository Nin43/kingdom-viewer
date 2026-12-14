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

def split_parts(x, parts, fps):
    """Assign each part (t0, dur) by snapping to silence gaps at sentence ordinals."""
    total_sent = sum(p["nsent"] for p in parts)
    total_dur = len(x) / SR
    if len(parts) == 1:
        return [(0.0, total_dur)]
    gaps = find_gaps(x)
    # expected boundary fractions by sentence counts
    cum = 0
    bounds = []
    for p in parts[:-1]:
        cum += p["nsent"]
        bounds.append(cum / total_sent * total_dur)
    chosen = []
    used = set()
    for bi, bt in enumerate(bounds):
        best, bi_best = None, -1
        for gi, (gc, gs, ge) in enumerate(gaps):
            if gi in used:
                continue
            if chosen and gc <= chosen[-1]:
                continue
            if abs(gc - bt) < (best[0] if best else 1e9):
                best, bi_best = (abs(gc - bt), gc), gi
        if best and best[0] < 0.22 * total_dur / max(1, len(bounds) + 1) + 0.12:
            chosen.append(best[1]); used.add(bi_best)
        else:
            prev = chosen[-1] if chosen else 0.0
            nxt = total_dur
            est = max(prev + 0.3, min(bt, nxt - 0.3 * (len(bounds) - bi)))
            chosen.append(est)
    res = []
    prev = 0.0
    for i, p in enumerate(parts):
        end = chosen[i] if i < len(chosen) else total_dur
        res.append((prev, max(0.15, end - prev)))
        prev = end
    return res

def main():
    phrases = json.load(open(os.path.join(BASE, "phrases.json")))["phrases"]
    mix = np.zeros(int(START * SR), dtype=np.float32)
    t = START
    out_phrases = []
    missing = []
    for ph in phrases:
        path = os.path.join(BASE, ph["file"])
        if not os.path.exists(path):
            missing.append(ph["id"])
            continue
        x = trim(load_wav(path))
        peak = np.abs(x).max() or 1.0
        x = x * (0.85 / peak)
        env = envelope(x, FPS)
        parts_t = split_parts(x, ph["parts"], FPS)
        dur = len(x) / SR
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
    with wave.open(os.path.join(BASE, "mix.wav"), "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((stereo * 32767).astype(np.int16).tobytes())
    json.dump({"fps": FPS, "duration": round(total, 4), "phrases": out_phrases},
              open(os.path.join(BASE, "timing.json"), "w"), ensure_ascii=False, indent=1)
    print(f"mix {total:.2f}s, phrases {len(out_phrases)}, missing: {missing or 'none'}")

if __name__ == "__main__":
    main()
