# -*- coding: utf-8 -*-
"""sub_sync_hist.py — караоке-синк субтитров к реальному голосу.
Для каждого блока b01..b48.wav считает накопленную энергию речи
(паузы стопорят прогресс) и пишет кривую p(t) 0..1 в work/memory/hist_sync.json."""
import wave, json, os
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
    # сглаживание, чтобы мягкие слоги не стопорили караоке
    k = np.ones(3) / 3.0
    rms_s = np.convolve(rms, k, mode="same")
    floor = np.percentile(rms_s, 10)
    peak = rms_s.max()
    thr = floor + 0.12 * (peak - floor)
    e = np.clip(rms_s - thr, 0.0, None)
    cum = np.concatenate([[0.0], np.cumsum(e)])
    tot = cum[-1]
    if tot <= 1e-9:  # полная тишина -> линейно
        p = np.linspace(0.0, 1.0, max(2, int(dur / DT) + 1))
    else:
        win_t = np.concatenate([[0.0], (np.arange(m) + 1.0) * win / sr])  # концы окон
        grid_t = np.arange(0.0, dur + DT, DT)
        p = np.interp(grid_t, win_t, cum / tot)
        p = np.clip(p, 0.0, 1.0)
        p[-1] = 1.0
    blocks[str(b)] = [round(float(v), 5) for v in p]
    act = np.where(e > 0)[0]
    onset = (act[0] * win / sr) if len(act) else 0.0
    offset = ((act[-1] + 1) * win / sr) if len(act) else dur
    print(f"b{b:02d} dur={dur:.2f} onset={onset:.2f} offset={offset:.2f} p(mid)={p[len(p)//2]:.2f}")

json.dump({"dt": DT, "blocks": blocks}, open("work/memory/hist_sync.json", "w"))
print("hist_sync.json ok")
