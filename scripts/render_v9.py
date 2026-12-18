# -*- coding: utf-8 -*-
"""render_v9.py — «Ферма деда» game-style reel (v9). Pixel panoramas + game HUD + subs."""
import json, math, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 720, 1280, 30
DUR = 43.0
NF = int(DUR * FPS)
OUT = "work/videos/kingdom_v9.mp4"
A = "work/assets9"
SC = json.load(open("work/memory/v9_scenes.json"))

F_SUB = ImageFont.truetype("work/fonts/NunitoExtraBold.ttf", 52)
F_SUB_S = ImageFont.truetype("work/fonts/NunitoExtraBold.ttf", 42)
F_HUD = ImageFont.truetype("work/fonts/RubikBold.ttf", 30)
F_TINY = ImageFont.truetype("work/fonts/RubikBold.ttf", 24)
F_TITLE = ImageFont.truetype("work/fonts/NunitoExtraBold.ttf", 58)
F_BIG = ImageFont.truetype("work/fonts/NunitoExtraBold.ttf", 88)
OUTLINE = (26, 18, 34)
GOLD = (255, 214, 80)
YEL = (255, 214, 63)
WHITE = (255, 255, 255)
RED = (232, 84, 72)
PINK = (255, 46, 99)
GREEN = (86, 196, 102)

PANS = {k: Image.open(f"{A}/{k}.png").convert("RGB") for k in
        ("pan_overgrown", "pan_restored", "card_title")}
SPR = {}
for n in ["nin_idle0", "nin_idle1", "nin_dig0", "nin_walk0", "nin_walk1", "nin_lantern0",
          "nin_happy0", "lika_idle0", "lika_idle1", "lika_wave0", "crop0", "crop1", "crop2"]:
    SPR[n] = Image.open(f"{A}/{n}.png").convert("RGBA")

def clamp(v, a, b): return max(a, min(b, v))
def lerp(a, b, u): return a + (b - a) * u

CAM = {  # (cx, cy, zoom) keyframes per scene id: start & end
    "title":     ((960, 1250, 1.00), (960, 1150, 1.08)),
    "overgrown": ((1050, 1080, 1.05), (820, 1020, 1.02)),
    "restore":   ((640, 1350, 1.10), (700, 1310, 1.06)),
    "preview":   ((820, 1000, 1.16), (940, 960, 1.02)),
    "aging":     ((520, 720, 1.02), (470, 640, 1.14)),
    "harvest":   ((620, 1500, 1.22), (760, 1450, 1.16)),
    "seasons":   ((1100, 1120, 1.04), (700, 1080, 1.06)),
    "counter":   ((940, 1020, 1.02), (940, 1020, 1.08)),
    "choice":    ((960, 980, 1.00), (960, 950, 1.03)),
    "visitors":  ((560, 900, 1.06), (620, 870, 1.12)),
    "cta":       ((940, 1000, 1.02), (940, 980, 1.06)),
    "end":       ((960, 1000, 1.00), (960, 940, 1.10)),
}

def cam_crop(scene_id, t, s, e, bg):
    k0, k1 = CAM.get(scene_id, ((960, 1800, 1.05), (960, 1800, 1.10)))
    u = clamp((t - s) / max(0.1, e - s), 0, 1)
    drift = math.sin(t * 0.7) * 18
    cx = lerp(k0[0], k1[0], u) + drift
    cy = lerp(k0[1], k1[1], u) + math.sin(t * 0.5 + 1) * 10
    z = lerp(k0[2], k1[2], u)
    pan = PANS[bg]
    vw, vh = int(W / z * (pan.width / (W * 2.6667))), 0  # placeholder
    # panorama is 1920x3414 for 720x1280 logical: scale factor 2.6667
    vw = int(W * 2.6667 / z)
    vh = int(H * 2.6667 / z)
    x0 = int(clamp(cx - vw / 2, 0, pan.width - vw))
    y0 = int(clamp(cy - vh / 2, 0, pan.height - vh))
    return pan.crop((x0, y0, x0 + vw, y0 + vh)).resize((W, H), Image.LANCZOS)

def sprite(name, x, y, sc=2.0):
    im = SPR[name]
    return im.resize((int(im.width * sc), int(im.height * sc)), Image.NEAREST), (int(x), int(y))

def draw_text(dr, xy, text, font, fill=WHITE, stroke=7, anchor="mm", stroke_fill=OUTLINE):
    dr.text(xy, text, font=font, fill=fill, anchor=anchor,
            stroke_width=stroke, stroke_fill=stroke_fill)

def hud_bar(dr, t):
    # month / year / money
    month = "АПРЕЛЬ"
    if t >= 17.7: month = "ИЮЛЬ"
    elif t >= 14.25: month = "ИЮНЬ"
    elif t >= 8.35: month = "МАЙ"
    year = "ГОД 2" if t >= 10.8 else "ГОД 1"
    money = 10000
    if t >= 20.5:
        money = int(lerp(10000, 1000000, clamp((t - 20.5) / 2.9, 0, 1)) // 100 * 100)
    if t >= 23.4: money = 1000000
    dr.rounded_rectangle([24, 22, 696, 86], 18, fill=(28, 24, 44), outline=WHITE, width=4)
    dr.rounded_rectangle([36, 32, 190, 76], 12, fill=(58, 50, 90))
    draw_text(dr, (113, 54), month, F_HUD, WHITE, stroke=0)
    dr.rounded_rectangle([202, 32, 320, 76], 12, fill=(58, 50, 90))
    draw_text(dr, (261, 54), year, F_HUD, GOLD, stroke=0)
    dr.rounded_rectangle([332, 32, 684, 76], 12, fill=(36, 84, 60))
    draw_text(dr, (508, 54), f"{money:,} ₽".replace(",", " "), F_HUD, GOLD, stroke=0)

def banner(dr, text, y=110, wmax=650, col=(255, 255, 255), tcol=RED):
    x0 = (W - wmax) // 2
    dr.rounded_rectangle([x0, y, x0 + wmax, y + 62], 16, fill=col, outline=OUTLINE, width=4)
    draw_text(dr, (W // 2, y + 31), text, F_HUD, tcol, stroke=0)

def money_pill(dr, x, y, text, sc=1.0, fill=PINK):
    w, h = int(300 * sc), int(64 * sc)
    dr.rounded_rectangle([x, y, x + w, y + h], int(16 * sc), fill=fill, outline=OUTLINE, width=4)
    draw_text(dr, (x + w // 2, y + h // 2), text, F_HUD, WHITE, stroke=0)

def subs(dr, slot, t):
    words = slot["text"].upper().split(" ")
    n = len(words)
    prog = (t - slot["t0"]) / max(0.2, 0.8 * (slot["t1"] - slot["t0"]))
    k = n if prog >= 1 else max(1, int(prog * n) + 1)
    px = 52 if len(slot["text"]) < 30 else 42
    font = F_SUB if px == 52 else F_SUB_S
    col = WHITE if slot["who"] == "n" else YEL
    shown = words[:k]
    line1, line2 = [], []
    acc = 0
    for w_ in shown:
        if acc < len(shown) / 2 or len(shown) == 1:
            line1.append(w_)
        else:
            line2.append(w_)
        acc += 1
    if not line2:
        draw_text(dr, (W // 2, 1020), " ".join(line1), font, col, stroke=8)
    else:
        draw_text(dr, (W // 2, 962), " ".join(line1), font, col, stroke=8)
        draw_text(dr, (W // 2, 1030), " ".join(line2), font, col, stroke=8)

def scene_image(scene, t):
    fx = scene["fx"]
    bg = scene["bg"]
    img = cam_crop(scene["id"], t, scene["s"], scene["e"], bg)
    if "crossfade" in fx:
        u = clamp((t - 5.8) / 1.4, 0, 1)
        u = math.floor(u * 8) / 8  # gamey stepped fade
        if u > 0:
            img2 = cam_crop("restore", t, scene["s"], scene["e"], "pan_restored")
            img = Image.blend(img, img2, u)
    if "flash_green" in fx and 6.95 <= t <= 7.25:
        g = Image.new("RGB", (W, H), (120, 220, 130))
        img = Image.blend(img, g, 0.45 * (1 - abs(t - 7.1) / 0.15))
    if "age_tint" in fx:
        u = clamp((t - 10.8) / 3.45, 0, 1)
        ov = Image.new("RGB", (W, H), (60, 44, 30))
        img = Image.blend(img, ov, 0.16 * u)
    if "dusk_tint" in fx:
        ov = Image.new("RGB", (W, H), (36, 30, 80))
        img = Image.blend(img, ov, 0.38)
    return img

def draw_sprites(dr, scene, t):
    fx = scene["fx"]
    bob = lambda: math.sin(2 * math.pi * t / 1.1) * 5
    if "nin_dig" in fx:
        sp, pos = sprite("nin_dig0", 290, 640 + bob(), 2.2)
    elif "nin_idle" in fx:
        n = "nin_idle1" if int(t * 2) % 2 else "nin_idle0"
        sp, pos = sprite(n, 300, 660 + bob(), 2.0)
    elif "nin_lika" in fx:
        n = "nin_idle1" if int(t * 2) % 2 else "nin_idle0"
        sp, pos = sprite(n, 210, 665 + bob(), 2.0)
    else:
        sp, pos = None, None
    if "visitors_walk" in fx:
        for i in range(3):
            n = f"nin_walk{int(t * 3 + i) % 2}"
            dx = (t * 90 + i * 170) % 760 - 60
            s2, p2 = sprite(n, dx, 700 + i * 26, 1.3)
            dr._image.paste(s2, p2, s2)
    if sp is not None:
        dr._image.paste(sp, pos, sp)
    if "lika_wave" in fx or "nin_lika" in fx:
        n = "lika_idle1" if int(t * 2 + 1) % 2 else "lika_idle0"
        if "lika_wave" in fx:
            n = "lika_wave0"
        sp2, pos2 = sprite(n, 430, 668 + bob() * 0.8, 2.0)
        dr._image.paste(sp2, pos2, sp2)
    if "crops_grow" in fx or "crops_gold" in fx:
        stage = 2 if "crops_gold" in fx else min(2, int(clamp((t - 14.25) / 3.0, 0, 1) * 3))
        for i in range(9):
            sp3, pos3 = sprite(f"crop{stage}", 90 + i * 62, 760 - (i % 3) * 24, 3.0)
            dr._image.paste(sp3, pos3, sp3)

def fx_overlays(dr, scene, t):
    fx = scene["fx"]
    if "title_text" in fx:
        draw_text(dr, (W // 2, 330), "ПРЕДСТАВЬ:", F_TITLE, RED, stroke=9)
        draw_text(dr, (W // 2, 400), "ТЕБЕ ДОСТАЛАСЬ", F_TITLE, RED, stroke=9)
        draw_text(dr, (W // 2, 480), "ФЕРМА ДЕДА", F_BIG, GOLD, stroke=10)
    if "banner_task" in fx:
        banner(dr, "ЗАДАЧА: БИЗНЕС НА 1 000 000 ₽ ЗА ГОД", y=560, wmax=660)
    if "hud" in fx or scene["id"] not in ("title",):
        if scene["id"] != "title":
            hud_bar(dr, t)
    if "banner_restore" in fx:
        banner(dr, "ЗАДАЧА: ВОССТАНОВИТЬ ЕЁ", y=110)
    if "banner_harvest" in fx:
        banner(dr, "ЗАДАЧА: ВЫРАСТИТЬ УРОЖАЙ", y=110, col=(224, 250, 220), tcol=(30, 120, 60))
    if "money_preview" in fx:
        s = 1 + 0.05 * math.sin(t * 6)
        money_pill(dr, 210, 330, "🎯 1 000 000 ₽", sc=s * 1.25, fill=PINK)
        draw_text(dr, (W // 2, 470), "В КОНЦЕ ГОДА", F_HUD, WHITE, stroke=6)
    if "sparkle" in fx:
        rnd = np.random.RandomState(11)
        for i in range(8):
            sx, sy = int(rnd.rand() * W), int(rnd.rand() * H * 0.7)
            ph = (t * 2 + i * 0.5) % 1.4
            s = 6 + 12 * math.sin(ph * 2.2)
            if s > 4:
                dr.line([sx - s, sy, sx + s, sy], fill=WHITE, width=3)
                dr.line([sx, sy - s, sx, sy + s], fill=WHITE, width=3)
    if "year_flip" in fx:
        money_pill(dr, 460, 240, "ГОД 2", sc=1.0, fill=(58, 50, 90))
    if "panel_week" in fx:
        dr.rounded_rectangle([380, 250, 690, 340], 16, fill=WHITE, outline=OUTLINE, width=4)
        draw_text(dr, (535, 280), "НЕДЕЛЯ 1", F_HUD, (30, 120, 60), stroke=0)
        draw_text(dr, (535, 315), "УРОЖАЙ РАСТЁТ", F_TINY, OUTLINE, stroke=0)
    if "sun_rain" in fx:
        cx, cy = 120, 220
        if int((t - 17.7) / 1.4) % 2 == 0:
            dr.ellipse([cx - 34, cy - 34, cx + 34, cy + 34], fill=(255, 220, 90))
            for a in range(8):
                an = a * math.pi / 4 + t
                dr.line([cx + math.cos(an) * 42, cy + math.sin(an) * 42,
                         cx + math.cos(an) * 58, cy + math.sin(an) * 58], fill=(255, 220, 90), width=5)
        else:
            dr.ellipse([cx - 40, cy - 20, cx + 40, cy + 22], fill=(230, 236, 246))
            for i in range(5):
                x = cx - 28 + i * 14
                y = cy + 30 + int((t * 160 + i * 37) % 46)
                dr.line([x, y, x - 4, y + 16], fill=(120, 170, 240), width=4)
    if "money_big_tick" in fx:
        money = int(lerp(10000, 1000000, clamp((t - 20.5) / 2.9, 0, 1)) // 100 * 100)
        dr.rounded_rectangle([110, 420, 610, 560], 22, fill=(28, 24, 44), outline=GOLD, width=5)
        draw_text(dr, (W // 2, 490), f"{money:,} ₽".replace(",", " "), F_BIG, GOLD, stroke=6)
    if "panels_rent_sell" in fx:
        for i, (lab, col) in enumerate((("СДАТЬ В АРЕНДУ", (255, 196, 70)), ("ПРОДАТЬ", (110, 200, 130)))):
            x0 = 40 + i * 350
            dr.rounded_rectangle([x0, 330, x0 + 300, 560], 18, fill=col, outline=OUTLINE, width=5)
            dr.rectangle([x0 + 70, 380, x0 + 230, 500], fill=(240, 226, 196))
            dr.polygon([(x0 + 60, 382), (x0 + 150, 320), (x0 + 240, 382)], fill=RED)
            draw_text(dr, (x0 + 150, 535), lab, F_TINY, OUTLINE, stroke=0)
    if "sign_open" in fx:
        dr.rectangle([250, 200, 470, 262], fill=(120, 84, 58))
        dr.rectangle([250, 200, 470, 206], fill=(150, 110, 78))
        draw_text(dr, (360, 231), "ОТКРЫТО", F_HUD, (255, 240, 190), stroke=0)
    if "coins" in fx:
        rnd = np.random.RandomState(5)
        for i in range(6):
            x = 120 + ((t * 120 + i * 133) % 520)
            y = 620 + math.sin(t * 2 + i) * 30 - i * 22
            draw_text(dr, (x, y), "+10 000₽", F_TINY, GOLD, stroke=5)
    if "cta_comment" in fx:
        s = 1 + 0.03 * math.sin(t * 5)
        wmax = int(620 * s)
        x0 = (W - wmax) // 2
        dr.rounded_rectangle([x0, 420, x0 + wmax, 520], 26, fill=GOLD, outline=OUTLINE, width=5)
        draw_text(dr, (W // 2, 470), "ПИШИ В КОММЕНТАРИЯХ", F_HUD, OUTLINE, stroke=0)
        draw_text(dr, (W // 2, 560), "КАК РЕШИШЬ", F_HUD, WHITE, stroke=6)
    if "money_final" in fx:
        u = clamp((t - 32.4) / 0.5, 0, 1)
        draw_text(dr, (W // 2, 300), "БИЗНЕС НА", F_TITLE, WHITE, stroke=9)
        draw_text(dr, (W // 2, 400), "1 000 000 ₽", F_BIG, GOLD, stroke=10)
    if "panel_business" in fx and t > 34:
        money_pill(dr, 190, 560, "СЧЁТ ЗА ГОД: 1 000 000 ₽", sc=1.15, fill=(36, 84, 60))
    if "coin_burst" in fx:
        rnd = np.random.RandomState(23)
        for i in range(14):
            an = rnd.rand() * 2 * math.pi
            rr = (t - 32.4) * 320 * (0.5 + rnd.rand())
            x = W / 2 + math.cos(an) * rr
            y = 430 + math.sin(an) * rr * 1.3
            dr.ellipse([x - 12, y - 12, x + 12, y + 12], fill=GOLD, outline=(180, 140, 40), width=3)
    if "fade_out" in fx and t > 41.4:
        a = clamp((t - 41.4) / 1.6, 0, 1)
        ov = Image.new("RGB", (W, H), (12, 10, 22))
        blended = Image.blend(dr._image.convert("RGB"), ov, a)
        dr._image.paste(blended.convert("RGBA"))
    if "sign10" in fx:
        pass  # drawn in panorama

def find_scene(t):
    for sc in SC["scenes"]:
        if sc["s"] <= t < sc["e"]:
            return sc
    return SC["scenes"][-1]

def render():
    from imageio_ffmpeg import get_ffmpeg_exe
    FF = get_ffmpeg_exe()
    cmd = [FF, "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
           "-r", str(FPS), "-i", "-", "-i", "work/audio/audio10.wav",
           "-c:v", "libx264", "-preset", "medium", "-crf", "18",
           "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", OUT]
    pr = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for fi in range(NF):
        t = fi / FPS
        sc = find_scene(t)
        img = scene_image(sc, t).convert("RGBA")
        dr = ImageDraw.Draw(img)
        draw_sprites(dr, sc, t)
        fx_overlays(dr, sc, t)
        for slot in SC["slots"]:
            if slot["t0"] <= t < slot["t1"]:
                subs(dr, slot, t)
        # watermark
        dr.text((700, 1252), "[Nin]", font=F_TINY, fill=(255, 255, 255, 190), anchor="rs")
        pr.stdin.write(img.convert("RGB").tobytes())
        if fi % 120 == 0:
            print("frame", fi, flush=True)
    pr.stdin.close(); pr.wait()
    import os
    print("done", OUT, os.path.getsize(OUT))

if __name__ == "__main__":
    render()
