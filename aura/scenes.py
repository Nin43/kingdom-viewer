#!/usr/bin/env python3
"""aura/scenes.py — 9 scenes, absolute timeline 0..37.82s. All drawing in device px (2x).

Storyboard (from reference 4_5831340951057992690.mp4):
  star      0.0-5.5   Sergey on road, «НОВАЯ ЗВЕЗДА!» + counter 356 000
  king      5.5-8.3   King of Aura, orange sky, arms crossed, 9 000 000
  rage      8.3-11.2  King red with rage, fists, shake
  billboard 11.2-14.5 announcement board pops in
  versus    14.5-20.5 split auras, counters, VS
  need      20.5-23.5 «НУЖНО 10 000 000», empty bar
  cta       23.5-30.5 night roof, action rows, aura grows/changes color
  laugh     30.5-33.2 King laughs, confused crowd
  fade      33.2-37.8 Sergey flickers away, red warning
"""
import math
import random
from PIL import Image, ImageDraw, ImageFilter
from art import (SS, W, H, layer, font, vgrad_img, radial_img, ellipse_shaded,
                 add_glow, Camera, clamp, lerp, lerp_pt, ease_out, ease_in,
                 ease_io, damped, shake_at, Part)
import set as S
import chars as C

GOLD = (255, 205, 60)
ORANGE = (255, 150, 50)
PINK = (255, 110, 180)
BLUE = (100, 180, 255)
GREEN = (130, 255, 150)
RED = (255, 70, 70)
VIOLET = (170, 120, 255)

SCENES = [
    ("star", 0.0, 5.5), ("king", 5.5, 8.3), ("rage", 8.3, 11.2),
    ("billboard", 11.2, 14.5), ("versus", 14.5, 20.5), ("need", 20.5, 23.5),
    ("cta", 23.5, 30.5), ("laugh", 30.5, 33.2), ("fade", 33.2, 37.82),
]

# audio SFX events (name, t) — consumed by make_audio.py
EVENTS = [
    ("pop", 0.35), ("count", 0.7), ("chime", 4.3),
    ("whoosh", 5.5), ("pop", 5.7), ("boom", 6.6),
    ("thunder", 8.4), ("rage_shake", 9.0), ("thunder", 10.2),
    ("whoosh", 11.2), ("boom", 11.35), ("chime", 12.6),
    ("swish", 14.55), ("boom", 14.7), ("pop", 15.0), ("count", 15.2),
    ("swish", 19.0), ("count", 19.2),
    ("thunder", 20.6), ("riser", 21.0),
    ("pop", 23.6), ("chime", 25.1), ("chime", 27.1), ("chime_up", 28.9),
    ("laugh", 30.6), ("laugh2", 31.6),
    ("heart", 33.4), ("glitch", 34.6), ("glitch", 36.0), ("outro", 37.0),
]


SIL_PAL = {k: (44, 48, 66) for k in
           ("skin", "hair", "top", "pants", "shoes", "accent", "eye")}


# ================================================================ ctx
class Ctx:
    """Prebuilt assets."""

    def __init__(self):
        self.bg_day = S.bg_suburb_day()
        self.bg_sunset = S.bg_suburb_sunset()
        self.bg_night = S.bg_suburb_night()
        self.bg_city = S.bg_city_night()
        self.sergey = C.sergey_parts()
        self.king = C.king_parts()
        self.sil = C.chibi_parts(SIL_PAL)          # crowd silhouettes
        self.board = Part(S.billboard(), (520, 330))
        self.bar_empty = S.progress_bar(1000, 0.036)
        self.aura_orange = C.aura_layer(760, 980, ORANGE, seed=1)
        self.aura_gold = C.aura_layer(820, 1040, GOLD, seed=2)
        self.aura_violet = C.aura_layer(820, 1040, VIOLET, seed=8)
        self.aura_pink = C.aura_layer(760, 980, PINK, seed=3)
        self.aura_blue = C.aura_layer(760, 980, BLUE, seed=4)
        self.aura_green = C.aura_layer(760, 980, GREEN, seed=5)
        self.aura_red = C.aura_layer(860, 1100, RED, seed=6, spikes=26, jitter=0.45)
        self.btn_like = S.action_button("ЛАЙК", "+10 АУРЫ", (250, 90, 110))
        self.btn_comment = S.action_button("КОММЕНТ", "+50 АУРЫ", (90, 160, 250))
        self.btn_share = S.action_button("ПЕРЕСЫЛКА", "+100 АУРЫ", (250, 180, 60))
        self.btn_sub = S.action_button("ПОДПИСКА", "+500 АУРЫ", (120, 220, 120))
        self.pill_star = S.pill("НОВАЯ ЗВЕЗДА!", (250, 90, 110), fs=72)
        self.pill_king = S.pill("КОРОЛЬ СИЯНИЯ", VIOLET, fs=72)
        self.pill_rage = S.pill("МОЙ СОПЕРНИК?!", (220, 40, 40), fs=72)
        self.pill_warn = S.pill("НИН ИСЧЕЗАЕТ!", (220, 40, 40), fs=64)
        self.lbl_need = S.label("ЧТОБЫ ПОБЕДИТЬ, НУЖНО", fs=68, fill=(255, 255, 255))
        self.lbl_haha = S.label("ХА-ХА-ХА!", fs=120, fill=(255, 230, 120))
        # VS badge
        img = layer(360, 360)
        d = ImageDraw.Draw(img)
        d.ellipse([20, 20, 340, 340], fill=(250, 250, 252, 255), outline=C.OUT, width=12)
        d.ellipse([44, 44, 316, 316], outline=(220, 60, 60, 255), width=10)
        d.text((180, 186), "VS", font=font(150, 900), fill=(220, 50, 50, 255), anchor="mm")
        self.vs_badge = Part(img, (180, 180))
        self._cam = {}

    def cam(self, name, **kw):
        if name not in self._cam:
            self._cam[name] = Camera(W, H, **kw)
        cam = self._cam[name]
        for k, v in kw.items():
            setattr(cam, k, v)
        return cam


# ---------------------------------------------------------------- helpers
def paste_center(world, img, pos, scale=1.0, alpha=255):
    if scale != 1.0:
        img = img.resize((max(1, int(img.size[0] * scale)),
                          max(1, int(img.size[1] * scale))), Image.LANCZOS)
    if alpha < 255:
        img = img.copy()
        img.putalpha(img.getchannel("A").point(lambda p: p * alpha // 255))
    world.alpha_composite(img, (int(pos[0] - img.size[0] / 2),
                                int(pos[1] - img.size[1] / 2)))


def pop_scale(t, t0, k=0.28):
    """Overshoot spring 0->1 after t0."""
    if t < t0:
        return 0.0
    p = clamp((t - t0) / 0.22)
    return ease_out(p, 2.0) * (1.0 + damped(t - t0, amp=0.3, decay=6.5, freq=13.0))


def counter_text(t, t0, target, dur=1.2):
    p = clamp((t - t0) / dur)
    v = int(target * ease_out(p, 2.2))
    return f"{v:,}".replace(",", " ")


def aura_pulse(world, aura, pos, t, base=1.0, speed=4.0, alpha=255):
    s = base * (1.0 + 0.045 * math.sin(t * speed))
    paste_center(world, aura, pos, scale=s, alpha=alpha)


def white_flash(img, t, t0, dur=0.22):
    p = (t - t0) / dur
    if 0 <= p <= 1:
        ov = layer(*img.size)
        ImageDraw.Draw(ov).rectangle([0, 0, *img.size], fill=(255, 255, 255, int(200 * (1 - p))))
        img.alpha_composite(ov)


# ================================================================ scenes
def sc_star(ctx, t):
    world = ctx.bg_day.copy()
    # aura + character, bouncing walk
    hop = abs(math.sin(t * 4.2)) * 26
    feet = (W * 0.5, 2050 - hop)
    pose = {"legL": 26 * math.sin(t * 4.2), "legR": -26 * math.sin(t * 4.2),
            "armL": -18 - 10 * math.sin(t * 4.2), "armR": 18 + 10 * math.sin(t * 4.2),
            "head": 2.5 * math.sin(t * 4.2 + 1)}
    aura_pulse(world, ctx.aura_orange, (feet[0], feet[1] - 620), t, base=1.0)
    C.draw_sergey(world, ctx.sergey, feet, 1.45, pose, False, "grin")
    C.sparkles(world, t, feet[0], feet[1] - 700, r=420, n=9, seed=11)
    if t > 1.2 and t < 4.6:
        C.confetti(world, t - 1.2, W * 0.5, 700, spread=620, n=30, seed=7)
    # star pill
    s = pop_scale(t, 0.3)
    if s > 0:
        ctx.pill_star.draw(world, (W * 0.5, 420), 0, s)
    # counter pill
    s2 = pop_scale(t, 0.7)
    if s2 > 0:
        pl = S.pill(counter_text(t, 0.7, 356000) + " АУРЫ", (255, 150, 50), fs=64)
        pl.draw(world, (W * 0.5, 640), 0, s2)
    cam = ctx.cam("star", zoom=lerp(1.0, 1.18, clamp(t / 5.5)), cx=0.5,
                  cy=lerp(0.52, 0.46, clamp(t / 5.5)))
    return cam.apply(world)


def sc_king(ctx, t):
    world = ctx.bg_sunset.copy()
    feet = (W * 0.5, 2120)
    aura_pulse(world, ctx.aura_violet, (feet[0], feet[1] - 640), t, base=1.25, speed=3.0)
    breathe = 2.0 * math.sin(t * 2.2)
    pose = {"armL": 62, "armR": -62, "head": -3 + breathe * 0.4}   # arms folded
    C.draw_king(world, ctx.king, feet, 1.55, pose, False, "smug")
    s = pop_scale(t, 5.65)
    if s > 0:
        ctx.pill_king.draw(world, (W * 0.5, 420), 0, s)
    s2 = pop_scale(t, 6.0)
    if s2 > 0:
        pl = S.pill(counter_text(t, 6.0, 9000000, 1.4) + " АУРЫ", VIOLET, fs=64)
        pl.draw(world, (W * 0.5, 640), 0, s2)
    cam = ctx.cam("king", zoom=lerp(1.0, 1.22, clamp((t - 5.5) / 2.8)), cx=0.5, cy=0.5)
    return cam.apply(world)


def sc_rage(ctx, t):
    world = ctx.bg_sunset.copy()
    # red pulse overlay
    p = 0.5 + 0.5 * math.sin(t * 7)
    ov = layer(W, H)
    ImageDraw.Draw(ov).rectangle([0, 0, W, H], fill=(220, 30, 30, int(46 + 30 * p)))
    world.alpha_composite(ov)
    feet = (W * 0.5, 2260)
    rage = clamp((t - 8.3) / 0.5)
    aura_pulse(world, ctx.aura_red, (feet[0], feet[1] - 660), t, base=1.3 + 0.1 * p,
               speed=9.0, alpha=int(120 + 120 * rage))
    pump = math.sin(t * 9) * 8
    pose = {"armL": -38 + pump, "armR": 38 - pump, "head": -6, "lean": 4}
    C.draw_king(world, ctx.king, feet, 1.75, pose, False, "angry", rage=rage)
    # anger mark near head
    d = ImageDraw.Draw(world)
    mx, my = feet[0] + 330, feet[1] - 1560
    for a in (45, 135, 225, 315):
        r = math.radians(a + 10 * math.sin(t * 9))
        d.line([mx + math.cos(r) * 26, my + math.sin(r) * 26,
                mx + math.cos(r) * 74, my + math.sin(r) * 74],
               fill=(235, 50, 50, 255), width=16)
    s = pop_scale(t, 8.35)
    if s > 0:
        ctx.pill_rage.draw(world, (W * 0.5, 380), 0, s)
    cam = ctx.cam("rage", zoom=1.32, cx=0.5, cy=0.42)
    cam.sx, cam.sy = shake_at(t, [(8.4, 26), (9.0, 20), (10.2, 24)])
    img = cam.apply(world)
    white_flash(img, t, 11.2 - 0.06, 0.12)
    return img


def sc_billboard(ctx, t):
    world = ctx.bg_day.copy()
    # small sergey & king silhouettes at bottom corners looking at the board
    C.draw_king(world, ctx.king, (W * 0.16, 2480), 0.8,
                {"armL": 62, "armR": -62}, False, "smug")
    C.draw_sergey(world, ctx.sergey, (W * 0.85, 2480), 0.8,
                  {"armL": -130, "armR": 10, "head": -4}, True, "smile")
    s = pop_scale(t, 11.3)
    if s > 0:
        ctx.board.draw(world, (W * 0.5, 1080), -2 + 2 * math.sin(t * 1.4), s)
    if 11.35 < t < 13.4:
        C.confetti(world, t - 11.35, W * 0.5, 500, spread=680, n=34, seed=9)
    cam = ctx.cam("board", zoom=lerp(1.3, 1.0, clamp((t - 11.2) / 1.2)), cx=0.5, cy=0.44)
    cam.sx, cam.sy = shake_at(t, [(11.35, 22)])
    img = cam.apply(world)
    white_flash(img, t, 11.2, 0.16)
    return img


def sc_versus(ctx, t):
    world = layer(W, H)
    # diagonal split: gold left / blue right
    left = vgrad_img(W, H, (196, 150, 250, 255), (120, 60, 190, 255))
    right = vgrad_img(W, H, (60, 90, 190, 255), (36, 40, 90, 255))
    mask = Image.new("L", (W, H), 0)
    md = ImageDraw.Draw(mask)
    md.polygon([(0, 0), (W * 0.56, 0), (W * 0.44, H), (0, H)], fill=255)
    world.paste(left, (0, 0), mask)
    world.paste(right, (0, 0), Image.eval(mask, lambda v: 255 - v))
    d = ImageDraw.Draw(world)
    d.line([(W * 0.56, -20), (W * 0.44, H + 20)], fill=(255, 255, 255, 255), width=16)
    d.line([(W * 0.56, -20), (W * 0.44, H + 20)], fill=(30, 26, 36, 255), width=5)
    # combatants
    kf = (W * 0.28, 2080)
    sf = (W * 0.74, 2080)
    aura_pulse(world, ctx.aura_violet, (kf[0], kf[1] - 560), t, base=1.1, speed=5.0)
    aura_pulse(world, ctx.aura_orange, (sf[0], sf[1] - 560), t, base=0.9, speed=5.5)
    C.draw_king(world, ctx.king, kf, 1.3, {"armL": 62, "armR": -62}, False, "smug")
    C.draw_sergey(world, ctx.sergey, sf, 1.2,
                  {"armL": -30, "armR": 30, "head": 2}, True, "worried")
    # VS badge
    s = pop_scale(t, 14.6)
    if s > 0:
        ctx.vs_badge.draw(world, (W * 0.5, 1230), 6 * math.sin(t * 3), s)
    # counters
    if t > 15.0:
        pl = S.pill(counter_text(t, 15.0, 9000000, 1.6), VIOLET, fs=56)
        pl.draw(world, (kf[0], 760), 0, pop_scale(t, 15.0))
    if t > 19.0:
        pl = S.pill(counter_text(t, 19.0, 356000, 1.2), ORANGE, fs=56)
        pl.draw(world, (sf[0], 760), 0, pop_scale(t, 19.0))
    # camera pans to whoever is being narrated
    if t < 18.8:
        cx, z = 0.34, 1.12
    else:
        cx, z = 0.68, 1.12
    cx = lerp(ctx.cam("versus").cx, cx, 0.12)
    cam = ctx.cam("versus", zoom=z, cx=cx, cy=0.46)
    cam.sx, cam.sy = shake_at(t, [(14.7, 24)])
    img = cam.apply(world)
    white_flash(img, t, 14.5, 0.16)
    return img


def sc_need(ctx, t):
    world = ctx.bg_night.copy()
    d = ImageDraw.Draw(world)
    # big label
    s = pop_scale(t, 20.6)
    if s > 0:
        ctx.lbl_need.draw(world, (W * 0.5, 620), 0, s)
        pl = S.pill("10 000 000 АУРЫ", GOLD, fg=(60, 44, 8), fs=88)
        pl.draw(world, (W * 0.5, 880), 0, s)
    # progress bar, nearly empty, pulsing red glow
    p = 0.5 + 0.5 * math.sin(t * 5)
    glow = layer(1100, 160)
    ImageDraw.Draw(glow).rounded_rectangle([10, 30, 1090, 130], radius=50,
                                           fill=(255, 60, 60, int(60 + 60 * p)))
    glow = glow.filter(ImageFilter.GaussianBlur(26))
    paste_center(world, glow, (W * 0.5, 1180))
    paste_center(world, ctx.bar_empty, (W * 0.5, 1180))
    lb = S.label("ВСЕГО 3,5%!", fs=80, fill=(255, 130, 130))
    lb.draw(world, (W * 0.5, 1320), 0, 1.0)
    # worried sergey (lower & smaller so the bar stays visible)
    feet = (W * 0.5, 2400)
    C.draw_sergey(world, ctx.sergey, feet, 1.05,
                  {"armL": -8, "armR": 8, "head": 4 + 2 * math.sin(t * 2)},
                  False, "worried")
    C.sparkles(world, t, W * 0.5, 1180, r=520, n=5, seed=21)
    cam = ctx.cam("need", zoom=lerp(1.12, 1.0, clamp((t - 20.5) / 1.5)), cx=0.5, cy=0.5)
    return cam.apply(world)


CTA_STEPS = [(23.5, "pink"), (25.0, "blue"), (27.0, "green"), (28.8, "gold")]


def sc_cta(ctx, t):
    world = ctx.bg_city.copy()
    feet = (W * 0.36, 2030)
    # aura evolves with each unlocked action
    stage = sum(1 for t0, _ in CTA_STEPS if t >= t0)
    auras = {"pink": ctx.aura_pink, "blue": ctx.aura_blue,
             "green": ctx.aura_green, "gold": ctx.aura_gold}
    cur = "pink"
    for t0, name in CTA_STEPS:
        if t >= t0:
            cur = name
    base = 0.7 + 0.14 * stage
    aura_pulse(world, auras[cur], (feet[0], feet[1] - 560), t, base=base, speed=5.5)
    mood = "worried" if stage == 0 else ("smile" if stage < 3 else "grin")
    cheer = clamp((t - 28.8) / 0.6)
    pose = {"armL": lerp(-16, -145, cheer), "armR": lerp(16, 145, cheer),
            "head": -3 * cheer}
    hop = abs(math.sin(t * 5)) * 30 * cheer
    C.draw_sergey(world, ctx.sergey, (feet[0], feet[1] - hop), 1.3, pose, False, mood)
    C.sparkles(world, t, feet[0], feet[1] - 700, r=400, n=8, seed=31)
    # action rows, popping in
    rows = [(ctx.btn_like, 23.55), (ctx.btn_comment, 25.05),
            (ctx.btn_share, 27.05), (ctx.btn_sub, 28.85)]
    for i, (btn, t0) in enumerate(rows):
        s = pop_scale(t, t0)
        if s > 0:
            paste_center(world, btn, (W * 0.60, 880 + i * 150), scale=s)
    if 28.85 < t < 30.4:
        C.confetti(world, t - 28.85, W * 0.5, 800, spread=700, n=36, seed=13)
    cam = ctx.cam("cta", zoom=1.06, cx=0.5, cy=0.5)
    cam.sx, cam.sy = shake_at(t, [(28.9, 14)])
    return cam.apply(world)


def sc_laugh(ctx, t):
    world = ctx.bg_sunset.copy()
    feet = (W * 0.5, 2090)
    aura_pulse(world, ctx.aura_violet, (feet[0], feet[1] - 620), t, base=1.2, speed=6)
    bob = abs(math.sin(t * 7)) * 24
    pose = {"armL": 48, "armR": -48, "head": -10 - 4 * math.sin(t * 7), "lean": -4}
    C.draw_king(world, ctx.king, (feet[0], feet[1] - bob), 1.55, pose, False, "laugh")
    # HA-HA-HA label pulsing
    s = pop_scale(t, 30.55)
    if s > 0:
        pulse = 1.0 + 0.1 * abs(math.sin(t * 7))
        ctx.lbl_haha.draw(world, (W * 0.5, 480), -4 + 8 * math.sin(t * 3.5), s * pulse)
    # confused crowd
    for i, x in enumerate((W * 0.2, W * 0.5, W * 0.8)):
        wob = math.sin(t * 3 + i * 2) * 4
        C.draw_chibi(world, ctx.sil, SIL_PAL, (x, 2520), 0.72,
                     {"armL": -10, "armR": 10, "head": wob}, False, "worried")
        q = S.label("?", fs=90, fill=(255, 255, 255))
        q.draw(world, (x + 90, 1880 + 30 * math.sin(t * 2 + i)), 10 * math.sin(t * 2 + i), 1.0)
    cam = ctx.cam("laugh", zoom=1.1, cx=0.5, cy=0.46)
    cam.sx, cam.sy = shake_at(t, [(30.6, 16)])
    return cam.apply(world)


def sc_fade(ctx, t):
    world = ctx.bg_night.copy()
    # flickering sergey on separate layer -> alpha
    guy = layer(W, H)
    feet = (W * 0.5, 2130)
    reach = clamp((t - 33.4) / 1.2)
    pose = {"armL": -14, "armR": lerp(20, 150, reach), "head": 6}
    C.draw_sergey(guy, ctx.sergey, feet, 1.4, pose, False, "sad")
    flick = 0.75 + 0.25 * math.sin(t * 13) * math.sin(t * 5.7)
    vanish = clamp((t - 33.4) / 4.0)
    alpha = int(255 * flick * (1 - 0.75 * vanish))
    if random.Random(int(t * 30)).random() < 0.12 * vanish:
        alpha = int(alpha * 0.25)          # glitch dropouts
    guy.putalpha(guy.getchannel("A").point(lambda p: p * max(0, alpha) // 255))
    world.alpha_composite(guy, (0, 0))
    # faint orange aura dying out
    aura_pulse(world, ctx.aura_orange, (feet[0], feet[1] - 600), t,
               base=0.9, speed=7, alpha=int(140 * (1 - vanish)))
    # red warning
    s = pop_scale(t, 33.35)
    if s > 0:
        blink = 1.0 if (t * 2.4) % 1 < 0.62 else 0.55
        ctx.pill_warn.draw(world, (W * 0.5, 430), 0, s, alpha=int(255 * blink))
    cam = ctx.cam("fade", zoom=lerp(1.05, 1.3, clamp((t - 33.2) / 4.6)), cx=0.5, cy=0.44)
    img = cam.apply(world)
    # fade to black
    p = clamp((t - 36.9) / 0.9)
    if p > 0:
        ov = Image.new("RGBA", img.size, (4, 4, 10, int(255 * ease_in(p))))
        img.alpha_composite(ov)
    return img


SCENE_FNS = {
    "star": sc_star, "king": sc_king, "rage": sc_rage, "billboard": sc_billboard,
    "versus": sc_versus, "need": sc_need, "cta": sc_cta, "laugh": sc_laugh,
    "fade": sc_fade,
}
