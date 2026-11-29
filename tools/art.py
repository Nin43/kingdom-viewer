# -*- coding: utf-8 -*-
"""
Kingdom Battle — art engine.
Все персонажи и фоны рисуются кодом 1:1 по референсу 1-й серии
(battle_voice.mp4): палитра, пропорции, толстый контур #2a1c17.
Никакой генерации — значит руки/ноги никогда не "исчезнут".
"""
import math
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 720, 1280
SS = 2                      # supersampling
OUT = (42, 28, 23)          # #2a1c17 — цвет контура
LW = 5                      # толщина контура (в координатах 720x1280)

# ---------- палитра (снята пипеткой с 1-й серии) ----------
SKY_F_TOP, SKY_F_BOT = (175, 221, 142), (191, 227, 151)
SKY_D_TOP, SKY_D_BOT = (251, 190, 109), (250, 206, 129)
GND_F_FAR, GND_F_NEAR = (120, 197, 110), (74, 152, 78)
GND_D_FAR, GND_D_NEAR = (243, 191, 104), (226, 152, 71)
RIVER_TOP, RIVER_BOT = (116, 202, 238), (62, 158, 220)
SAND_LIGHT = (244, 206, 142)
BROWN_WALL, BROWN_DARK = (176, 121, 67), (150, 100, 52)
CASTLE_D = (242, 217, 160)
GOLD = (240, 200, 90)
GOLD_D = (214, 168, 60)
GREEN_TREE = (122, 208, 111)
GREEN_TREE_D = (94, 182, 86)
SKIN = (246, 220, 174)
CHEEK = (240, 168, 150)
HAIR = (122, 79, 40)
QUEEN_GREEN = (62, 162, 76)
QUEEN_GREEN_D = (46, 126, 60)
KING_RED = (224, 78, 52)
KING_RED_D = (196, 60, 38)
TURBAN = (247, 240, 216)
RED_DOT = (208, 52, 44)
YELLOW_BELT = (242, 215, 92)
HELM_F = (58, 122, 56)
HELM_F_L = (98, 176, 92)
HELM_D = (240, 196, 70)
BODY_F = (62, 150, 66)
BODY_D = (226, 160, 74)
WHITE = (255, 255, 255)
TXT = (43, 32, 22)

FONT_BOLD = "assets/fonts/BalsamiqSans-Bold-full.ttf"
_font_cache = {}


def font(size):
    k = int(size * SS)
    if k not in _font_cache:
        _font_cache[k] = ImageFont.truetype(FONT_BOLD, k)
    return _font_cache[k]


# ---------- утилиты рисования (координаты 720x1280) ----------
def S(v):
    return v * SS


def new_layer(w=W, h=H):
    return Image.new("RGBA", (int(S(w)), int(S(h))), (0, 0, 0, 0))


def _p(x, y):
    return (S(x), S(y))


def line(d, pts, fill=OUT, w=LW, joint="curve"):
    d.line([_p(*p) for p in pts], fill=fill, width=int(w * SS), joint=joint)


def poly(d, pts, fill, w=LW, outline=OUT):
    d.polygon([_p(*p) for p in pts], fill=fill, outline=outline, width=int(w * SS))


def ell(d, box, fill, w=LW, outline=OUT):
    x0, y0, x1, y1 = box
    d.ellipse([S(x0), S(y0), S(x1), S(y1)], fill=fill, outline=outline,
              width=int(w * SS))


def rrect(d, box, r, fill, w=LW, outline=OUT):
    d.rounded_rectangle([S(box[0]), S(box[1]), S(box[2]), S(box[3])],
                        radius=S(r), fill=fill, outline=outline, width=int(w * SS))


def arc(d, box, a0, a1, fill=OUT, w=LW):
    d.arc([S(box[0]), S(box[1]), S(box[2]), S(box[3])], a0, a1,
          fill=fill, width=int(w * SS))


def downsample(img, size=None):
    if size is None:
        size = (max(1, img.width // SS), max(1, img.height // SS))
    return img.resize(size, Image.LANCZOS)


# =====================================================================
#  ФОН
# =====================================================================
def gradient(size, top, bot):
    w, h = size
    img = Image.new("RGB", (1, h))
    d = ImageDraw.Draw(img)
    for y in range(h):
        t = y / max(1, h - 1)
        d.point((0, y), tuple(int(top[i] + (bot[i] - top[i]) * t) for i in range(3)))
    return img.resize((w, h), Image.BILINEAR)


def river_center(y):
    """изгиб реки как в оригинале"""
    pts = [(468, 365), (520, 372), (620, 357), (740, 346), (860, 365),
           (980, 371), (1100, 350), (1180, 345), (1280, 352)]
    for i in range(len(pts) - 1):
        (y0, x0), (y1, x1) = pts[i], pts[i + 1]
        if y0 <= y <= y1:
            t = (y - y0) / (y1 - y0)
            t = t * t * (3 - 2 * t)
            return x0 + (x1 - x0) * t
    return pts[-1][1]


def river_width(y):
    return 108


def base_background():
    """фон в полном разрешении SS, координаты — 720x1280"""
    horizon = 468
    img = Image.new("RGB", (S(W), S(H)))
    # небо
    sky_f = gradient((S(W // 2), S(horizon)), SKY_F_TOP, SKY_F_BOT)
    sky_d = gradient((S(W // 2), S(horizon)), SKY_D_TOP, SKY_D_BOT)
    img.paste(sky_f, (0, 0))
    img.paste(sky_d, (S(W // 2), 0))
    # земля
    g_f = gradient((S(W // 2), S(H - horizon)), GND_F_FAR, GND_F_NEAR)
    g_d = gradient((S(W // 2), S(H - horizon)), GND_D_FAR, GND_D_NEAR)
    img.paste(g_f, (0, S(horizon)))
    img.paste(g_d, (S(W // 2), S(horizon)))
    return img


def add_ground_details(img):
    d = ImageDraw.Draw(img)
    # травинки на лесной стороне
    blades = [(60, 760), (150, 700), (45, 980), (200, 1100), (95, 1180),
              (250, 900), (30, 620), (170, 1240), (280, 760), (330, 1150),
              (120, 560), (60, 580)]
    for (x, y) in blades:
        line(d, [(x - 6, y + 6), (x - 2, y - 6)], fill=(58, 112, 56), w=3)
        line(d, [(x + 6, y + 6), (x + 2, y - 6)], fill=(58, 112, 56), w=3)
        line(d, [(x, y + 6), (x, y - 8)], fill=(58, 112, 56), w=3)
    # песчаные дюны
    dunes = [(500, 620), (600, 700), (520, 880), (650, 980), (470, 1080),
             (620, 1180), (560, 520), (690, 800)]
    for (x, y) in dunes:
        d.arc([S(x - 26), S(y - 10), S(x + 26), S(y + 10)], 200, 340,
              fill=(206, 140, 66), width=int(4 * SS))
    return img


def draw_sun(img):
    layer = new_layer()
    d = ImageDraw.Draw(layer)
    cx, cy = 620, 96
    # лучи
    for i in range(12):
        a = i * math.pi / 6
        x0, y0 = cx + math.cos(a) * 62, cy + math.sin(a) * 62
        x1, y1 = cx + math.cos(a) * 92, cy + math.sin(a) * 92
        line(d, [(x0, y0), (x1, y1)], fill=(255, 240, 180), w=9)
    ell(d, (cx - 54, cy - 54, cx + 54, cy + 54), (255, 246, 196))
    img.paste(layer, (0, 0), layer)
    return img


def draw_cloud(img):
    layer = new_layer()
    d = ImageDraw.Draw(layer)
    # облако как в оригинале — белое, с плоским низом
    pts = [(58, 118), (70, 92), (100, 84), (120, 64), (155, 62), (178, 78),
           (205, 84), (218, 106), (214, 120), (58, 120)]
    poly(d, pts, WHITE)
    img.paste(layer, (0, 0), layer)
    return img


def tree(d, cx, base_y, size, trunk=True):
    """круглое дерево как в оригинале"""
    r = size
    if trunk:
        poly(d, [(cx - r * 0.13, base_y), (cx + r * 0.13, base_y),
                 (cx + r * 0.13, base_y - r * 0.55), (cx - r * 0.13, base_y - r * 0.55)],
             BROWN_DARK)
    cy = base_y - r * 1.15
    ell(d, (cx - r, cy - r, cx + r, cy + r), GREEN_TREE)
    # блик
    ell(d, (cx - r * 0.62, cy - r * 0.66, cx - r * 0.12, cy - r * 0.16),
        (150, 222, 138), w=0, outline=None)


def castle_forest(d, cx, base_y, s=1.0):
    """коричневый замок с двумя башнями (лес)"""
    w = 150 * s
    h = 118 * s
    # холм
    d.ellipse([S(cx - w * 0.95), S(base_y - 26 * s), S(cx + w * 0.95), S(base_y + 60 * s)],
              fill=(140, 196, 120))
    # стены
    body = [(cx - w * 0.62, base_y), (cx + w * 0.62, base_y),
            (cx + w * 0.62, base_y - h * 0.62), (cx - w * 0.62, base_y - h * 0.62)]
    poly(d, body, BROWN_WALL)
    # зубцы
    n = 5
    for i in range(n):
        x0 = cx - w * 0.62 + i * (w * 1.24 / n)
        poly(d, [(x0, base_y - h * 0.62), (x0 + w * 0.16, base_y - h * 0.62),
                 (x0 + w * 0.16, base_y - h * 0.74), (x0, base_y - h * 0.74)],
             BROWN_WALL)
    # башни
    for sgn in (-1, 1):
        bx = cx + sgn * w * 0.66
        poly(d, [(bx - w * 0.17, base_y), (bx + w * 0.17, base_y),
                 (bx + w * 0.17, base_y - h * 1.0), (bx - w * 0.17, base_y - h * 1.0)],
             BROWN_WALL)
        poly(d, [(bx - w * 0.22, base_y - h * 1.0), (bx + w * 0.22, base_y - h * 1.0),
                 (bx + w * 0.22, base_y - h * 1.12), (bx - w * 0.22, base_y - h * 1.12)],
             BROWN_DARK)
        # окно
        rrect(d, (bx - 7 * s, base_y - h * 0.72, bx + 7 * s, base_y - h * 0.46),
              6 * s, (70, 44, 24))
    # ворота
    d.rounded_rectangle([S(cx - 20 * s), S(base_y - h * 0.42), S(cx + 20 * s), S(base_y)],
                        radius=S(18 * s), fill=(60, 38, 22),
                        outline=OUT, width=int(LW * SS))


def castle_desert(d, cx, base_y, s=1.0):
    """песчаный замок с золотыми куполами (пустыня)"""
    w = 160 * s
    h = 120 * s
    d.ellipse([S(cx - w * 0.95), S(base_y - 20 * s), S(cx + w * 0.95), S(base_y + 55 * s)],
              fill=(246, 205, 130))
    # центральный корпус
    poly(d, [(cx - w * 0.5, base_y), (cx + w * 0.5, base_y),
             (cx + w * 0.5, base_y - h * 0.55), (cx - w * 0.5, base_y - h * 0.55)],
         CASTLE_D)
    # центральный купол
    d.pieslice([S(cx - w * 0.26), S(base_y - h * 0.95), S(cx + w * 0.26), S(base_y - h * 0.3)],
               180, 360, fill=GOLD, outline=OUT, width=int(LW * SS))
    # башни с куполами и флагами
    for sgn in (-1, 1):
        bx = cx + sgn * w * 0.62
        poly(d, [(bx - w * 0.15, base_y), (bx + w * 0.15, base_y),
                 (bx + w * 0.15, base_y - h * 0.95), (bx - w * 0.15, base_y - h * 0.95)],
             CASTLE_D)
        d.pieslice([S(bx - w * 0.19), S(base_y - h * 1.3), S(bx + w * 0.19), S(base_y - h * 0.7)],
                   180, 360, fill=GOLD, outline=OUT, width=int(LW * SS))
        # окно
        rrect(d, (bx - 7 * s, base_y - h * 0.62, bx + 7 * s, base_y - h * 0.36),
              6 * s, (150, 110, 60))
        # флагшток + флаг
        line(d, [(bx, base_y - h * 1.3), (bx, base_y - h * 1.62)], w=4 * s)
        poly(d, [(bx, base_y - h * 1.62), (bx + 24 * s, base_y - h * 1.54),
                 (bx, base_y - h * 1.46)], (214, 76, 60), w=3 * s)
    # ворота
    d.rounded_rectangle([S(cx - 21 * s), S(base_y - h * 0.44), S(cx + 21 * s), S(base_y + 1)],
                        radius=S(19 * s), fill=(120, 78, 40),
                        outline=OUT, width=int(LW * SS))


def build_background(with_castles=True):
    img = base_background().convert("RGBA")

    # холмы у горизонта
    layer = new_layer()
    d = ImageDraw.Draw(layer)
    d.ellipse([S(-160), S(400), S(240), S(540)], fill=(140, 200, 118))
    d.ellipse([S(500), S(392), S(880), S(530)], fill=(246, 206, 138))
    img.alpha_composite(layer)

    if with_castles:
        layer = new_layer()
        d = ImageDraw.Draw(layer)
        castle_forest(d, 120, 466, 1.0)
        castle_desert(d, 590, 466, 1.0)
        img.alpha_composite(layer)
        # деревья перед замком леса
        layer = new_layer()
        d = ImageDraw.Draw(layer)
        tree(d, 45, 462, 42)
        tree(d, 118, 462, 34)
        tree(d, 190, 462, 42)
        tree(d, 700, 462, 26)
        img.alpha_composite(layer)

    img = draw_sun(img)
    img = draw_cloud(img)

    # река
    layer = new_layer()
    d = ImageDraw.Draw(layer)
    left, right = [], []
    y = 468
    while y <= H:
        c = river_center(y)
        hw = river_width(y) / 2
        left.append((c - hw, y))
        right.append((c + hw, y))
        y += 8
    poly(d, left + right[::-1], RIVER_TOP)
    # заливка реки градиентом
    mask = Image.new("L", (S(W), S(H)), 0)
    md = ImageDraw.Draw(mask)
    md.polygon([_p(*p) for p in left + right[::-1]], fill=255)
    grad = gradient((W, H), RIVER_TOP, RIVER_BOT).resize((S(W), S(H)), Image.BILINEAR)
    layer.paste(grad, (0, 0), mask)
    # контур реки
    line(d, left, w=LW)
    line(d, right, w=LW)
    # блики-волны
    for wy in range(520, H, 108):
        c = river_center(wy)
        for dx, ln in ((-22, 22), (14, 18)):
            d.arc([S(c + dx - ln / 2), S(wy - 7), S(c + dx + ln / 2), S(wy + 7)],
                  200, 340, fill=(240, 252, 255), width=int(4 * SS))
    img.alpha_composite(layer)

    # линия горизонта
    d = ImageDraw.Draw(img)
    d.line([(0, int(S(468))), (S(W), int(S(468)))], fill=OUT, width=int(LW * SS))

    base = downsample(img).convert("RGB")
    base = add_ground_details(base)
    return base


# =====================================================================
#  ГЕРОИ
# =====================================================================
def draw_queen(h=230):
    """Королева Леса — 1:1 по 1-й серии."""
    k = h / 209.0
    Wl, Hl = 152 * k, 232 * k
    layer = new_layer(Wl, Hl)
    d = ImageDraw.Draw(layer)
    X = lambda v: v * k
    cx, oy = X(76), X(6)

    def Y(v):
        return oy + X(v)

    head_r = X(30)
    head_cy = Y(58)
    body_top, body_bot = Y(94), Y(226)

    # --- волосы (сзади) ---
    d.rounded_rectangle([S(cx - head_r - X(8)), S(head_cy - X(24)),
                         S(cx + head_r + X(8)), S(body_top + X(46))],
                        radius=S(head_r + X(4)), fill=HAIR, outline=OUT,
                        width=int(LW * SS))
    # --- платье ---
    poly(d, [(cx - X(31), body_top), (cx + X(31), body_top),
             (cx + X(57), body_bot), (cx - X(57), body_bot)], QUEEN_GREEN)
    # пояс
    poly(d, [(cx - X(44), Y(150)), (cx + X(44), Y(150)),
             (cx + X(45), Y(166)), (cx - X(45), Y(166))], QUEEN_GREEN_D)
    # --- руки ---
    for sgn in (-1, 1):
        px, py = cx + sgn * X(30), body_top + X(2)
        hx, hy = cx + sgn * X(52), Y(176)
        poly(d, [(px - X(10), py), (px + X(9), py),
                 (hx + sgn * X(8), hy), (hx - sgn * X(10), hy)], QUEEN_GREEN)
        ell(d, (hx - X(11), hy - X(10), hx + X(11), hy + X(12)), SKIN)
    # --- голова ---
    ell(d, (cx - head_r, head_cy - head_r, cx + head_r, head_cy + head_r), SKIN)
    # боковые пряди
    for sgn in (-1, 1):
        x0 = cx + (X(20) if sgn > 0 else -X(46))
        d.pieslice([S(x0), S(head_cy - X(30)),
                    S(x0 + X(26)), S(head_cy + X(26))],
                   90 if sgn < 0 else 270, 270 if sgn < 0 else 90,
                   fill=HAIR, outline=OUT, width=int(4 * SS))
    # чёлка
    d.pieslice([S(cx - head_r - X(1)), S(head_cy - head_r - X(2)),
                S(cx + head_r + X(1)), S(head_cy - X(4))], 180, 360,
               fill=HAIR, outline=OUT, width=int(4 * SS))
    # глаза
    for sgn in (-1, 1):
        ex = cx + sgn * X(11)
        ell(d, (ex - X(4), head_cy - X(4), ex + X(4), head_cy + X(4)), OUT, w=0, outline=None)
    # щёки
    for sgn in (-1, 1):
        ex = cx + sgn * X(19)
        ell(d, (ex - X(7), head_cy + X(6), ex + X(7), head_cy + X(17)), CHEEK, w=0, outline=None)
    # улыбка
    d.arc([S(cx - X(12)), S(head_cy + X(3)), S(cx + X(12)), S(head_cy + X(21))],
          20, 160, fill=OUT, width=int(4 * SS))
    # --- корона ---
    cw = X(25)
    ctop = Y(0)
    poly(d, [(cx - cw, Y(30)), (cx + cw, Y(30)),
             (cx + cw, ctop + X(14)), (cx + X(11), ctop + X(5)),
             (cx, ctop), (cx - X(11), ctop + X(5)), (cx - cw, ctop + X(14))], GOLD)
    for dx, dy in ((-cw, ctop + X(16)), (0, ctop), (cw, ctop + X(16))):
        ell(d, (cx + dx - X(6), dy - X(6), cx + dx + X(6), dy + X(6)), (76, 175, 80))
    return downsample(layer, (int(Wl), int(Hl)))


def draw_king(h=230):
    """Король Пустыни — 1:1 по 1-й серии."""
    k = h / 209.0
    Wl, Hl = 152 * k, 232 * k
    layer = new_layer(Wl, Hl)
    d = ImageDraw.Draw(layer)
    X = lambda v: v * k
    cx, oy = X(76), X(6)

    def Y(v):
        return oy + X(v)

    head_r = X(29)
    head_cy = Y(66)
    body_top, body_bot = Y(100), Y(226)

    # --- халат ---
    poly(d, [(cx - X(31), body_top), (cx + X(31), body_top),
             (cx + X(57), body_bot), (cx - X(57), body_bot)], KING_RED)
    # пояс
    poly(d, [(cx - X(42), Y(158)), (cx + X(42), Y(158)),
             (cx + X(43), Y(174)), (cx - X(43), Y(174))], YELLOW_BELT)
    # --- руки ---
    for sgn in (-1, 1):
        px, py = cx + sgn * X(30), body_top + X(2)
        hx, hy = cx + sgn * X(52), Y(182)
        poly(d, [(px - X(10), py), (px + X(9), py),
                 (hx + sgn * X(8), hy), (hx - sgn * X(10), hy)], KING_RED)
        ell(d, (hx - X(11), hy - X(10), hx + X(11), hy + X(12)), SKIN)
    # --- голова ---
    ell(d, (cx - head_r, head_cy - head_r, cx + head_r, head_cy + head_r), SKIN)
    # глаза
    for sgn in (-1, 1):
        ex = cx + sgn * X(11)
        ell(d, (ex - X(4), head_cy - X(6), ex + X(4), head_cy + X(2)), OUT, w=0, outline=None)
    # щёки
    for sgn in (-1, 1):
        ex = cx + sgn * X(18)
        ell(d, (ex - X(7), head_cy + X(5), ex + X(7), head_cy + X(16)), CHEEK, w=0, outline=None)
    # усы (две дуги под носом)
    d.arc([S(cx - X(13)), S(head_cy + X(6)), S(cx - X(1)), S(head_cy + X(19))],
          200, 355, fill=OUT, width=int(4.5 * SS))
    d.arc([S(cx + X(1)), S(head_cy + X(6)), S(cx + X(13)), S(head_cy + X(19))],
          185, 340, fill=OUT, width=int(4.5 * SS))
    # --- чалма ---
    tw, th = X(42), X(21)
    ell(d, (cx - tw, Y(16), cx + tw, Y(16) + 2 * th), TURBAN)
    # завиток
    d.arc([S(cx - X(30)), S(Y(-2)), S(cx + X(2)), S(Y(24))], 200, 330,
          fill=OUT, width=int(4 * SS))
    # красная точка
    ell(d, (cx - X(9), Y(22), cx + X(9), Y(40)), RED_DOT)
    return downsample(layer, (int(Wl), int(Hl)))


def draw_soldier(side="forest", h=160, armed=False, walk=0.0, hurt=False,
                 look=None, name=None):
    """Солдат-подписчик. С look=... — уникальный вид из tools/looks.py,
    без look — базовый солдат 1-й серии (1:1 по кадрам)."""
    if look is None:
        from looks import look as _mk
        nm = name or "soldier"
        look = _mk(nm, side, armed)
        if side == "forest":
            look["helm_col"] = (36, 112, 52)
            look["crest"] = (86, 209, 116)
            look["body"] = (62, 162, 76)
        else:
            look["helm_col"] = (242, 200, 75)
            look["crest"] = (250, 226, 120)
            look["body"] = (227, 153, 58)
        look["helm"] = "dome_crest"
        look["cape"] = look["shield"] = look["weapon"] = None
        look["eyes"], look["brows"], look["smile"] = "dot", "none", "smile"
        look["beard"] = "none"
        look["cheeks"] = look["freckles"] = look["glasses"] = False
        look["scar"] = look["bandage"] = look["earring"] = False

    h = look["h"]
    k = h / 172.0
    Wl, Hl = 210 * k, 210 * k
    layer = new_layer(Wl, Hl)
    d = ImageDraw.Draw(layer)
    X = lambda v: v * k
    cx = X(105)
    head_cy = X(84)
    head_r = X(36)
    body_top, body_bot = X(112), X(184)
    body_hw = X(39)
    body_col = look["body"]
    helm_col = look["helm_col"]

    # ---- накидка (за телом) ----
    if look.get("cape"):
        d.polygon([_p(cx - X(34), body_top + X(4)), _p(cx + X(34), body_top + X(4)),
                   _p(cx + X(46), body_bot - X(2)), _p(cx - X(46), body_bot - X(2))],
                  fill=look["cape"], outline=OUT, width=int(4.6 * SS))

    # ---- тело ----
    d.rounded_rectangle([S(cx - body_hw), S(body_top), S(cx + body_hw), S(body_bot)],
                        radius=S(X(26)), fill=body_col, outline=OUT, width=int(6 * SS))
    if hurt:
        d.rounded_rectangle([S(cx - body_hw), S(body_top), S(cx + body_hw), S(body_bot)],
                            radius=S(X(26)), fill=(0, 0, 0, 60))

    # ---- волосы из-под шлема ----
    if look["hair"] and look["helm"] in ("band", "round"):
        for sgn in (-1, 1):
            xa = cx + sgn * X(30)
            ell(d, (xa - X(9), head_cy - X(6), xa + X(9), head_cy + X(26)),
                look["hair"], w=4.2)

    # ---- голова ----
    ell(d, (cx - head_r, head_cy - head_r, cx + head_r, head_cy + head_r),
        look["skin"], w=6)

    # ---- шлем ----
    hz = look["helm"]
    top = head_cy - head_r
    if hz in ("dome", "dome_crest"):
        d.pieslice([S(cx - head_r), S(top + X(1)), S(cx + head_r), S(head_cy + X(2))],
                   180, 360, fill=helm_col)
        d.arc([S(cx - head_r), S(top + X(1)), S(cx + head_r), S(head_cy + X(2))],
              180, 360, fill=OUT, width=int(6 * SS))
        line(d, [(cx - head_r, head_cy - X(1)), (cx + head_r, head_cy - X(1))], OUT, 6)
        if hz == "dome_crest":
            d.pieslice([S(cx - head_r), S(top + X(1)), S(cx + head_r), S(head_cy + X(2))],
                       180, 300, fill=helm_col)
            line(d, [(cx - head_r, head_cy - X(1)), (cx + head_r, head_cy - X(1))], OUT, 6)
    elif hz == "point":
        d.polygon([_p(cx - head_r, head_cy - X(2)), _p(cx, max(X(6), top - X(30))),
                   _p(cx + head_r, head_cy - X(2))], fill=helm_col, outline=OUT, width=int(5.4 * SS))
        line(d, [(cx - head_r, head_cy - X(2)), (cx + head_r, head_cy - X(2))], OUT, 5)
    elif hz == "round":
        ell(d, (cx - head_r - X(2), top - X(10), cx + head_r + X(2), head_cy - X(6)),
            helm_col, w=6)
        line(d, [(cx - head_r + X(2), head_cy - X(8)), (cx + head_r - X(2), head_cy - X(8))], OUT, 4)
    elif hz == "band":
        d.rounded_rectangle([S(cx - head_r + X(1)), S(top + X(4)), S(cx + head_r - X(1)),
                             S(top + X(15))], radius=S(X(6)), fill=helm_col,
                            outline=OUT, width=int(4.6 * SS))
        ell(d, (cx - X(5), max(X(6), top - X(10)), cx + X(5), max(X(6), top - X(10)) + X(16)),
            helm_col, w=4)
    elif hz == "horn":
        d.pieslice([S(cx - head_r), S(top + X(1)), S(cx + head_r), S(head_cy + X(2))],
                   180, 360, fill=helm_col)
        d.arc([S(cx - head_r), S(top + X(1)), S(cx + head_r), S(head_cy + X(2))],
              180, 360, fill=OUT, width=int(6 * SS))
        line(d, [(cx - head_r, head_cy - X(1)), (cx + head_r, head_cy - X(1))], OUT, 6)
        n = look.get("horns", 2)
        hxs = [(-1, 1), (0,)] if n == 2 else [(-1, 0, 1)]
        for sgn in hxs[0]:
            bx = cx + (0 if n == 1 else sgn * X(28))
            d.polygon([_p(bx - X(6), top + X(6)), _p(bx + (X(-14) if sgn < 0 else X(14)), max(X(8), top - X(18))),
                       _p(bx + X(6), top + X(6))], fill=(250, 244, 230), outline=OUT, width=int(4 * SS))

    # ---- гребень ----
    if look.get("crest_on") and hz != "horn":
        ell(d, (cx - X(9), max(X(6), top - X(28)), cx + X(9), max(X(6), top - X(28)) + X(42)),
            look["crest"], w=4.6)

    # ---- глаза ----
    ey = head_cy + X(3)
    for sgn in (-1, 1):
        ex = cx + sgn * X(13)
        if look["eyes"] == "dot":
            ell(d, (ex - X(4.5), ey - X(1), ex + X(4.5), ey + X(9)), OUT, w=0, outline=None)
        elif look["eyes"] == "oval":
            ell(d, (ex - X(4), ey - X(2), ex + X(4), ey + X(11)), OUT, w=0, outline=None)
        elif look["eyes"] == "happy":
            d.arc([S(ex - X(7)), S(ey - X(3)), S(ex + X(7)), S(ey + X(11))], 200, 340,
                  fill=OUT, width=int(4.2 * SS))
        else:
            line(d, [(ex - X(6), ey + X(2)), (ex + X(6), ey + X(2))], OUT, 4)
    # ---- брови ----
    if look["brows"] != "none":
        for sgn in (-1, 1):
            ex = cx + sgn * X(13)
            if look["brows"] == "up":
                line(d, [(ex - X(8), ey - X(8)), (ex + X(8), ey - X(12))], OUT, 3.6)
            elif look["brows"] == "down":
                line(d, [(ex - X(8), ey - X(12)), (ex + X(8), ey - X(7))], OUT, 4)
            else:
                line(d, [(ex - X(9), ey - X(9)), (ex + X(9), ey - X(9))], OUT, 5)
    # ---- румянец / веснушки ----
    if look.get("cheeks"):
        for sgn in (-1, 1):
            d.ellipse([S(cx + sgn * X(22) - X(8)), S(ey + X(11)), S(cx + sgn * X(22) + X(8)),
                       S(ey + X(21))], fill=(240, 168, 150, 140))
    if look.get("freckles"):
        for sgn in (-1, 1):
            for i in range(3):
                fx = cx + sgn * X(16 + i * 5)
                d.ellipse([S(fx), S(ey + X(13)), S(fx + X(1.8)), S(ey + X(15))],
                          fill=(190, 130, 90, 200))
    # ---- улыбка ----
    if look["smile"] == "smile":
        d.arc([S(cx - X(15)), S(ey + X(6)), S(cx + X(15)), S(ey + X(28))],
              20, 160, fill=OUT, width=int(5 * SS))
    elif look["smile"] == "open":
        d.pieslice([S(cx - X(13)), S(ey + X(7)), S(cx + X(13)), S(ey + X(27))],
                   0, 180, fill=(90, 40, 36), outline=OUT, width=int(4 * SS))
    elif look["smile"] == "grin":
        d.pieslice([S(cx - X(16)), S(ey + X(5)), S(cx + X(16)), S(ey + X(27))],
                   0, 180, fill=WHITE, outline=OUT, width=int(4.4 * SS))
        line(d, [(cx - X(16), ey + X(16)), (cx + X(16), ey + X(16))], OUT, 3)
    else:
        d.arc([S(cx - X(12)), S(ey + X(9)), S(cx + X(16)), S(ey + X(26))],
              10, 120, fill=OUT, width=int(5 * SS))
    # ---- борода / усы ----
    if look["beard"] == "mustache":
        for sgn in (-1, 1):
            d.arc([S(cx + sgn * X(2) - X(13)), S(ey + X(13)), S(cx + sgn * X(2) + X(13)),
                   S(ey + X(29))], 200, 340, fill=look["hair"], width=int(5 * SS))
    elif look["beard"] == "goatee":
        ell(d, (cx - X(8), ey + X(22), cx + X(8), ey + X(36)), look["hair"], w=4)
    elif look["beard"] == "full":
        d.pieslice([S(cx - X(30)), S(ey + X(2)), S(cx + X(30)), S(head_cy + X(40))],
                   0, 180, fill=look["hair"])
        d.pieslice([S(cx - X(17)), S(ey + X(6)), S(cx + X(17)), S(head_cy + X(30))],
                   0, 180, fill=look["skin"])
        d.pieslice([S(cx - X(15)), S(ey + X(6)), S(cx + X(15)), S(ey + X(26))],
                   0, 180, fill=(90, 40, 36))
    # ---- очки ----
    if look.get("glasses"):
        for sgn in (-1, 1):
            ex = cx + sgn * X(13)
            ell(d, (ex - X(11), ey - X(6), ex + X(11), ey + X(12)), None, w=3.6)
        line(d, [(cx - X(3), ey + X(2)), (cx + X(3), ey + X(2))], OUT, 3)
    # ---- шрам / повязка / серьга ----
    if look.get("scar"):
        line(d, [(cx + X(24), ey - X(10)), (cx + X(30), ey + X(4))], (200, 120, 110), 2.6)
    if look.get("bandage"):
        d.rectangle([S(cx - head_r), S(ey + X(20)), S(cx + head_r), S(ey + X(30))],
                    fill=(250, 246, 232), outline=OUT, width=int(3 * SS))
    if look.get("earring"):
        d.ellipse([S(cx + head_r - X(2)), S(head_cy + X(14)), S(cx + head_r + X(6)),
                   S(head_cy + X(22))], fill=GOLD, outline=OUT, width=int(2.6 * SS))

    # ---- ладони ----
    for sgn in (-1, 1):
        if sgn < 0 and look.get("shield"):
            continue
        if sgn > 0 and look.get("weapon"):
            continue
        ell(d, (cx + sgn * X(43) - X(9), body_top + X(40), cx + sgn * X(43) + X(9),
                body_top + X(58)), look["skin"], w=4)

    # ---- щит (в левой руке, прикрывает бок) ----
    if look.get("shield"):
        sx = cx - X(40)
        top_s = body_top + X(20)
        d.polygon([_p(sx - X(22), top_s + X(4)), _p(sx + X(22), top_s + X(4)),
                   _p(sx + X(22), top_s + X(46)), _p(sx, top_s + X(70)),
                   _p(sx - X(22), top_s + X(46))],
                  fill=look["shield"], outline=OUT, width=int(5 * SS))
        d.polygon([_p(sx - X(22), top_s + X(4)), _p(sx + X(22), top_s + X(4)),
                   _p(sx + X(22), top_s + X(14)), _p(sx - X(22), top_s + X(14))],
                  fill=GOLD, outline=OUT, width=int(3.2 * SS))
        ell(d, (sx - X(8), top_s + X(28), sx + X(8), top_s + X(44)), GOLD, w=3.2)

    # ---- оружие (справа) ----
    if look.get("weapon") == "sword":
        sx = cx + X(46)
        # клинок: остриё + полотно
        d.polygon([_p(sx - X(7), body_top - X(52)), _p(sx, body_top - X(66)),
                   _p(sx + X(7), body_top - X(52)), _p(sx + X(7), body_top + X(22)),
                   _p(sx - X(7), body_top + X(22))],
                  fill=(228, 234, 242), outline=OUT, width=int(3.4 * SS))
        line(d, [(sx, body_top - X(48)), (sx, body_top + X(16))], (170, 182, 196), 2.4)
        line(d, [(sx - X(15), body_top + X(22)), (sx + X(15), body_top + X(22))], GOLD, 7)
        line(d, [(sx, body_top + X(26)), (sx, body_top + X(52))], (120, 82, 46), 7)
        ell(d, (sx - X(6), body_top + X(50), sx + X(6), body_top + X(62)), GOLD, w=3)
        ell(d, (sx - X(8), body_top + X(24), sx + X(8), body_top + X(40)), look["skin"], w=3.4)
    elif look.get("weapon") == "spear":
        sx = cx + X(52)
        line(d, [(sx, body_top - X(30)), (sx, body_bot + X(2))], (120, 82, 46), 5)
        d.polygon([_p(sx, body_top - X(62)), _p(sx + X(7), body_top - X(44)),
                   _p(sx + X(5), body_top - X(28)), _p(sx, body_top - X(24)),
                   _p(sx - X(5), body_top - X(28)), _p(sx - X(7), body_top - X(44))],
                  fill=(236, 241, 248), outline=OUT, width=int(3 * SS))
        ell(d, (sx - X(7), body_top + X(26), sx + X(7), body_top + X(40)), look["skin"], w=3.4)
    elif look.get("weapon") == "axe":
        sx = cx + X(46)
        line(d, [(sx, body_top - X(52)), (sx, body_top + X(56))], (120, 82, 46), 7)
        d.polygon([_p(sx, body_top - X(56)), _p(sx + X(26), body_top - X(46)),
                   _p(sx + X(30), body_top - X(16)), _p(sx, body_top - X(6))],
                  fill=(206, 212, 220), outline=OUT, width=int(4 * SS))
        d.polygon([_p(sx, body_top - X(56)), _p(sx + X(26), body_top - X(46)),
                   _p(sx + X(26), body_top - X(36)), _p(sx, body_top - X(46))],
                  fill=(238, 242, 248), outline=OUT, width=int(2 * SS))
        ell(d, (sx - X(8), body_top + X(24), sx + X(8), body_top + X(40)), look["skin"], w=3.4)

    # сдвиг на walk (покачивание)
    if walk:
        layer = layer.transform(layer.size, Image.AFFINE,
                                (1, 0, 0, 0, 1, int(math.sin(walk) * X(2))),
                                resample=Image.BICUBIC)
    return downsample(layer, (int(Wl), int(Hl)))


# =====================================================================
#  UI: текст, плашки, ник-теги
# =====================================================================
def text_img(txt, size, fill=TXT, stroke=6, stroke_fill=WHITE, shadow=None):
    f = font(size)
    tmp = Image.new("RGBA", (10, 10))
    td = ImageDraw.Draw(tmp)
    box = td.textbbox((0, 0), txt, font=f, stroke_width=int(stroke * SS))
    w = max(1, box[2] - box[0]) + 8 * SS
    h = max(1, box[3] - box[1]) + 8 * SS
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    off = -box[0] + 4 * SS, -box[1] + 4 * SS
    if shadow:
        d.text((off[0] + shadow[0] * SS, off[1] + shadow[1] * SS), txt, font=f,
               fill=shadow[2], stroke_width=int(stroke * SS), stroke_fill=shadow[2])
    d.text(off, txt, font=f, fill=fill, stroke_width=int(stroke * SS),
           stroke_fill=stroke_fill)
    return downsample(img)


def draw_text_center(canvas, txt, y, size=56, fill=TXT, stroke=7,
                     stroke_fill=WHITE, shadow=None, x=W // 2):
    im = text_img(txt, size, fill, stroke, stroke_fill, shadow)
    canvas.alpha_composite(im, (int(x - im.width / 2 / SS), int(y - im.height / 2 / SS)))
    return im


def draw_text(canvas, txt, x, y, size=40, fill=TXT, stroke=5, stroke_fill=WHITE,
              anchor="lt"):
    im = text_img(txt, size, fill, stroke, stroke_fill)
    w, h = im.width / SS, im.height / SS
    px, py = x, y
    if anchor[0] == "c":
        px -= w / 2
    elif anchor[0] == "r":
        px -= w
    if anchor[1] == "c":
        py -= h / 2
    elif anchor[1] == "b":
        py -= h
    canvas.alpha_composite(im, (int(px), int(py)))
    return im


def pill(canvas, txt, cx, cy, size=36, fg=WHITE, bg=(46, 52, 62), pad=(34, 16),
         border=None, border_w=0):
    f = font(size)
    tmp = ImageDraw.Draw(Image.new("RGBA", (4, 4)))
    box = tmp.textbbox((0, 0), txt, font=f)
    tw, th = (box[2] - box[0]) / SS, (box[3] - box[1]) / SS
    w, h = tw + pad[0] * 2, th + pad[1] * 2
    im = Image.new("RGBA", (int(S(w)), int(S(h))), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, S(w) - 1, S(h) - 1], radius=S(h / 2), fill=bg,
                        outline=border, width=int(border_w * SS) if border else 0)
    d.text((S(pad[0]), S(pad[1]) - box[1] / SS * SS), txt, font=f, fill=fg)
    canvas.alpha_composite(im, (int(cx - w / 2), int(cy - h / 2)))
    return w, h


def name_tag(canvas, name, cx, y_bottom, size=30):
    """ник подписчика над головой — обязательный элемент"""
    label = name if name.startswith("@") else "@" + name
    im = text_img(label, size, fill=WHITE, stroke=6, stroke_fill=(48, 34, 26))
    canvas.alpha_composite(im, (int(cx - im.width / 2 / SS), int(y_bottom - im.height / SS)))
    return im.height / SS
