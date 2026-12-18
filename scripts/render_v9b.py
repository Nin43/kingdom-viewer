# -*- coding: utf-8 -*-
"""render_v9b.py — «Ферма деда» FULL version (v9b): all original beats, smooth art, Nin hero."""
import json, math, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 720, 1280, 30
SC = json.load(open("work/memory/v9b_scenes.json"))
DUR = SC["dur"]
NF = int(DUR * FPS)
OUT = "work/videos/kingdom_v9_full.mp4"
A = "work/assets9"

FB = lambda s: ImageFont.truetype("work/fonts/NunitoExtraBold.ttf", s)
FR = lambda s: ImageFont.truetype("work/fonts/RubikBold.ttf", s)
F_SUB, F_SUB_S = FB(50), FB(40)
F_HUD, F_TINY, F_MICRO = FR(28), FR(22), FR(17)
F_TITLE, F_BIG, F_MED = FB(56), FB(84), FB(40)
OUTL = (26, 18, 34)
GOLD = (255, 214, 80)
YEL = (255, 214, 63)
WHT = (255, 255, 255)
RED = (216, 80, 63)
PINK = (255, 46, 99)
GRN = (47, 158, 68)
CREAM = (250, 243, 224)

PANS = {k: Image.open(f"{A}/{k}.png").convert("RGB") for k in
        ("pan_overgrown", "pan_restored", "pan_night", "card_title")}
NIN = Image.open(f"work/assets8/spr_nin_stand_smile.png").convert("RGBA")
NIN2 = Image.open(f"work/assets8/spr_nin_stand_neutral.png").convert("RGBA")
PSC = 2.6667  # panorama px per screen px at zoom 1 (1920/720)

def clamp(v, a, b): return max(a, min(b, v))
def lerp(a, b, u): return a + (b - a) * u

CAM = {
    "title":     ((960, 1500, 1.00), (960, 1420, 1.07)),
    "wide":      ((1000, 1150, 1.02), (820, 1100, 1.06)),
    "goal":      ((360, 780, 1.22), (420, 740, 1.14)),
    "million":   ((880, 1120, 1.02), (940, 1080, 1.06)),
    "pocket":    ((900, 1250, 1.10), (900, 1220, 1.12)),
    "house_brk": ((330, 760, 1.30), (390, 730, 1.22)),
    "cleanup":   ((760, 1500, 1.06), (620, 1420, 1.10)),
    "cleanup2":  ((560, 1350, 1.12), (700, 1300, 1.08)),
    "chickens":  ((920, 1250, 1.14), (840, 1200, 1.10)),
    "coop":      ((720, 1180, 1.24), (680, 1140, 1.18)),
    "eggs":      ((620, 1450, 1.16), (620, 1420, 1.12)),
    "stand":     ((330, 1560, 1.26), (380, 1520, 1.18)),
    "may":       ((880, 1280, 1.04), (700, 1220, 1.10)),
    "night":     ((700, 1150, 1.10), (620, 1100, 1.16)),
    "fence":     ((640, 1120, 1.14), (700, 1080, 1.10)),
    "june":      ((880, 1180, 1.02), (940, 1140, 1.06)),
    "choice":    ((820, 1200, 1.00), (880, 1170, 1.03)),
    "choice_t":  ((860, 1180, 1.02), (860, 1160, 1.05)),
    "cta":       ((880, 1160, 1.02), (880, 1140, 1.07)),
}

def cam_crop(sid, t, s, e, bg):
    k0, k1 = CAM.get(sid, ((900, 1150, 1.05), (900, 1150, 1.10)))
    u = clamp((t - s) / max(0.1, e - s), 0, 1)
    cx = lerp(k0[0], k1[0], u) + math.sin(t * 0.7) * 16
    cy = lerp(k0[1], k1[1], u) + math.sin(t * 0.5 + 1) * 9
    z = lerp(k0[2], k1[2], u)
    pan = PANS[bg]
    vw, vh = int(W * PSC / z), int(H * PSC / z)
    x0 = int(clamp(cx - vw / 2, 0, pan.width - vw))
    y0 = int(clamp(cy - vh / 2, 0, pan.height - vh))
    return pan.crop((x0, y0, x0 + vw, y0 + vh)).resize((W, H), Image.LANCZOS)

def draw_text(d, xy, text, font, fill=WHT, stroke=7, anchor="mm", sfill=OUTL):
    d.text(xy, text, font=font, fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=sfill)

def hud(d, t):
    month, mon_col = "АПРЕЛЬ", (120, 190, 240)
    if t >= 56.3: month, mon_col = "ИЮНЬ", GOLD
    elif t >= 42.4: month, mon_col = "МАЙ", (255, 170, 200)
    money = 10000
    if t >= 59.8: money = 15000
    elif t >= 25.5: money = 6500
    kury = 0
    if t >= 48.2: kury = 7
    elif t >= 25.5: kury = 10
    eggs = 8 if t >= 34.0 else 0
    d.rounded_rectangle([18, 16, 702, 76], 14, fill=CREAM, outline=OUTL, width=3)
    boxes = [(24, "МЕСЯЦ", month, mon_col), (196, "ДЕНЬГИ", f"{money:,} ₽".replace(",", " "), (210, 160, 40)),
             (392, "КУРЫ", str(kury), (180, 120, 60)), (520, "ЯЙЦА/ДЕНЬ", str(eggs), (180, 120, 60))]
    for bx, lab, val, col in boxes:
        d.rounded_rectangle([bx, 22, bx + (164 if bx < 392 else 120), 70], 10, fill=WHT, outline=(210, 198, 170), width=2)
        d.text((bx + 10, 26), lab, font=F_MICRO, fill=(150, 130, 100))
        d.text((bx + 10, 44), val, font=F_TINY, fill=col)
    # progress bar «ДО МИЛЛИОНА»
    d.rounded_rectangle([18, 80, 702, 104], 10, fill=WHT, outline=(210, 198, 170), width=2)
    d.text((30, 83), "ДО МИЛЛИОНА", font=F_MICRO, fill=(120, 100, 70))
    frac = money / 1000000
    d.rounded_rectangle([170, 86, 170 + int(400 * max(0.012, frac)), 98], 6, fill=(120, 210, 120))
    d.text((690, 83), f"{money:,} / 1 000 000 ₽".replace(",", " "), font=F_MICRO, fill=(120, 100, 70), anchor="ra")

def pill(d, cx, y, text, col=(255, 255, 255), tcol=OUTL, w=None, f=F_HUD, h=58):
    w = w or int(len(text) * 17 + 60)
    x0 = cx - w // 2
    d.rounded_rectangle([x0, y, x0 + w, y + h], h // 2, fill=col, outline=OUTL, width=4)
    draw_text(d, (cx, y + h // 2), text, f, tcol, stroke=0)

def banner(d, text, y=116, col=WHT, tcol=(180, 60, 40), w=640, f=F_HUD):
    pill(d, W // 2, y, text, col, tcol, w=w, h=56, f=f)

def sub_words(d, slot, t, accent=None):
    words = slot["text"].upper().split(" ")
    n = len(words)
    if slot.get("vo"):
        prog = (t - slot["t0"]) / max(0.2, 0.8 * (slot["t1"] - slot["t0"]))
    else:
        prog = (t - slot["t0"]) / max(0.2, 0.85 * (slot["t1"] - slot["t0"]))
    k = n if prog >= 1 else max(1, int(prog * n) + 1)
    shown = words[:k]
    # choose font size that fits into <=3 lines of width 640
    for px in (50, 40, 32, 26):
        font = FB(px)
        lines, cur = [], []
        for wd in shown:
            trial = " ".join(cur + [wd])
            if d.textlength(trial, font=font) > 640 and cur:
                lines.append(cur); cur = [wd]
            else:
                cur.append(wd)
        if cur: lines.append(cur)
        if len(lines) <= 3 or px == 26:
            break
    acc = set(slot.get("hl") or [])
    lh = int(px * 1.18)
    y0 = 1075 - len(lines) * lh
    for li, line in enumerate(lines):
        y = y0 + li * lh
        ws = [d.textlength(wd, font=font) for wd in line]
        total = sum(ws) + 12 * (len(line) - 1)
        cx = (W - total) / 2
        for wi, wd in enumerate(line):
            up = wd.upper().strip("«».,:!?—-")
            col = YEL if up in acc else WHT
            d.text((cx, y), wd, font=font, fill=col, anchor="lm",
                   stroke_width=8, stroke_fill=OUTL)
            cx += ws[wi] + 12

def sprite_nin(d, x, y, h=300, t=0, neutral=False):
    img = NIN2 if neutral else NIN
    w = int(img.width * h / img.height)
    bob = math.sin(2 * math.pi * t / 1.1) * 5
    im = img.resize((w, int(h)), Image.LANCZOS)
    d._image.paste(im, (int(x), int(y + bob)), im)

def scene_bg(sc, t):
    fx = sc["fx"]
    bg = sc["bg"]
    img = cam_crop(sc["id"], t, sc["s"], sc["e"], bg)
    if "goal_flash" in fx:
        u = clamp((t - sc["s"] - 0.9) / 0.5, 0, 1)
        if u < 1:
            g = Image.new("RGB", (W, H), (140, 230, 150))
            img = Image.blend(img, g, 0.5 * (1 - abs(u * 2 - 1)))
    if "crossfade" in fx:
        u = clamp((t - sc["s"] - 0.6) / 1.2, 0, 1)
        u = math.floor(u * 8) / 8
        if u > 0:
            img2 = cam_crop(sc["id"], t, sc["s"], sc["e"], "pan_restored")
            img = Image.blend(img, img2, u)
    if "sepia_edge" in fx:
        u = clamp((t - sc["s"]) / 0.8, 0, 1) * 0.35
        sep = Image.new("RGB", (W, H), (214, 180, 140))
        img = Image.blend(img, sep, u)
    return img

def smoke(d, t, s):
    rnd = np.random.RandomState(7)
    for i in range(7):
        ph = ((t - s) * 0.5 + i * 0.37) % 1.0
        x = 120 + rnd.rand() * 500
        y = 620 + rnd.rand() * 320 - ph * 160
        r = 14 + ph * 30
        a = int(180 * (1 - ph))
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255))

def fox(d, x, y, s=1.0):
    d.ellipse([x, y + 26*s, x + 92*s, y + 74*s], fill=(224, 123, 57))
    d.polygon([(x + 74*s, y + 34*s), (x + 108*s, y + 8*s), (x + 100*s, y + 48*s)], fill=(224, 123, 57))
    d.polygon([(x + 78*s, y + 18*s), (x + 88*s, y + 2*s), (x + 94*s, y + 22*s)], fill=(194, 101, 42))
    d.ellipse([x + 78*s, y + 26*s, x + 86*s, y + 34*s], fill=OUTL)
    d.polygon([(x, y + 40*s), (x - 34*s, y + 20*s), (x + 6*s, y + 62*s)], fill=(224, 123, 57))
    d.ellipse([x - 36*s, y + 12*s, x - 16*s, y + 32*s], fill=(250, 240, 230))

def chicken(d, x, y, s=1.0):
    d.ellipse([x, y, x + 34*s, y + 26*s], fill=WHT)
    d.ellipse([x + 22*s, y - 16*s, x + 44*s, y + 6*s], fill=WHT)
    d.polygon([(x + 40*s, y - 8*s), (x + 52*s, y - 3*s), (x + 40*s, y + 1*s)], fill=GOLD)
    d.ellipse([x + 28*s, y - 18*s, x + 36*s, y - 12*s], fill=RED)
    d.ellipse([x + 26*s, y - 8*s, x + 31*s, y - 3*s], fill=OUTL)

def person(d, x, y, col, s=1.0):
    d.ellipse([x, y, x + 30*s, y + 30*s], fill=(255, 217, 178))
    d.rounded_rectangle([x + 2*s, y + 32*s, x + 28*s, y + 78*s], 8*s, fill=col)
    d.rounded_rectangle([x + 6*s, y + 78*s, x + 13*s, y + 110*s], 4*s, fill=(60, 70, 120))
    d.rounded_rectangle([x + 17*s, y + 78*s, x + 24*s, y + 110*s], 4*s, fill=(60, 70, 120))

def fx_draw(d, sc, t):
    fx = sc["fx"]
    tt = t - sc["s"]
    if "title_card" in fx:
        d.rounded_rectangle([40, 240, 680, 420], 20, fill=(255, 210, 60), outline=OUTL, width=5)
        draw_text(d, (360, 292), "ПРЕДСТАВЬ:", F_TITLE, (216, 60, 40), stroke=6)
        draw_text(d, (360, 348), "ТЕБЕ ДОСТАЛАСЬ", F_TITLE, OUTL, stroke=0)
        draw_text(d, (360, 402), "ФЕРМА ДЕДА", F_TITLE, (60, 140, 60), stroke=0)
        d.rounded_rectangle([90, 450, 630, 540], 16, fill=WHT, outline=OUTL, width=5)
        draw_text(d, (360, 478), "ЗАДАЧА: ФЕРМА → БИЗНЕС", F_TINY, (180, 60, 40), stroke=0)
        draw_text(d, (360, 514), "НА 1 000 000 ₽ ЗА ГОД", F_HUD, (216, 60, 40), stroke=0)
        d.text((640, 700), "Апрель 2015", font=F_TINY, fill=(140, 115, 85), anchor="ra")
        return
    hud(d, t)
    if "banner_task" in fx:
        banner(d, "ЗАДАЧА: ФЕРМА → БИЗНЕС НА 1 000 000 ₽ ЗА ГОД", y=112, w=680, f=F_TINY)
    if "sign10" in fx:
        d.rectangle([250, 190, 470, 260], fill=CREAM, outline=(140, 110, 80), width=5)
        draw_text(d, (360, 225), "10 ЛЕТ", F_HUD, (120, 90, 60), stroke=0)
        d.line([300, 260, 290, 330], fill=(120, 90, 60), width=8)
        d.line([420, 260, 430, 330], fill=(120, 90, 60), width=8)
    if "banner_restore" in fx:
        banner(d, "ЗАДАЧА: ВОССТАНОВИТЬ", y=120, col=(250, 220, 120), tcol=(150, 60, 40), w=520)
    if "panel_1m" in fx:
        a = clamp(tt / 0.5, 0, 1)
        d.rounded_rectangle([60, 330, 660, 500], 22, fill=(240, 255, 240), outline=(120, 190, 120), width=5)
        draw_text(d, (360, 385), "БИЗНЕС НА", F_TITLE, (120, 170, 110), stroke=0)
        draw_text(d, (360, 455), "1 000 000 ₽", F_BIG, (70, 150, 70), stroke=0)
    if "pill_vsyo" in fx:
        s = 1 + 0.05 * math.sin(t * 5)
        pill(d, 360, 300, "ВСЕГО 10 000 ₽", (255, 235, 180), (150, 100, 40), w=int(420 * s), f=F_MED, h=int(72 * s))
    if "hl_windows" in fx:
        ph = 0.5 + 0.5 * math.sin(t * 6)
        col = (255, 60, 40) if ph > 0.5 else (255, 120, 90)
        for bx in (120, 420):
            d.rounded_rectangle([bx, 420, bx + 200, 540], 12, outline=col, width=7)
    if "banner_week" in fx:
        pill(d, 360, 120, "НЕДЕЛЯ 1: УБОРКА", (255, 255, 255), (60, 130, 60), w=520)
    if "clean_bar" in fx:
        pct = int(clamp((t - sc["s"]) / max(0.1, sc["e"] - sc["s"]), 0, 1) * 62)
        day = 1 + int(clamp((t - sc["s"]) / max(0.1, sc["e"] - sc["s"]), 0, 1) * 6)
        d.rounded_rectangle([24, 190, 340, 232], 10, fill=WHT, outline=(210, 198, 170), width=3)
        d.text((36, 196), "ЧИСТОТА", font=F_TINY, fill=(120, 100, 70))
        d.rounded_rectangle([140, 200, 140 + int(180 * pct / 100), 222], 8, fill=(110, 205, 110))
        d.text((330, 198), f"{pct}%", font=F_TINY, fill=(90, 150, 70), anchor="ra")
        pill(d, 590, 190, f"ДЕНЬ {day}", (255, 240, 200), (150, 110, 50), w=170, f=F_TINY, h=44)
    if "smoke" in fx:
        smoke(d, t, sc["s"])
    if "chicken_num" in fx:
        for i, (cx, cy) in enumerate([(220, 640), (320, 700), (420, 660), (520, 720), (260, 780)]):
            chicken(d, cx, cy, 1.4)
            d.ellipse([cx + 40, cy - 34, cx + 76, cy + 2], fill=(60, 170, 90))
            draw_text(d, (cx + 58, cy - 16), str(i + 1), F_TINY, WHT, stroke=0)
    if "pill_minus3500" in fx:
        s = 1 + 0.06 * math.sin(t * 6)
        pill(d, 360, 300, "−3 500 ₽", (255, 210, 200), (190, 60, 50), w=int(300 * s), f=F_MED, h=int(70 * s))
    if "coop_build" in fx:
        n = int(clamp(tt / 1.2, 0, 1) * 3)
        d.rounded_rectangle([420, 700, 660, 860], 10, fill=(185, 140, 92) if n >= 1 else (150, 120, 90), outline=(110, 76, 48), width=5)
        if n >= 2:
            d.polygon([(400, 710), (540, 630), (680, 710)], fill=(180, 84, 66))
        if n >= 3:
            d.rounded_rectangle([500, 760, 580, 860], 8, fill=(110, 76, 48))
    if "besplatno" in fx:
        d.save = None
        ph = 0.5 + 0.5 * math.sin(t * 4)
        d.rectangle([230, 260, 490, 330], fill=(60, 170, 90))
        d.rectangle([230, 260, 490, 330], outline=WHT, width=6)
        draw_text(d, (360, 295), "БЕСПЛАТНО", F_HUD, WHT, stroke=0)
        rnd = np.random.RandomState(3)
        for i in range(8):
            sx, sy = 180 + rnd.rand() * 380, 220 + rnd.rand() * 260
            s = 6 + 10 * abs(math.sin(t * 2 + i))
            d.line([sx - s, sy, sx + s, sy], fill=WHT, width=3)
            d.line([sx, sy - s, sx, sy + s], fill=WHT, width=3)
    if "egg_basket" in fx:
        d.rounded_rectangle([300, 620, 470, 720], 14, fill=(185, 140, 92), outline=(110, 76, 48), width=5)
        for i in range(5):
            d.ellipse([318 + i * 28, 596, 346 + i * 28, 634], fill=CREAM, outline=(210, 195, 165), width=2)
        pill(d, 360, 300, "ЯЙЦА/ДЕНЬ: 8", (255, 245, 200), (170, 130, 60), w=340, f=F_MED)
    if "stand_scene" in fx:
        d.rectangle([220, 560, 520, 590], fill=(120, 80, 50))
        d.rectangle([250, 590, 270, 700], fill=(120, 80, 50))
        d.rectangle([470, 590, 490, 700], fill=(120, 80, 50))
        for i in range(7):
            d.rectangle([220 + i * 44, 510, 264 + i * 44, 560], fill=(210, 70, 60) if i % 2 == 0 else WHT)
        d.rectangle([250, 440, 490, 505], fill=CREAM, outline=(140, 110, 80), width=4)
        draw_text(d, (370, 458), "ЯЙЦА", F_HUD, (190, 80, 60), stroke=0)
        draw_text(d, (370, 488), "деревенские", F_TINY, (120, 90, 60), stroke=0)
        if "customers" in fx:
            for i, (px, col) in enumerate([(80, (90, 140, 220)), (560, (230, 130, 60)), (620, (120, 190, 120))]):
                person(d, px, 600 + i * 14, col, 1.5)
    if "month_may" in fx:
        d.rounded_rectangle([240, 200, 500, 300], 22, fill=WHT, outline=(230, 170, 200), width=5)
        draw_text(d, (370, 250), "МАЙ", F_BIG, (220, 120, 170), stroke=0)
        d.ellipse([255, 218, 295, 258], fill=(255, 170, 200))
    if "month_june" in fx:
        d.rounded_rectangle([240, 200, 500, 300], 22, fill=WHT, outline=(250, 210, 120), width=5)
        draw_text(d, (370, 250), "ИЮНЬ", F_BIG, (230, 160, 40), stroke=0)
        d.ellipse([255, 218, 295, 258], fill=GOLD)
    if "garden_labels" in fx:
        for i, (lab, col, y) in enumerate([("УКРОП", (60, 150, 60), 620), ("РЕДИСКА", (210, 70, 80), 700), ("КЛУБНИКА", (210, 60, 60), 780)]):
            pill(d, 250, y, lab, WHT, col, w=190, f=F_TINY, h=42)
    if "night_fox" in fx:
        fox(d, 400, 700, 1.6)
        if "pill_minus3" in fx:
            s = 1 + 0.06 * math.sin(t * 6)
            pill(d, 360, 300, "−3 КУРИЦЫ", (255, 210, 200), (190, 60, 50), w=int(320 * s), f=F_MED, h=int(70 * s))
    if "fence" in fx:
        for fx2 in range(120, 640, 62):
            d.rectangle([fx2, 700, fx2 + 12, 820], fill=(190, 200, 210))
        d.rectangle([110, 730, 650, 746], fill=(170, 180, 192))
        d.rectangle([110, 790, 650, 806], fill=(170, 180, 192))
        if "green_circle" in fx:
            ph = 6 + 4 * math.sin(t * 5)
            d.ellipse([520 - ph, 760 - ph, 520 + ph, 760 + ph], outline=(60, 200, 90), width=6)
    if "notebook" in fx:
        d.rounded_rectangle([120, 330, 620, 720], 16, fill=(252, 248, 235), outline=(180, 160, 120), width=5)
        d.text((150, 350), "ТЕТРАДЬ ФЕРМЕРА", font=F_HUD, fill=(110, 85, 55))
        lines = [("Старт: 10 000 руб.", (140, 120, 90)), ("Куры ×10: −3 500 руб.", (200, 80, 60)),
                 ("Курятник: 0 руб.", (80, 150, 80)), ("Яйца: 8 шт в день", (140, 120, 90)),
                 ("Лиса: −3 курицы", (200, 80, 60)), ("На счету: 15 000 руб.", (80, 130, 70))]
        for i, (tx, col) in enumerate(lines):
            d.text((150, 405 + i * 48), tx, font=F_TINY, fill=col)
            d.line([150, 440 + i * 48, 580, 440 + i * 48], fill=(225, 215, 195), width=2)
    if "card_goat" in fx or "card_green" in fx:
        # two big cards
        for i, (x0, title, sub2, col) in enumerate([
            (60, "КОЗА", "молоко и сыр —\nстоят дорого", (245, 235, 215)),
            (380, "ТЕПЛИЦА", "урожай\nдаже зимой", (225, 245, 230))]):
            d.rounded_rectangle([x0, 380, x0 + 280, 700], 18, fill=col, outline=OUTL, width=5)
            if i == 0:
                # goat icon
                d.ellipse([x0 + 80, 430, x0 + 210, 540], fill=WHT, outline=(170, 150, 120), width=4)
                d.polygon([(x0 + 190, 450), (x0 + 230, 420), (x0 + 215, 470)], fill=WHT, outline=(170, 150, 120))
                d.ellipse([x0 + 100, 500, x0 + 130, 530], fill=(170, 150, 120))
            else:
                d.polygon([(x0 + 50, 540), (x0 + 90, 440), (x0 + 230, 440), (x0 + 230, 540)], fill=(170, 230, 200), outline=(90, 160, 130))
                d.line([x0 + 140, 440, x0 + 140, 540], fill=(90, 160, 130), width=4)
                for gx in (100, 170):
                    d.ellipse([x0 + gx, 490, x0 + gx + 22, 512], fill=(230, 90, 80))
            draw_text(d, (x0 + 140, 590), title, F_MED, (170, 90, 40) if i == 0 else (50, 130, 80), stroke=0)
            for li, ln in enumerate(sub2.split("\n")):
                d.text((x0 + 140, 630 + li * 30), ln, font=F_TINY, fill=(120, 100, 80), anchor="mm")
        if "bubble" in fx:
            d.rounded_rectangle([420, 300, 680, 370], 18, fill=WHT, outline=OUTL, width=4)
            d.polygon([(470, 368), (500, 400), (510, 366)], fill=WHT)
            draw_text(d, (550, 335), "РРР ДОРОГО", F_HUD, (200, 80, 60), stroke=0)
    if "big_choice" in fx:
        s = 1 + 0.03 * math.sin(t * 4)
        d.rounded_rectangle([60, 300, 660, 470], 22, fill=CREAM, outline=OUTL, width=6)
        draw_text(d, (360, 355), "КОЗА ИЛИ", F_BIG, (210, 130, 40), stroke=0)
        draw_text(d, (360, 428), "ТЕПЛИЦА?", F_BIG, (60, 140, 80), stroke=0)
    if "cta" in fx:
        s = 1 + 0.03 * math.sin(t * 5)
        wmax = int(620 * s)
        d.rounded_rectangle([(W - wmax) // 2, 560, (W + wmax) // 2, 650], 26, fill=GOLD, outline=OUTL, width=5)
        draw_text(d, (360, 605), "ПИШИ В КОММЕНТАРИЯХ 👇", F_HUD, OUTL, stroke=0)
    if "nin" in fx:
        sprite_nin(d, 120, 600, 300, t)
    if "nin2" in fx:
        sprite_nin(d, 480, 620, 280, t, neutral=True)
    if "tractor_move" in fx:
        x = 200 + int((tt * 90) % 420)
        d2 = d
        d2.rounded_rectangle([x, 880, x + 130, 940], 12, fill=(232, 134, 47))
        d2.rounded_rectangle([x + 82, 846, x + 134, 900], 10, fill=(232, 134, 47))
        d2.ellipse([x + 14, 920, x + 78, 984], fill=OUTL)
        d2.ellipse([x + 92, 930, x + 132, 970], fill=OUTL)
    if "fade_out" in fx and t > DUR - 1.8:
        a = clamp((t - (DUR - 1.8)) / 1.8, 0, 1)
        ov = Image.new("RGB", (W, H), (12, 10, 22))
        d._image.paste(Image.blend(d._image.convert("RGB"), ov, a).convert("RGBA"))

def find_scene(t):
    for sc in SC["scenes"]:
        if sc["s"] <= t < sc["e"]:
            return sc
    return SC["scenes"][-1]

def render():
    from imageio_ffmpeg import get_ffmpeg_exe
    FF = get_ffmpeg_exe()
    cmd = [FF, "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
           "-r", str(FPS), "-i", "-", "-i", "work/audio/audio10b.wav",
           "-c:v", "libx264", "-preset", "medium", "-crf", "18",
           "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", OUT]
    pr = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for fi in range(NF):
        t = fi / FPS
        sc = find_scene(t)
        img = scene_bg(sc, t).convert("RGBA")
        d = ImageDraw.Draw(img)
        fx_draw(d, sc, t)
        for slot in SC["slots"]:
            if slot["t0"] <= t < slot["t1"]:
                sub_words(d, slot, t)
        d.text((702, 1256), "[Nin]", font=F_TINY, fill=(255, 255, 255, 180), anchor="rs")
        pr.stdin.write(img.convert("RGB").tobytes())
        if fi % 150 == 0:
            print("frame", fi, flush=True)
    pr.stdin.close(); pr.wait()
    import os
    print("done", OUT, os.path.getsize(OUT))

if __name__ == "__main__":
    render()
