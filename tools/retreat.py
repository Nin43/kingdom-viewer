# -*- coding: utf-8 -*-
"""Эпизод «отступление»: пустыня потеряла больше половины и бежит.

Кадр 1 — пустыня побросала оружие, кадр 2 — бежит вглубь,
кадр 3 — лес стоит на поле, пустыня ушла за дюны.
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
CX = 3600          # точка боя
CAM = (CX - 340, 150, 1.0)
T_FLED = 1.6       # с какого момента пустыня бежит


def make_cast(r):
    forest = [f for f in r["fighters"] if f["side"] == "FOREST"]
    desert = [f for f in r["fighters"] if f["side"] == "DESERT"]
    return forest, desert


def build(r):
    forest, desert = make_cast(r)
    # берём кусок, где обе стороны представлены
    f_f = forest[470:510]
    d_d = desert[400:430]
    figs = []
    # лес наступает: 3 ряда
    for i, f in enumerate(f_f[:4]):
        figs.append(field.Fighter(f, "FOREST", CX - 210 - i * 112,
                                  field.FRONT_Y - (i % 2) * 22, 232,
                                  facing=1, phase=i * 2.1, name=True,
                                  lunge=12, name_lift=(26 if i % 2 else 0)))
    for r_i, (dy, px, sft, stp, cnt, light) in enumerate(
            ((96, 186, 250, 104, 4, 0.12), (196, 150, 330, 96, 5, 0.28),
             (286, 122, 400, 88, 5, 0.44), (368, 104, 470, 80, 6, 0.58))):
        k = 4
    for r_i, (dy, px, sft, stp, cnt, light) in enumerate(
            ((96, 186, 250, 104, 4, 0.12), (196, 150, 330, 96, 5, 0.28),
             (286, 122, 400, 88, 5, 0.44), (368, 104, 470, 80, 6, 0.58))):
        for i, f in enumerate(f_f[k:k + cnt]):
            figs.append(field.Fighter(f, "FOREST", CX - sft - i * stp,
                                      field.FRONT_Y - dy, px, facing=1,
                                      phase=i * 1.3, depth=r_i + 1,
                                      light=light))
        k += cnt
    # пустыня: 3 передних, кто-то уже ранен, все разворачиваются и бегут
    rnd = random.Random(4)
    for i, f in enumerate(d_d[:3]):
        fg = field.Fighter(f, "DESERT", CX + 200 + i * 96,
                           field.FRONT_Y - (i % 2) * 20, 232,
                           facing=-1, phase=i * 1.7, name=True,
                           lunge=8, name_lift=(26 if i % 2 else 0))
        fg.vel = rnd.uniform(330, 420)      # бежит вправо
        fg.t_start = T_FLED + i * 0.18
        fg.run = True
        figs.append(fg)
    for i, f in enumerate(d_d[3:14]):
        row = i // 5
        fg = field.Fighter(f, "DESERT", CX + 300 + (i % 5) * 92,
                           field.FRONT_Y - 96 - row * 92, 176 - row * 26,
                           facing=-1, phase=rnd.uniform(0, 6), depth=row + 1,
                           light=0.16 + row * 0.14)
        fg.vel = rnd.uniform(340, 460)
        fg.t_start = T_FLED + rnd.uniform(0, 0.5)
        fg.run = True
        figs.append(fg)
    return figs


def hud(t):
    """счёт потерь: пустыня теряет 284 из 567"""
    k = min(1.0, max(0.0, (t - T_FLED) / 1.4))
    d = int(567 - 284 * field.smooth(k))
    return {"forest": 639 - int(126 * field.smooth(k)), "desert": d}


RUN_START = CX + 320        # откуда стартуют бегущие
RUN_SPEED = 330.0


def cam_at(t, dur, figs=None):
    """камера цепляется за центр убегающих и едет вместе с ними"""
    settle = T_FLED + 0.45
    if t < settle or not figs:
        return (CX - 200, 150, 1.0)
    xs = [f.world_pos(t)[0] for f in figs if f.side == "DESERT" and f.alive(t)]
    if not xs:
        return (CX - 200 + 900, 150, 1.0)
    cent = sum(xs) / len(xs)
    e = min(1.0, (t - settle) / 2.2)
    return (cent - 40 * e, 150 + 24 * e, 1.0 - 0.04 * e)


def render(out_dir="out/retreat_frames", manifest="out/retreat.json",
           dur=5.5):
    os.makedirs(out_dir, exist_ok=True)
    r = scene.load()
    figs = build(r)
    total = int(dur * FPS)
    frames = []
    for i in range(total):
        t = i / FPS
        cam = cam_at(t, dur, figs)
        bg = field.compose(cam, figs, t, hud=hud(t),
                           sparks=[] if t > T_FLED else [CX])
        p = os.path.join(out_dir, f"r{i:05d}.jpg")
        bg.convert("RGB").save(p, quality=90)
        frames.append(p)
    json.dump({"frames": frames, "fps": FPS}, open(manifest, "w"),
              ensure_ascii=False)
    print(f"готово: {len(frames)} кадров, {dur} c")


if __name__ == "__main__":
    render()


def render_pipe(dst, dur=5.5, fps=30):
    import pipe
    r = scene.load()
    figs = build(r)
    total = int(dur * fps)
    p = pipe.Pipe(dst, fps=fps)
    for i in range(total):
        t = i / fps
        cam = cam_at(t, dur, figs)
        bg = field.compose(cam, figs, t, hud=hud(t),
                           sparks=[] if t > T_FLED else [CX])
        p.write(bg)
    return p.close()
