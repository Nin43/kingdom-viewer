# -*- coding: utf-8 -*-
"""Эпизод «сражение» 2-й серии.

Все подписчики распределены по стычкам: в каждой 3 на 3 с никами впереди,
позади — масса армии. Камера плавно едет вдоль фронта и задерживается
у каждой стычки.
"""
import json
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
import art
import field
import scene

FPS = 30
HOLD = 1.9
MOVE = 1.1
N_CLASH = 40
CX0 = 900
GAP = 760


def even_slices(n_items, n_parts):
    return [(round(i * n_items / n_parts), round((i + 1) * n_items / n_parts))
            for i in range(n_parts)]


def plan(r):
    forest = [f for f in r["fighters"] if f["side"] == "FOREST"]
    desert = [f for f in r["fighters"] if f["side"] == "DESERT"]
    sf = even_slices(len(forest), N_CLASH)
    sd = even_slices(len(desert), N_CLASH)
    clashes = []
    for c in range(N_CLASH):
        gf = forest[sf[c][0]:sf[c][1]]
        gd = desert[sd[c][0]:sd[c][1]]
        front = {"FOREST": gf[:3], "DESERT": gd[:3]}
        mass = {}
        for side, pool in (("FOREST", gf[3:]), ("DESERT", gd[3:])):
            rows, k = [], 0
            for cap in (3, 4, 7):
                rows.append(pool[k:k + cap])
                k += cap
            mass[side] = rows
        clashes.append({"cx": CX0 + c * GAP, "front": front, "mass": mass})
    return clashes


def build(r):
    rnd = random.Random(5)
    return [(c["cx"], field.build_clash(c["front"], c["mass"], c["cx"], rnd))
            for c in plan(r)]


def cam_at(t, beats):
    seg = HOLD + MOVE
    k = int(t // seg)
    if k >= len(beats):
        return (beats[-1] - 340, 150, 1.0)
    u = t - k * seg
    cx = beats[k]
    if u <= HOLD:
        e = field.smooth(u / HOLD)
        return (cx - 340 - 16 * e, 150 + 6 * e, 1.0 + 0.04 * e)
    if k == len(beats) - 1:
        return (cx - 340, 150, 1.0)
    nxt = beats[k + 1]
    e = field.smooth((u - HOLD) / MOVE)
    return ((cx - 340) + (nxt - cx) * e,
            150 - math.sin(e * math.pi) * 30,
            1.0 - math.sin(e * math.pi) * 0.06)


def render(out_dir="out/battle_frames", manifest="out/battle_ep.json",
           limit=None):
    os.makedirs(out_dir, exist_ok=True)
    r = scene.load()
    groups = build(r)
    beats = [cx for cx, _ in groups]
    total = int((HOLD + MOVE) * (len(beats) - 1) * FPS + HOLD * FPS)
    if limit:
        total = min(total, limit)
    frames = []
    for i in range(total):
        t = i / FPS
        cam = cam_at(t, beats)
        k = min(len(groups) - 1, int(t // (HOLD + MOVE)))
        use = groups[k][1]
        in_move = t > (k * (HOLD + MOVE) + HOLD)
        if in_move:
            # переезд: добавляем соседние стычки, чтобы в кадре всегда были люди
            for j in (k - 1, k + 1, k + 2):
                if 0 <= j < len(groups):
                    use = use + groups[j][1]
        bg = field.compose(cam, use, t,
                           hud={"forest": 639, "desert": 567},
                           sparks=[] if in_move else [beats[k]])
        p = os.path.join(out_dir, f"b{i:05d}.jpg")
        bg.convert("RGB").save(p, quality=90)
        frames.append(p)
        if i % 120 == 0:
            print(f"{i}/{total}", flush=True)
    json.dump({"frames": frames, "fps": FPS}, open(manifest, "w"),
              ensure_ascii=False)
    print("manifest", manifest)
    print(f"готово: {len(frames)} кадров, {total/FPS:.1f} c", flush=True)
    return manifest


if __name__ == "__main__":
    render()


def render_pipe(dst, fps=30):
    """кадры сразу в ffmpeg"""
    import pipe
    r = scene.load()
    groups = build(r)
    beats = [cx for cx, _ in groups]
    total = int((HOLD + MOVE) * (len(beats) - 1) * fps + HOLD * fps)
    p = pipe.Pipe(dst, fps=fps)
    for i in range(total):
        t = i / fps
        cam = cam_at(t, beats)
        k = min(len(groups) - 1, int(t // (HOLD + MOVE)))
        use = groups[k][1]
        in_move = t > (k * (HOLD + MOVE) + HOLD)
        if in_move:
            for j in (k - 1, k + 1, k + 2):
                if 0 <= j < len(groups):
                    use = use + groups[j][1]
        bg = field.compose(cam, use, t, hud={"forest": 639, "desert": 567},
                           sparks=[] if in_move else [beats[k]])
        p.write(bg)
        if i % 300 == 0:
            print(f"бой {i}/{total}", flush=True)
    return p.close()
