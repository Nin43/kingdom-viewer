#!/usr/bin/env python3
"""Render Nin/Lika reel v6 — recreation of 4_5831218729173650820.mp4 structure
(visual-novel "thoughts of a girl who hates you"), our words/voices/music-bed.
720x1280@30, CRF18 bt709. Audio: work/audio/audio7.wav (built by build_audio7.py)."""
import math
import os
import subprocess

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 720, 1280
FPS = 30
DUR = 82.66
N_FRAMES = int(round(DUR * FPS))  # 2480

F_SUB = "work/fonts/NunitoExtraBold.ttf"
F_BUB = "work/fonts/RubikBold.ttf"
AUDIO = "work/audio/audio7.wav"
OUT = "work/out/nin_reel_v6.mp4"
A6 = "work/assets6"

# slot: idx, kind (n=narration, s=speech+lips, t=thought), text, t0, t1
SLOTS = [
    (1, "n", "Представь: тебе придётся слышать каждую мысль девушки,", 0.06, 4.76),
    (2, "n", "которая тебя ненавидит.", 4.76, 6.54),
    (3, "s", "Отойди от меня.", 6.54, 7.90),
    (4, "t", "Только не уходи...", 7.90, 9.20),
    (5, "n", "Это Лика. Ей девятнадцать.", 9.20, 11.58),
    (6, "n", "А тебя она терпеть не может.", 11.58, 13.80),
    (7, "n", "Но утром в лифте тебя хорошенько шарахнуло током.", 13.80, 16.74),
    (8, "n", "И теперь её мысли звучат прямо у тебя в голове.", 16.74, 21.64),
    (9, "s", "Чего стоишь?", 21.64, 22.72),
    (10, "t", "Чё я на него любуюсь?!", 22.72, 24.38),
    (11, "n", "Её губы при этом не двигаются.", 24.38, 27.00),
    (12, "n", "Шаг назад — и в голове тишина.", 27.00, 30.06),
    (13, "n", "Шаг вперёд — снова слышно.", 30.06, 32.00),
    (14, "n", "Ровно три метра. Её радиус.", 32.00, 33.98),
    (15, "t", "Смотри же!", 33.98, 34.92),
    (16, "t", "Опять моргает. Дурак.", 34.92, 36.42),
    (17, "n", "Свободно одно место — рядом с ней.", 36.42, 38.86),
    (18, "s", "Даже не дыши в мою сторону.", 38.86, 40.82),
    (19, "t", "Он меня прямо взглядом прожигает...", 40.82, 43.16),
    (20, "t", "Всё, Лика. Соберись.", 43.16, 45.22),
    (21, "n", "Ты сидишь и стараешься не дышать.", 45.22, 47.02),
    (22, "n", "Вечером начинается ливень. Она стоит без зонта.", 47.02, 50.26),
    (23, "n", "И ты предлагаешь ей свой.", 50.26, 51.70),
    (24, "s", "Мне от тебя ничего не нужно.", 51.70, 53.54),
    (25, "t", "Предложи ещё раз. Прошу.", 53.54, 55.38),
    (26, "n", "Ты предлагаешь снова.", 55.38, 56.82),
    (27, "s", "Ладно. Но идём молча.", 56.82, 58.76),
    (28, "n", "Вы идёте молча.", 58.76, 59.80),
    (29, "n", "Но ты слышишь всё.", 59.80, 61.38),
    (30, "t", "Как же спокойно с ним...", 61.38, 63.06),
    (31, "t", "Жаль, что такого не было.", 63.06, 64.86),
    (32, "t", "Как я переживала. Зря.", 64.86, 66.62),
    (33, "t", "А он ведь даже не знал.", 66.62, 68.84),
    (34, "n", "На стене висят ваши старые фотографии.", 68.84, 71.32),
    (35, "n", "Ты замираешь.", 71.32, 72.48),
    (36, "n", "Она оборачивается.", 72.48, 74.14),
    (37, "t", "Стоп.", 74.14, 75.30),
    (38, "t", "Ты что...", 75.30, 76.06),
    (39, "t", "Ты меня слышишь?!", 76.06, 77.08),
    (40, "n", "И ты...", 77.08, 77.64),
    (41, "n", "киваешь.", 77.64, 78.60),
    (42, "n", "Серия два — скоро.", 78.60, 79.64),
    (43, "n", "Ты бы признался?", 79.64, 80.46),
    (44, "n", "Пиши в комментариях.", 80.46, 81.48),
]
LIP_SLOTS = {3, 9, 18, 24, 27}  # Lika SPEECH — lips move; thoughts stay still

# scenes: start, end, bg, chars [(sprite, x, y, scale_h, on, off)], ui events
SC = 0.52  # default sprite scale (fraction of sprite height -> px = scale*1340-ish)
SCENES = [
    dict(s=0.00, e=8.00, bg="bg_hall_day",
         chars=[("lika_angry_cut", 60, 600, 0.50, 0, 999), ("nin_neutral_cut", 400, 615, 0.48, 0, 999)],
         ui=[dict(t="pill", sec=1), dict(t="waves", on=1.0, off=8.0, x=225, y=690), dict(t="icoburst", on=2.2, off=8.0, x=225, y=560)]),
    dict(s=8.00, e=9.50, bg="bg_title_pink",
         chars=[("lika_neutral_cut", 235, 610, 0.50, 0, 999)],
         ui=[dict(t="title"), dict(t="thought", on=7.90, off=9.20, text="Только не уходи...", x=330, y=225)]),
    dict(s=9.50, e=11.58, bg="bg_hall_day",
         chars=[("nin_love_cut", 175, 605, 0.51, 0, 999)],
         ui=[dict(t="pill", sec=1), dict(t="hearts")]),
    dict(s=11.58, e=13.80, bg="bg_hall_day",
         chars=[("lika_angry_cut", 185, 610, 0.50, 0, 999)],
         ui=[dict(t="pill", sec=1), dict(t="hatred", v0=36, v1=100)]),
    dict(s=13.80, e=15.50, bg="bg_lift",
         chars=[("nin_neutral_cut", 215, 620, 0.49, 0, 999)],
         ui=[dict(t="pill", sec=2)]),
    dict(s=15.50, e=16.74, bg="bg_lift",
         chars=[("nin_skeleton_cut", 195, 615, 0.50, 0, 999)],
         ui=[dict(t="pill", sec=2), dict(t="flash", on=15.50, off=15.85)]),
    dict(s=16.74, e=19.50, bg="bg_lift",
         chars=[("nin_scared_cut", 215, 620, 0.49, 0, 999)],
         ui=[dict(t="pill", sec=2), dict(t="mind", on=16.95, off=19.50, x=360, y=560)]),
    dict(s=19.50, e=21.64, bg="bg_hall_day",
         chars=[("nin_scared_cut", 55, 620, 0.48, 0, 999), ("lika_neutral_cut", 395, 610, 0.49, 0, 999)],
         ui=[dict(t="pill", sec=1)]),
    dict(s=21.64, e=24.38, bg="bg_hall_day",
         chars=[("lika_blush_cut", 330, 600, 0.51, 0, 999)],
         ui=[dict(t="pill", sec=1), dict(t="speech", on=21.64, off=22.72, text="Чего стоишь?", x=300, y=330),
             dict(t="thought", on=22.72, off=24.38, text="Чё я на него любуюсь?!", x=330, y=250)]),
    dict(s=24.38, e=26.46, bg="bg_hall_day",
         chars=[], ui=[dict(t="pill", sec=1), dict(t="split")]),
    dict(s=26.46, e=31.50, bg="bg_hall_day",
         chars=[("lika_neutral_cut", 70, 610, 0.49, 0, 999), ("nin_neutral_cut", 410, 620, 0.48, 0, 999)],
         ui=[dict(t="pill", sec=3), dict(t="dist", steps=[(26.46, "2.5 М"), (27.60, "3.1 М"), (29.00, "3.5 М"), (30.30, "2.4 М")])]),
    dict(s=31.50, e=33.98, bg="bg_hall_day",
         chars=[("lika_neutral_cut", 70, 610, 0.49, 0, 999), ("nin_neutral_cut", 410, 620, 0.48, 0, 999)],
         ui=[dict(t="pill", sec=3), dict(t="big", text="3 МЕТРА")]),
    dict(s=33.98, e=36.42, bg="bg_hall_day",
         chars=[("lika_blush_cut", 315, 600, 0.51, 0, 999)],
         ui=[dict(t="pill", sec=3), dict(t="thought", on=33.98, off=34.92, text="Смотри же!", x=330, y=250),
             dict(t="thought", on=34.92, off=36.42, text="Опять моргает. Дурак.", x=330, y=250)]),
    dict(s=36.42, e=43.16, bg="bg_lecture",
         chars=[("lika_neutral_cut", 430, 615, 0.49, 0, 999)],
         ui=[dict(t="pill", sec=4), dict(t="arrow"), dict(t="timer", s0=15, s1=41)]),
    dict(s=43.16, e=47.02, bg="bg_lecture",
         chars=[("lika_blush_cut", 315, 605, 0.50, 0, 999)],
         ui=[dict(t="pill", sec=4), dict(t="thought", on=43.16, off=45.22, text="Он меня прямо взглядом прожигает...", x=330, y=250),
             dict(t="thought", on=45.22, off=47.02, text="Всё, Лика. Соберись.", x=330, y=250)]),
    dict(s=47.02, e=51.70, bg="bg_rain_uni",
         chars=[("lika_coat_neutral_cut", 105, 615, 0.49, 0, 999), ("nin_umbrella_cut", 385, 605, 0.50, 0, 999)],
         ui=[dict(t="pill", sec=5)]),
    dict(s=51.70, e=55.38, bg="bg_rain_uni",
         chars=[("lika_coat_blush_cut", 320, 600, 0.51, 0, 999)],
         ui=[dict(t="pill", sec=5), dict(t="speech", on=51.70, off=53.54, text="Мне от тебя ничего не нужно.", x=300, y=330),
             dict(t="thought", on=53.54, off=55.38, text="Предложи ещё раз. Прошу.", x=330, y=250)]),
    dict(s=55.38, e=58.76, bg="bg_night_street",
         chars=[("lika_coat_neutral_cut", 80, 615, 0.49, 0, 999), ("nin_umbrella_cut", 375, 605, 0.50, 0, 999)],
         ui=[dict(t="pill", sec=5), dict(t="speech", on=56.82, off=58.76, text="Ладно. Но идём молча.", x=290, y=330)]),
    dict(s=58.76, e=61.38, bg="bg_night_street",
         chars=[("lika_coat_neutral_cut", 80, 615, 0.49, 0, 999), ("nin_umbrella_cut", 375, 605, 0.50, 0, 999)],
         ui=[dict(t="pill", sec=5), dict(t="walk", on=58.76, off=61.38)]),
    dict(s=61.38, e=66.62, bg="bg_night_street",
         chars=[("lika_coat_neutral_cut", 80, 615, 0.49, 0, 999), ("nin_umbrella_cut", 375, 605, 0.50, 0, 999)],
         ui=[dict(t="pill", sec=5), dict(t="walk", on=61.38, off=66.62),
             dict(t="thought", on=61.38, off=63.06, text="Как же спокойно с ним...", x=330, y=250),
             dict(t="thought", on=63.06, off=64.86, text="Жаль, что такого не было.", x=330, y=250),
             dict(t="thought", on=64.86, off=66.62, text="Как я переживала. Зря.", x=330, y=250)]),
    dict(s=66.62, e=71.32, bg="bg_photo_wall",
         chars=[], ui=[dict(t="pill", sec=5), dict(t="photos"), dict(t="thought", on=66.62, off=68.84, text="А он ведь даже не знал.", x=330, y=250)]),
    dict(s=71.32, e=74.14, bg="bg_night_street",
         chars=[("lika_coat_neutral_cut", 80, 615, 0.49, 0, 999), ("nin_umbrella_cut", 375, 605, 0.50, 0, 999)],
         ui=[dict(t="pill", sec=6), dict(t="walk", on=71.32, off=74.14)]),
    dict(s=74.14, e=78.60, bg="bg_rain_uni",
         chars=[("lika_coat_shock_cut", 300, 585, 0.53, 0, 999), ("nin_nod_cut", 430, 620, 0.48, 77.08, 999)],
         ui=[dict(t="pill", sec=6),
             dict(t="thought", on=74.14, off=75.30, text="Стоп.", x=330, y=250),
             dict(t="thought", on=75.30, off=76.06, text="Ты что...", x=330, y=250),
             dict(t="thought", on=76.06, off=77.08, text="Ты меня слышишь?!", x=330, y=250)]),
    dict(s=78.60, e=82.66, bg="bg_endcard",
         chars=[("lika_neutral_cut", 75, 625, 0.49, 0, 999), ("nin_neutral_cut", 400, 635, 0.48, 0, 999)],
         ui=[dict(t="endcard")]),
]

XF = 0.12  # soft crossfade at scene boundaries (no hard cuts)
PINK = (232, 84, 120)
DARK = (43, 32, 24)
YEL = (255, 210, 63)


def smooth(u):
    return u * u * (3 - 2 * u)


class Assets:
    def __init__(self):
        self.bgs = {}
        self.sprites = {}
        self.chip = Image.open(f"{A6}/chip.png").convert("RGBA")
        self.faces = {}
        for name in ["lika_neutral", "lika_blush", "lika_coat_blush", "lika_coat_shock", "nin_shock"]:
            self.faces[name] = Image.open(f"{A6}/cut/{name}_face.png").convert("RGBA")

    def bg(self, name):
        if name not in self.bgs:
            im = Image.open(f"{A6}/{name}.png").convert("RGB")
            self.bgs[name] = ImageOps_fit(im)
        return self.bgs[name]

    def spr(self, name):
        if name not in self.sprites:
            self.sprites[name] = Image.open(f"{A6}/cut/{name}.png").convert("RGBA")
        return self.sprites[name]


def ImageOps_fit(im):
    # cover 720x1280
    from PIL import ImageOps
    return ImageOps.fit(im, (W, H), Image.LANCZOS, centering=(0.5, 0.5))


def scene_at(t):
    idx = 0
    for i, sc in enumerate(SCENES):
        if t >= sc["s"] - 1e-9:
            idx = i
    return idx


def draw_bg(frame, sc, t, assets):
    im = assets.bg(sc["bg"]).copy()
    # slow drift
    u = (t - sc["s"]) / max(1e-6, sc["e"] - sc["s"])
    dx = int(math.sin(u * math.pi) * 8)
    dy = int(-u * 6)
    im = im.resize((W + 24, H + 24), Image.BILINEAR).crop((12 - dx, 12 - dy, 12 - dx + W, 12 - dy + H))
    frame.paste(im, (0, 0))


def draw_chars(frame, sc, t, assets, walkers):
    for (name, x, y, sc_h, on, off) in sc["chars"]:
        if not (on <= t < off):
            continue
        spr = assets.spr(name)
        h = int(spr.height * sc_h)
        w = int(spr.width * sc_h)
        sp = spr.resize((w, h), Image.LANCZOS)
        bob = int(math.sin((t - sc["s"]) * 2.1 + x) * 3)
        if walkers:
            bob = int(abs(math.sin((t - sc["s"]) * 7.0 + x * 0.01)) * -4)
        frame.alpha_composite(sp, (x, y + bob))


def draw_lips(frame, sc, t, assets):
    """Open-mouth overlay on Lika sprite during her SPEECH slots only."""
    slot = None
    for idx, kind, text, t0, t1 in SLOTS:
        if idx in LIP_SLOTS and t0 <= t < t1:
            slot = (text, t0, t1)
    if slot is None:
        return
    # find lika sprite in this scene
    for (name, x, y, sc_h, on, off) in sc["chars"]:
        if name.startswith("lika") and on <= t < off:
            spr = assets.spr(name)
            h = int(spr.height * sc_h)
            w = int(spr.width * sc_h)
            mx = x + int(w * 0.49)
            my = y + int(h * 0.285)
            open_amt = 0.5 + 0.5 * math.sin(t * 21.0)
            if open_amt > 0.35:
                r_w, r_h = 17, int(11 + 11 * open_amt)
                d = ImageDraw.Draw(frame)
                d.ellipse([mx - r_w, my - r_h // 2, mx + r_w, my + r_h], fill=(96, 42, 42), outline=DARK, width=3)
                d.rectangle([mx - r_w + 3, my - r_h // 2 + 2, mx + r_w - 3, my - r_h // 2 + 5], fill=(255, 255, 255))
            else:
                d = ImageDraw.Draw(frame)
                d.rounded_rectangle([mx - 13, my - 3, mx + 13, my + 3], radius=3, fill=(96, 42, 42))
            return


def draw_watermark(frame):
    f = ImageFont.truetype(F_SUB, 27)
    d = ImageDraw.Draw(frame)
    txt = "[Nin]"
    b = d.textbbox((0, 0), txt, font=f, stroke_width=2)
    x = W - 26 - (b[2] - b[0]) - b[0]
    y = H - 26 - (b[3] - b[1]) - b[1]
    d.text((x, y), txt, font=f, fill=(255, 255, 255, 118), stroke_width=2, stroke_fill=(255, 255, 255, 60))


def draw_subs(frame, t):
    """Word-by-word yellow subtitles."""
    cur = None
    for idx, kind, text, t0, t1 in SLOTS:
        if t0 <= t < t1 + 0.22:
            cur = (text, t0, t1)
    if cur is None:
        return
    text, t0, t1 = cur
    words = text.split()
    k = int(math.ceil(len(words) * min(1.0, (t - t0 + 0.02) / max(0.35, 0.88 * (t1 - t0)))))
    k = max(1, min(len(words), k))
    shown = " ".join(words[:k]).upper()
    f = ImageFont.truetype(F_SUB, 42)
    d = ImageDraw.Draw(frame)
    b = d.textbbox((0, 0), shown, font=f, stroke_width=5)
    tw = b[2] - b[0]
    x = (W - tw) / 2 - b[0]
    y = 1148 - b[1]
    d.text((x, y), shown, font=f, fill=YEL, stroke_width=5, stroke_fill=DARK)


def draw_pill(frame, sec):
    f = ImageFont.truetype(F_SUB, 26)
    d = ImageDraw.Draw(frame)
    txt = f"СЦЕНА {sec}"
    b = d.textbbox((0, 0), txt, font=f)
    w = b[2] - b[0] + 44
    d.rounded_rectangle([18, 26, 18 + w, 26 + 48], radius=24, fill=PINK)
    d.text((18 + 22 - b[0], 26 + 24 - (b[3] - b[1]) / 2 - b[1]), txt, font=f, fill=(255, 255, 255))


def draw_title(frame, t, assets):
    d = ImageDraw.Draw(frame)
    d.rounded_rectangle([60, 300, 660, 560], radius=34, fill=(255, 255, 255, 235))
    d.rounded_rectangle([60, 300, 660, 380], radius=34, fill=PINK)
    f1 = ImageFont.truetype(F_SUB, 64)
    f2 = ImageFont.truetype(F_SUB, 38)
    d.text((330, 318), "ЛИКА", font=f1, fill=(255, 255, 255), anchor="mt")
    d.text((330, 420), "1 КУРС — 19 ЛЕТ", font=f2, fill=DARK, anchor="mt")
    # drawn sparkles instead of glyphs
    for k in range(3):
        sx = 300 + k * 30
        sy = 508
        d.polygon([(sx, sy - 12), (sx + 5, sy - 5), (sx + 12, sy), (sx + 5, sy + 5), (sx, sy + 12), (sx - 5, sy + 5), (sx - 12, sy), (sx - 5, sy - 5)], fill=PINK)
    # character card sparkle
    for k in range(6):
        a = t * 1.4 + k * 1.05
        x = 360 + 260 * math.cos(a)
        y = 430 + 150 * math.sin(a * 1.3)
        r = 6 + 3 * math.sin(t * 5 + k)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 210, 63))


def draw_hatred(frame, t, ev, sc):
    u = min(1.0, max(0.0, (t - sc["s"]) / (sc["e"] - sc["s"])))
    pct = int(ev["v0"] + (ev["v1"] - ev["v0"]) * u)
    f = ImageFont.truetype(F_SUB, 30)
    d = ImageDraw.Draw(frame)
    d.text((360, 60), "НЕНАВИСТЬ", font=f, fill=PINK, anchor="mt")
    # bar
    x0, y0, x1, y1 = 160, 108, 560, 142
    d.rounded_rectangle([x0, y0, x1, y1], radius=17, fill=(255, 255, 255), outline=DARK, width=4)
    frac = pct / 100.0
    if frac > 0.02:
        d.rounded_rectangle([x0 + 5, y0 + 5, x0 + 5 + int((x1 - x0 - 10) * frac), y1 - 5], radius=13, fill=PINK)
    d.text((360, 158), f"{pct}%", font=f, fill=DARK, anchor="mt")


def draw_dist(frame, t, ev):
    val = ev["steps"][0][1]
    for st, v in ev["steps"]:
        if t >= st:
            val = v
    f = ImageFont.truetype(F_SUB, 54)
    d = ImageDraw.Draw(frame)
    d.text((46, 120), val, font=f, fill=PINK, stroke_width=4, stroke_fill=(255, 255, 255))
    # bottom red status bars
    for k in range(2):
        y0 = 1050 + k * 42
        d.rounded_rectangle([60, y0, 660, y0 + 26], radius=13, fill=(255, 255, 255), outline=DARK, width=3)
        for s in range(20):
            sx = 68 + s * 29
            if s < 17 - k * 4:
                d.rounded_rectangle([sx, y0 + 5, sx + 20, y0 + 21], radius=8, fill=(214, 62, 62))


def draw_timer(frame, t, ev, sc):
    u = min(1.0, max(0.0, (t - sc["s"]) / (sc["e"] - sc["s"])))
    secs = int(ev["s0"] + (ev["s1"] - ev["s0"]) * u)
    f = ImageFont.truetype(F_SUB, 30)
    d = ImageDraw.Draw(frame)
    d.rounded_rectangle([430, 26, 692, 130], radius=22, fill=(40, 32, 26, 210))
    d.text((561, 40), "НЕ ДЫШИТ", font=f, fill=(255, 210, 63), anchor="mt")
    d.text((561, 82), f"{secs} сек", font=f, fill=(255, 255, 255), anchor="mt")


def draw_big(frame, t, ev):
    s = 1.0 + 0.04 * math.sin(t * 4)
    f = ImageFont.truetype(F_SUB, int(92 * s))
    d = ImageDraw.Draw(frame)
    d.text((360, 330), ev["text"], font=f, fill=PINK, anchor="mm", stroke_width=10, stroke_fill=(255, 255, 255))


def draw_arrow(frame):
    d = ImageDraw.Draw(frame)
    pts = [(300, 660), (360, 660), (360, 630), (410, 682), (360, 734), (360, 704), (300, 704)]
    d.polygon(pts, fill=YEL, outline=DARK)


def draw_flash(frame, t, ev):
    u = (t - ev["on"]) / (ev["off"] - ev["on"])
    if 0 <= u <= 1:
        a = int(230 * (1 - u))
        ov = Image.new("RGBA", (W, H), (255, 255, 255, a))
        frame.alpha_composite(ov)


def draw_waves(frame, t, ev):
    """Mind-link pulsing rings around a character head."""
    d = ImageDraw.Draw(frame)
    cx, cy = ev["x"], ev["y"]
    for k in range(3):
        r = 60 + ((t * 60 + k * 55) % 165)
        a = int(max(0, 180 - r))
        col = (232, 84, 120, a)
        d.ellipse([cx - r, cy - r * 0.72, cx + r, cy + r * 0.72], outline=col, width=5)


def draw_icoburst(frame, t, ev):
    """Thought icons popping above a character (she thinks, he 'hears')."""
    d = ImageDraw.Draw(frame)
    cx, cy = ev["x"], ev["y"]
    u = t - ev["on"]
    icons = ["?", "!", "♥", "?"]
    for k, ic in enumerate(icons):
        tt = u - k * 1.15
        if tt < 0:
            continue
        pop = min(1.0, tt * 3.2)
        y = cy - 40 * tt + 8 * math.sin(tt * 3 + k)
        x = cx + (k - 1.5) * 86 + 10 * math.sin(tt * 2 + k)
        r = int(34 * pop)
        if r < 6:
            continue
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255), outline=PINK, width=5)
        f = ImageFont.truetype(F_SUB, int(r * 1.25))
        col = PINK if ic != "♥" else (230, 70, 90)
        d.text((x, y), ic, font=f, fill=col, anchor="mm")


def draw_mind(frame, t, ev):
    """Icons + rings above Nin in the lift (her thoughts in his head)."""
    draw_icoburst(frame, t, dict(on=ev["on"], off=ev["off"], x=ev["x"], y=ev["y"] - 120))
    draw_waves(frame, t, dict(x=ev["x"], y=ev["y"]))


def draw_thought(frame, t, ev, assets):
    if not (ev["on"] <= t < ev["off"]):
        return
    d = ImageDraw.Draw(frame)
    x, y = ev["x"], ev["y"]
    f = ImageFont.truetype(F_BUB, 33)
    text = ev["text"]
    b = d.textbbox((0, 0), text, font=f)
    tw = b[2] - b[0]
    box_w = tw + 190
    box_h = 110
    x0, y0 = x - box_w // 2, y - box_h // 2
    # cloud-ish rounded rect (pink tint)
    d.rounded_rectangle([x0 + 6, y0 + 9, x0 + box_w + 6, y0 + box_h + 9], radius=52, fill=(80, 60, 30, 70))
    d.rounded_rectangle([x0, y0, x0 + box_w, y0 + box_h], radius=52, fill=(255, 244, 248), outline=PINK, width=5)
    # avatar chip
    chip = assets.chip.resize((84, 84), Image.LANCZOS)
    frame.alpha_composite(chip, (x0 + 14, y0 + 13))
    d.rounded_rectangle([x0 + 12, y0 + 11, x0 + 100, y0 + 99], radius=14, outline=PINK, width=5)
    # small badge under chip
    d.ellipse([x0 + 42, y0 + 82, x0 + 70, y0 + 104], fill=PINK)
    d.text((x0 + 114, y0 + box_h // 2), text, font=f, fill=(120, 40, 70), anchor="lm")
    # tail dots
    for k in range(3):
        r = 12 - k * 3
        d.ellipse([x0 + 120 + k * 26, y0 + box_h + 12, x0 + 120 + k * 26 + r * 2, y0 + box_h + 12 + r * 2], fill=(255, 244, 248), outline=PINK, width=3)


def draw_speech(frame, t, ev):
    if not (ev["on"] <= t < ev["off"]):
        return
    d = ImageDraw.Draw(frame)
    x, y = ev["x"], ev["y"]
    f = ImageFont.truetype(F_BUB, 36)
    text = ev["text"]
    b = d.textbbox((0, 0), text, font=f)
    tw, th = b[2] - b[0], b[3] - b[1]
    pad = 26
    x0, y0 = x - tw // 2 - pad, y - th // 2 - pad
    x1, y1 = x + tw // 2 + pad, y + th // 2 + pad
    d.rounded_rectangle([x0 + 6, y0 + 9, x1 + 6, y1 + 9], radius=32, fill=(80, 60, 30, 70))
    d.rounded_rectangle([x0, y0, x1, y1], radius=32, fill=(255, 255, 255), outline=DARK, width=5)
    d.polygon([(x - 30, y1 - 2), (x + 6, y1 - 2), (x - 22, y1 + 52)], fill=(255, 255, 255), outline=DARK)
    d.text((x, y), text, font=f, fill=DARK, anchor="mm")


def draw_hearts(frame, t):
    d = ImageDraw.Draw(frame)
    rng = np.random.default_rng(5)
    for k in range(9):
        ph = rng.uniform(0, 6.28)
        x = 120 + (k * 79) % 520 + 18 * math.sin(t * 1.6 + ph)
        y = 980 - ((t * 70 + k * 133) % 720)
        s = 16 + 7 * math.sin(t * 2 + ph)
        col = (232, 96, 110)
        d.ellipse([x - s, y - s, x, y], fill=col)
        d.ellipse([x, y - s, x + s, y], fill=col)
        d.polygon([(x - s, y - s * 0.25), (x + s, y - s * 0.25), (x, y + s * 1.1)], fill=col)


def draw_photos(frame, t, assets):
    d = ImageDraw.Draw(frame)
    polas = [(120, 300), (330, 260), (500, 330)]
    faces = [assets.faces["lika_neutral"], assets.faces["nin_shock"], assets.faces["lika_blush"]]
    f = ImageFont.truetype(F_BUB, 26)
    for (px, py), face in zip(polas, faces):
        d.rounded_rectangle([px, py, px + 150, py + 190], radius=6, fill=(255, 253, 246), outline=(210, 200, 185), width=3)
        fw = 126
        fh = int(face.height * fw / face.width)
        mini = face.resize((fw, min(fh, 126)), Image.LANCZOS)
        frame.alpha_composite(mini, (px + 12, py + 12))
        d.text((px + 75, py + 162), "12 июля", font=f, fill=(120, 90, 90), anchor="mm")
    # string lights
    for k in range(16):
        x = 30 + k * 45
        y = 150 + 26 * math.sin(k * 0.8 + 0.6)
        r = 7
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 224, 130))
        if t % 1.0 < 0.5:
            d.ellipse([x - r - 3, y - r - 3, x + r + 3, y + r + 3], outline=(255, 240, 180), width=2)


def draw_split(frame, assets):
    """Left: Lika face close-up (lips still); right: Nin shock '?! '."""
    d = ImageDraw.Draw(frame)
    d.rectangle([0, 0, 356, H], fill=(252, 232, 238))
    d.rectangle([364, 0, W, H], fill=(238, 240, 250))
    face = assets.faces["lika_neutral"]
    fh = 720
    fw = int(face.width * fh / face.height)
    frame.alpha_composite(face.resize((fw, fh), Image.LANCZOS), (178 - fw // 2, 320))
    nf = assets.faces["nin_shock"]
    nh = 640
    nw = int(nf.width * nh / nf.height)
    frame.alpha_composite(nf.resize((nw, nh), Image.LANCZOS), (540 - nw // 2, 380))
    d.rectangle([356, 0, 364, H], fill=DARK)
    f = ImageFont.truetype(F_SUB, 64)
    d.text((540, 300), "?!", font=f, fill=PINK, anchor="mm", stroke_width=8, stroke_fill=(255, 255, 255))


def draw_endcard(frame, t):
    d = ImageDraw.Draw(frame)
    f1 = ImageFont.truetype(F_SUB, 54)
    f2 = ImageFont.truetype(F_SUB, 72)
    d.rounded_rectangle([60, 220, 660, 320], radius=28, fill=(255, 255, 255, 235))
    d.text((360, 246), "СЕРИЯ 2 — СКОРО", font=f1, fill=PINK, anchor="mt")
    d.text((360, 380), "А ТЫ БЫ", font=f2, fill=(255, 255, 255), anchor="mt", stroke_width=8, stroke_fill=DARK)
    d.text((360, 462), "ПРИЗНАЛСЯ?", font=f2, fill=(255, 255, 255), anchor="mt", stroke_width=8, stroke_fill=DARK)
    for k in range(8):
        a = t * 1.2 + k * 0.785
        x = 360 + 300 * math.cos(a)
        y = 430 + 160 * math.sin(a * 1.4)
        r = 7 + 4 * math.sin(t * 5 + k)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 210, 63))


def render_frame(t, assets):
    idx = scene_at(t)
    sc = SCENES[idx]
    frame = Image.new("RGBA", (W, H), (255, 255, 255, 255))

    # crossfade from previous scene
    if idx > 0 and t < sc["s"] + XF:
        a = smooth(min(1.0, max(0.0, (t - sc["s"]) / XF)))
        prev = SCENES[idx - 1]
        f_prev = Image.new("RGBA", (W, H), (255, 255, 255, 255))
        draw_bg(f_prev, prev, min(t, prev["e"]), assets)
        draw_chars(f_prev, prev, min(t, prev["e"] - 0.01), assets, walkers="walk" in [u["t"] for u in prev["ui"]])
        draw_bg(frame, sc, t, assets)
        draw_chars(frame, sc, t, assets, walkers="walk" in [u["t"] for u in sc["ui"]])
        frame = Image.blend(f_prev, frame, a)
    else:
        draw_bg(frame, sc, t, assets)
        draw_chars(frame, sc, t, assets, walkers="walk" in [u["t"] for u in sc["ui"]])

    # scene UI
    for ev in sc["ui"]:
        k = ev["t"]
        if k == "pill":
            draw_pill(frame, ev["sec"])
        elif k == "title":
            draw_title(frame, t, assets)
        elif k == "hatred":
            draw_hatred(frame, t, ev, sc)
        elif k == "dist":
            draw_dist(frame, t, ev)
        elif k == "timer":
            draw_timer(frame, t, ev, sc)
        elif k == "big":
            draw_big(frame, t, ev)
        elif k == "arrow":
            draw_arrow(frame)
        elif k == "flash":
            draw_flash(frame, t, ev)
        elif k == "waves":
            if ev["on"] <= t < ev["off"]:
                draw_waves(frame, t, ev)
        elif k == "icoburst":
            if ev["on"] <= t < ev["off"]:
                draw_icoburst(frame, t, ev)
        elif k == "mind":
            if ev["on"] <= t < ev["off"]:
                draw_mind(frame, t, ev)
        elif k == "thought":
            draw_thought(frame, t, ev, assets)
        elif k == "speech":
            draw_speech(frame, t, ev)
        elif k == "hearts":
            draw_hearts(frame, t)
        elif k == "photos":
            draw_photos(frame, t, assets)
        elif k == "split":
            draw_split(frame, assets)
        elif k == "endcard":
            draw_endcard(frame, t)

    draw_lips(frame, sc, t, assets)
    draw_subs(frame, t)
    draw_watermark(frame)

    # fades
    g = 1.0
    if t < 0.3:
        g = smooth(t / 0.3)
    if t > DUR - 0.4:
        g = smooth((DUR - t) / 0.4)
    out = frame.convert("RGB")
    if g < 1.0:
        out = Image.fromarray((np.array(out).astype(np.float32) * g).astype(np.uint8))
    return out


def main():
    os.makedirs("work/out", exist_ok=True)
    assets = Assets()
    ff = subprocess.check_output(
        ["python3", "-c", "import imageio_ffmpeg,sys; sys.stdout.write(imageio_ffmpeg.get_ffmpeg_exe())"]
    ).decode()
    enc = subprocess.Popen(
        [
            ff, "-y",
            "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
            "-i", AUDIO,
            "-map", "0:v:0", "-map", "1:a:0",
            "-c:v", "libx264", "-preset", "slow", "-crf", "18",
            "-pix_fmt", "yuv420p",
            "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
            "-profile:v", "high", "-level", "4.0",
            "-c:a", "aac", "-b:a", "192k",
            "-af", "apad", "-t", f"{DUR:.3f}",
            "-movflags", "+faststart",
            OUT,
        ],
        stdin=subprocess.PIPE,
    )
    for i in range(N_FRAMES):
        t = i / FPS
        enc.stdin.write(render_frame(t, assets).tobytes())
        if i % 200 == 0:
            print(f"frame {i}/{N_FRAMES}")
    enc.stdin.close()
    enc.wait()
    print("done", OUT, "rc", enc.returncode)


if __name__ == "__main__":
    main()
