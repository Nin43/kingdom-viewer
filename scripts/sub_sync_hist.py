# -*- coding: utf-8 -*-
"""sub_sync_hist.py — караоке-синк субтитров к реальному голосу (v3.2).
Прогресс = «часы речи»: время идёт пока звучит голос (мягкий гейт активности),
паузы стопорят караоке, громкость НЕ влияет на скорость (в отличие от энергии).
Пишет кривую p(t) 0..1 в work/memory/hist_sync.json (сетка 20 Гц)."""
import wave, json
import numpy as np

DT = 0.05  # шаг сетки 20 Гц
blocks = {}
for b in range(1, 49):
    path = f"work/vo_raw/b{b:02d}.wav"
    w = wave.open(path)
    sr = w.getframerate()
    n = w.getnframes()
    x = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float32) / 32768.0
    if w.getnchannels() > 1:
        x = x.reshape(-1, w.getnchannels()).mean(1)
    dur = n / sr
    win = max(1, int(sr * 0.03))
    m = len(x) // win
    rms = np.sqrt((x[: m * win].reshape(m, win) ** 2).mean(1))
    k = np.ones(3) / 3.0
    rms_s = np.convolve(rms, k, mode="same")
    floor = np.percentile(rms_s, 10)
    peak = rms_s.max()
    # мягкий гейт активности: тишина=0, речь=1, тихая речь получает частичный вес
    lo = floor + 0.05 * (peak - floor)
    hi = floor + 0.20 * (peak - floor)
    g = np.clip((rms_s - lo) / max(1e-9, hi - lo), 0.0, 1.0)
    kw = max(1, int(0.25 / 0.03))  # сглаживание гейта ~250мс
    g = np.convolve(g, np.ones(kw) / kw, mode="same")
    cum = np.concatenate([[0.0], np.cumsum(g)])
    tot = cum[-1]
    if tot <= 1e-9:
        p = np.linspace(0.0, 1.0, max(2, int(dur / DT) + 1))
    else:
        win_t = np.concatenate([[0.0], (np.arange(m) + 1.0) * win / sr])
        grid_t = np.arange(0.0, dur + DT, DT)
        p = np.clip(np.interp(grid_t, win_t, cum / tot), 0.0, 1.0)
        p[-1] = 1.0
    blocks[str(b)] = [round(float(v), 5) for v in p]
    active = float((g > 0.5).mean())
    pm = float(p[len(p) // 2])
    print(f"b{b:02d} dur={dur:.2f} active={active:.2f} p(mid)={pm:.2f}")

json.dump({"dt": DT, "blocks": blocks}, open("work/memory/hist_sync.json", "w"))
print("hist_sync.json ok")
