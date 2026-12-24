"""Scene dispatcher for the coffee-machine skit (ref6 framing: smaller chars, FLOOR=920).
Hero ~290px at CSC=1.55 (mixed-unit engine: real height = 185.5*CSC). Mouth keys: nin / masha / dir."""
from art import *
import set
from chars import draw_stick, draw_stick_sitting

FLOOR = set.FLOOR
CSC = 1.55

def _g(part, key, default):
    gest = part.get("gest", {})
    return gest.get(key, default)

def _mouth(mouths, key, idle=1):
    m = mouths.get(key, 0)
    return m if m else idle

def _nin(canvas, d, part, mouths, x, scale=CSC, armL=10.0, armR=10.0, **kw):
    draw_stick(canvas, x, FLOOR, mouth=_mouth(mouths, "nin", kw.pop("idle", 1)),
               glasses="square", badge=True, d=d, scale=scale,
               armL=_g(part, "nin_l", armL), armR=_g(part, "nin_r", armR), **kw)

def _masha(canvas, d, part, mouths, x, scale=CSC, armL=10.0, armR=10.0, **kw):
    draw_stick(canvas, x, FLOOR, mouth=_mouth(mouths, "masha", kw.pop("idle", 1)),
               hair="bob", d=d, scale=scale,
               armL=_g(part, "masha_l", armL), armR=_g(part, "masha_r", armR), **kw)

def _dir(canvas, d, part, mouths, x, scale=CSC, armL=10.0, armR=10.0, **kw):
    draw_stick(canvas, x, FLOOR, mouth=_mouth(mouths, "dir", kw.pop("idle", 1)),
               cap=True, mustache=True, tie=INK, d=d, scale=scale,
               armL=_g(part, "dir_l", armL), armR=_g(part, "dir_r", armR), **kw)

def _colleague(canvas, d, x, scale=CSC, mouth=1, armL=10.0, armR=10.0, **kw):
    draw_stick(canvas, x, FLOOR, mouth=mouth, d=d, scale=scale,
               armL=armL, armR=armR, **kw)

def _office(d, plant_at=None, cooler=True):
    set.base(d)
    set.window_grid(d, 30, 290)
    if cooler:
        set.water_cooler(d, 252)
    set.graph_poster(d, 365, 330)
    set.clock9(d, 480, 250)
    set.shelf_binders(d, 570, 290)
    if plant_at:
        set.plant(d, plant_at, FLOOR, s=0.8)

# ----------------------------------------------------------------- shots

def shot_card(canvas, d, part, mouths, arms):
    """s01: Маша collecting, big НА ПОДАРОК 2 000 ₽ card."""
    _office(d)
    set.occasion_card(d, 230, 490, 260, 100, "НА ПОДАРОК:", "2 000 ₽")
    _masha(canvas, d, part, mouths, x=560, armL=70, armR=10, idle=0)
    _nin(canvas, d, part, mouths, x=120)
    set.shadows(d, [120, 560])

def shot_nin_desk(canvas, d, part, mouths, arms):
    """Нин at his desk with laptop РАБОТА + mug; vars: coffee3, bigx."""
    _office(d)
    var = part.get("var")
    set.desk(d, 380, 690, 790)
    set.laptop(d, 575, 790, "РАБОТА")
    set.mug_on(d, 445, 790, "КОФЕ")
    seat = 800
    m = _mouth(mouths, "nin", 1)
    if var == "bigx":
        draw_stick_sitting(canvas, 262, seat, FLOOR, mouth=m, glasses="square",
                           badge=True, scale=CSC, armL=14, armR=26, d=d)
        set.big_x(d, 360, 600, 120)
    else:  # coffee3: packet in raised right hand
        armR = 40.0
        draw_stick_sitting(canvas, 262, seat, FLOOR, mouth=m, glasses="square",
                           badge=True, scale=CSC, armL=14, armR=armR, d=d)
        # packet at the actual right-hand position (mirrors chars.py mixed units:
        # SS-space = S(anchor) +/- sc*offset; real space = half of that)
        import math as _m
        sc = CSC
        hx_ss = S(262 + 17 * sc + 54 * sc * _m.sin(_m.radians(armR)))
        hy_ss = S(seat - 73 * sc + 54 * sc * _m.cos(_m.radians(armR)))
        pw, ph = int(52 * sc), int(68 * sc)
        x0p, y0p = hx_ss - pw // 2, hy_ss - ph + int(10 * sc)
        d.rounded_rectangle([x0p, y0p, x0p + pw, y0p + ph], radius=S(4),
                            fill=WHITE, outline=INK, width=S(3))
        ctext(d, x0p + pw // 2, y0p + int(ph * 0.30), "КОФЕ", F(S(int(11 * sc))), INK)
        ctext(d, x0p + pw // 2, y0p + int(ph * 0.62), "3 в 1", F(S(int(12 * sc))), INK)
    set.shadows(d, [262])

def shot_masha_box(canvas, d, part, mouths, arms):
    """s03: Маша with collection box + coins; Нин aside."""
    _office(d)
    _masha(canvas, d, part, mouths, x=470, armL=72, armR=72, idle=0)
    set.collection_box(d, 470, 818, 200, 105, "НА ПОДАРОК")
    set.coins(d, 470, 700, n=3)
    _nin(canvas, d, part, mouths, x=150, armR=40)
    set.shadows(d, [150, 470])

def shot_trio(canvas, d, part, mouths, arms):
    """s04: colleagues always find a reason."""
    _office(d)
    _colleague(canvas, d, 180, mouth=0, armR=30, mug=True)
    _colleague(canvas, d, 360, mouth=0, armR=75)
    set.balloon(d, 448, 585, s=0.9)
    _colleague(canvas, d, 560, mouth=0, armL=20, armR=20)
    set.shadows(d, [180, 360, 560])

def shot_occasion(canvas, d, part, mouths, arms):
    """s05-s07: occasion symbol centered over collection box."""
    _office(d)
    var = part.get("var", "balloon")
    if var == "balloon":
        set.balloon(d, 360, 580)
    elif var == "rings":
        set.rings(d, 360, 590)
    else:
        set.suitcase(d, 360, 700)
    set.collection_box(d, 360, 880, 230, 110, "НА ПОДАРОК")
    _colleague(canvas, d, 130, scale=1.44)
    _colleague(canvas, d, 590, scale=1.44)
    set.shadows(d, [130, 590])

def shot_box_line(canvas, d, part, mouths, arms):
    """s08: queue of colleagues dropping coins into НА НОВУЮ ЖИЗНЬ box."""
    _office(d)
    set.collection_box(d, 560, 880, 215, 125, "НА НОВУЮ ЖИЗНЬ")
    set.coins(d, 560, 755, n=3)
    _colleague(canvas, d, 420, mouth=0, armR=42)
    _colleague(canvas, d, 280, scale=1.47)
    _colleague(canvas, d, 140, scale=1.45)
    set.shadows(d, [140, 280, 420])

def shot_phone(canvas, d, part, mouths, arms):
    """Big chat phone + character holding a phone at left."""
    _office(d)
    var = part.get("var", "chat1")
    who = part.get("who", "masha")
    rows = {
        "chat1":   [("КОЛЛЕГИ!", 0), ("ХОТИМ КОФЕМАШИНУ", 0)],
        "chat2":   [("КОФЕМАШИНУ", 0), ("ДИРЕКТОРУ", 0), ("ПО 2 000 ₽", 1)],
        "dialog1a":[("СООБЩЕНИЕ ВИДЕЛ?", 0)],
        "dialog1b":[("СООБЩЕНИЕ ВИДЕЛ?", 0), ("ВИДЕЛ.", 0)],
        "dialog2a":[("СООБЩЕНИЕ ВИДЕЛ?", 0), ("ВИДЕЛ.", 0), ("ПОЧЕМУ НЕ ПЕРЕВЁЛ?", 0)],
        "dialog2b":[("СООБЩЕНИЕ ВИДЕЛ?", 0), ("ВИДЕЛ.", 0), ("ПОЧЕМУ НЕ ПЕРЕВЁЛ?", 0),
                    ("ЭТО ЖЕ ДОБРОВОЛЬНО", 0)],
        "list":    [("МАША  ✓", 0), ("САША  ✓", 0), ("ОЛЯ  ✓", 0), ("НИН", 2)],
        "beans":   [("КОЛЛЕГИ...", 0), ("К КОФЕМАШИНЕ", 0), ("НУЖНЫ ЕЩЁ ЗЁРНА", 1)],
    }[var]
    rect = set.big_phone(d, 375, 425, 690, 430 + 120 + len(rows) * 68 + 40)
    set.chat_rows(d, rect, rows)
    if who == "nin":
        _nin(canvas, d, part, mouths, x=155, armR=42, phone=True)
    else:
        _masha(canvas, d, part, mouths, x=155, armR=42, phone=True)
    set.shadows(d, [155])

def shot_director_mug(canvas, d, part, mouths, arms):
    """s12: director at the table with his plain mug; Маша campaigning."""
    _office(d)
    set.nameplate(d, 390, 430, "ДИРЕКТОР")
    set.table(d, 250, 545, 790)
    set.mug_on(d, 455, 790, "КОФЕ")
    draw_stick_sitting(canvas, 370, 800, FLOOR, mouth=_mouth(mouths, "dir", 1),
                       cap=True, mustache=True, scale=CSC, armL=14, armR=18, d=d)
    _masha(canvas, d, part, mouths, x=620, scale=1.48, armL=68, idle=0)
    set.shadows(d, [370, 620])

def shot_masha_nin(canvas, d, part, mouths, arms):
    """Two-shot Маша vs Нин; vars: talk, wallet, words, wallet_grab."""
    _office(d)
    var = part.get("var", "talk")
    if var == "wallet":
        _nin(canvas, d, part, mouths, x=200, armR=42, wallet=True)
        _masha(canvas, d, part, mouths, x=480, armL=58, idle=0)
    elif var == "wallet_grab":
        _nin(canvas, d, part, mouths, x=200, armR=95)
        _masha(canvas, d, part, mouths, x=480, armL=10, armR=68, wallet=True, idle=5)
    elif var == "words":
        _nin(canvas, d, part, mouths, x=200, armR=55)
        _masha(canvas, d, part, mouths, x=480, armL=55, idle=5)
    else:  # talk
        _nin(canvas, d, part, mouths, x=200)
        _masha(canvas, d, part, mouths, x=480, armL=65, idle=0)
    set.shadows(d, [200, 480])

def shot_poster(canvas, d, part, mouths, arms):
    """s22: ЖМОТ poster at the entrance."""
    _office(d, cooler=False)
    set.prohodnaya(d, 270, 700, 420)
    set.poster_zmot(d, 400, 495, 215, 265)
    _masha(canvas, d, part, mouths, x=150, armR=60, idle=5)
    _nin(canvas, d, part, mouths, x=662, scale=1.44)
    set.shadows(d, [150, 662])

def shot_checks(canvas, d, part, mouths, arms):
    """s26: choose your payment — two receipt cards + ЖАЛКО?"""
    _office(d)
    set.check_card(d, 218, 460, 285, 95, "МИНУС 2 000 ₽")
    set.check_card(d, 218, 575, 285, 95, "НЕДЕЛЯ УПРЁКОВ")
    ctext(d, S(360), S(710), "ЖАЛКО?", F(S(24)), INK)
    _nin(canvas, d, part, mouths, x=110)
    _masha(canvas, d, part, mouths, x=590, armL=62, idle=0)
    set.shadows(d, [110, 590])

def shot_masha_box2(canvas, d, part, mouths, arms):
    """s27: Маша holds the ОТ КОЛЛЕКТИВА box; Нин objects."""
    _office(d)
    _masha(canvas, d, part, mouths, x=480, armL=72, armR=72, idle=5)
    set.collection_box(d, 480, 818, 205, 105, "ОТ КОЛЛЕКТИВА")
    _nin(canvas, d, part, mouths, x=170, armR=60)
    set.shadows(d, [170, 480])

def shot_machine(canvas, d, part, mouths, arms):
    """The PREMIUM machine; vars: base (bought), nin_mug, grab."""
    _office(d)
    var = part.get("var", "base")
    set.table(d, 395, 685, 780)
    set.coffee_machine(d, 440, 780, 200, 210)
    if var == "nin_mug":
        _nin(canvas, d, part, mouths, x=190, armR=48, mug=True, idle=0)
        set.shadows(d, [190])
    elif var == "grab":
        _nin(canvas, d, part, mouths, x=150, armR=70, mug=True)
        _masha(canvas, d, part, mouths, x=360, scale=1.47, armL=115, idle=5)
        set.shadows(d, [150, 360])
    else:
        set.nameplate(d, 620, 445, "ДИРЕКТОР", w=150, h=42)
        _masha(canvas, d, part, mouths, x=150, armR=45, idle=0)
        _dir(canvas, d, part, mouths, x=630, scale=1.47, armL=35, idle=0)
        set.shadows(d, [150, 630])

def shot_trio_dir(canvas, d, part, mouths, arms):
    """s29: director thanks everyone."""
    _office(d)
    set.nameplate(d, 580, 420, "ДИРЕКТОР")
    _nin(canvas, d, part, mouths, x=150, scale=1.44)
    _masha(canvas, d, part, mouths, x=365, scale=1.44, idle=0)
    _dir(canvas, d, part, mouths, x=580, scale=1.47, armL=40, armR=40, idle=0)
    set.shadows(d, [150, 365, 580])

def shot_nin_win(canvas, d, part, mouths, arms):
    """s30: Нин vindicated — arm up."""
    _office(d)
    _nin(canvas, d, part, mouths, x=230, armL=10, armR=165, idle=0)
    _masha(canvas, d, part, mouths, x=480, scale=1.45)
    _dir(canvas, d, part, mouths, x=645, scale=1.47)
    set.shadows(d, [230, 480, 645])

def shot_stare(canvas, d, part, mouths, arms):
    """s31: everyone looks at Нин; heavy silence."""
    _office(d, cooler=False, plant_at=700)
    _nin(canvas, d, part, mouths, x=130, scale=1.42)
    _masha(canvas, d, part, mouths, x=315, scale=1.42)
    _colleague(canvas, d, 490, scale=1.42)
    _dir(canvas, d, part, mouths, x=640, scale=1.42)
    set.shadows(d, [130, 315, 490, 640])

SHOTS = {
    "card": shot_card,
    "nin_desk": shot_nin_desk,
    "masha_box": shot_masha_box,
    "trio": shot_trio,
    "occasion": shot_occasion,
    "box_line": shot_box_line,
    "phone": shot_phone,
    "director_mug": shot_director_mug,
    "masha_nin": shot_masha_nin,
    "poster": shot_poster,
    "checks": shot_checks,
    "masha_box2": shot_masha_box2,
    "machine": shot_machine,
    "trio_dir": shot_trio_dir,
    "nin_win": shot_nin_win,
    "stare": shot_stare,
}

def draw(canvas, d, part, mouths, arms, tick=0):
    SHOTS[part["shot"]](canvas, d, part, mouths, arms)
