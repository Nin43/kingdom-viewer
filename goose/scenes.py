"""Scene dispatcher for boss-goose skit: ref5 framing (hero ~372px, FLOOR=955)."""
from art import *
import set
from chars import draw_stick, draw_stick_lying, draw_stick_sitting, draw_goose

FLOOR = set.FLOOR
CSC = 1.94                # hero scale — ref5 framing (head top ~578, feet 955)
NIN_X = 207
BOSS_KW = dict(glasses="round", tie=VIOLET, mustache=True)

def _g(part, key, default):
    gest = part.get("gest", {})
    return gest.get(key, default)

def _nin(canvas, d, part, mouths, x=NIN_X, scale=CSC, mood="smile", **kw):
    m = mouths.get("nin", 0)
    if m == 0:
        m = {"angry": 5, "flat": 1, "smile": 0}[mood]
    angry = mood == "angry"
    draw_stick(canvas, x, FLOOR, mouth=m, angry=angry, badge=True, d=d, scale=scale,
               armL=_g(part, "nin_l", kw.pop("armL", 10.0)),
               armR=_g(part, "nin_r", kw.pop("armR", 10.0)), **kw)

def _boss(canvas, d, part, mouths, x, scale=CSC, armL=10.0, armR=10.0, **kw):
    idle = kw.pop("idle_mouth", 1)
    m = mouths.get("boss", 0)
    if m == 0:
        m = idle
    draw_stick(canvas, x, FLOOR, mouth=m, d=d, scale=scale,
               armL=_g(part, "boss_l", armL), armR=_g(part, "boss_r", armR), **BOSS_KW, **kw)

def _home(d, shelf=True):
    set.base(d)
    set.window(d, 35, 325, buildings=True)
    if shelf:
        set.bookshelf(d, 585, 335)

def _kitchen(d):
    set.base(d)
    set.window(d, 35, 325, buildings=True)
    set.cabinet(d, 310, 380)
    set.shelf_boxes(d, 530, 335)

def _office(d):
    set.base(d)
    set.window(d, 30, 310, buildings=False)
    set.window(d, 255, 310, buildings=False)
    set.ofis_sign(d, 245, 250)
    set.wall_clock(d, 505, 240)

# ----------------------------------------------------------------- shots

def shot_office(canvas, d, part, mouths, arms):
    _office(d)
    # boss at desk with СРОЧНО paper
    set.desk(d, 420, 645, 810)
    _boss(canvas, d, part, mouths, x=535, scale=1.5, armL=58, armR=14)
    # paper in boss hand
    px, py = S(398), S(730)
    d.rounded_rectangle([px, py, px + S(74), py + S(96)], radius=S(4),
                        fill=WHITE, outline=INK, width=S(3))
    ctext(d, px + S(37), py + S(18), "СРОЧНО", F(S(13)), SALMON)
    for i in range(3):
        d.line([(px + S(10), py + S(38) + i * S(18)), (px + S(64), py + S(38) + i * S(18))],
               fill=PROP_EDGE, width=S(3))
    mood = part.get("mood", "angry")
    if mood == "angry":
        _nin(canvas, d, part, mouths, x=185, mood="angry", armL=120, armR=120)
    else:
        _nin(canvas, d, part, mouths, x=185, mood="smile", armL=10, armR=28)
    set.shadows(d, [185, 535])

def shot_kitchen(canvas, d, part, mouths, arms):
    _kitchen(d)
    var = part.get("var")
    if var == "clock":
        set.wall_clock(d, 360, 240)
        set.redbox(d, 428, 452, 580, 520, "17:45")
    set.counter(d, 330, 672, 800)
    if var == "listen":
        set.yellow_banner(d, 372, 452, 646, 516, "НЕ ПЕРЕБИВАЕТ", tsize=22)
    mood = part.get("mood", "flat")
    if mood == "angry":
        _nin(canvas, d, part, mouths, mood="angry", armL=18, armR=66)
    elif mood == "rage":
        _nin(canvas, d, part, mouths, mood="angry", armL=120, armR=120)
    else:
        _nin(canvas, d, part, mouths, mood="flat", armL=14, armR=38)
    set.shadows(d, [NIN_X])

def shot_sofa(canvas, d, part, mouths, arms):
    _home(d)
    set.sofa(d, 40, 680)
    draw_stick_lying(canvas, 200, 857, mouth=1, scale=CSC, d=d)
    plant_at = None

def shot_reels(canvas, d, part, mouths, arms):
    _home(d)
    _nin(canvas, d, part, mouths, x=150, mood="smile", armL=10, armR=68, reels_phone=True)
    set.reels_panel(d, 262, 420, 690, 985)
    set.shadows(d, [150])

def shot_gpt(canvas, d, part, mouths, arms):
    _home(d)
    var = part.get("var", "master")
    set.desk(d, 255, 692, 800)
    rect = set.monitor(d, 300, 505, 622, 758)
    set.gpt_screen(d, rect, var)
    set.plant(d, 662, 796, s=0.75)
    _nin(canvas, d, part, mouths, x=185, mood="smile", armL=10, armR=52)
    set.shadows(d, [185])

def shot_mult(canvas, d, part, mouths, arms):
    _home(d)
    var = part.get("var", "goose")
    sign = {"goose": "НАЧАЛЬНИК → ГУСЬ", "coop": "ОФИС → КУРЯТНИК"}.get(var)
    set.desk(d, 255, 692, 800)
    rect = set.monitor(d, 285, 500, 640, 768)
    if var == "details":
        set.gpt_screen(d, rect, "details")
    elif var == "coop":
        set.goose_screen(d, rect, with_house=True)
    else:
        set.goose_screen(d, rect, with_house=False)
    set.plant(d, 662, 796, s=0.75)
    if sign:
        set.yellow_banner(d, 55, 240, 668, 302, sign, tsize=26)
    _nin(canvas, d, part, mouths, x=185, mood="smile", armL=10, armR=52)
    set.shadows(d, [185])

def shot_profile(canvas, d, part, mouths, arms):
    _home(d)
    btn2 = part.get("btn2", "МОИ ПЕРВЫЕ МУЛЬТЫ")
    _nin(canvas, d, part, mouths, x=150, mood="smile", armL=10, armR=66, reels_phone=True)
    set.profile_panel(d, 262, 420, 690, 985, btn2=btn2)
    set.shadows(d, [150])

def shot_calendar(canvas, d, part, mouths, arms):
    _home(d, shelf=False)
    set.bookshelf(d, 600, 335, rows=2)
    set.calendar_panel(d, 400, 430, 660, 900)
    set.plant(d, 668, FLOOR, s=0.9)
    _nin(canvas, d, part, mouths, x=225, mood="smile", armL=10, armR=78)
    set.shadows(d, [225])

def shot_bosschat(canvas, d, part, mouths, arms):
    _office(d)
    _boss(canvas, d, part, mouths, x=205, scale=CSC, armL=10, armR=66,
          reels_phone=True, idle_mouth=0)
    set.chat_panel(d, 345, 425, 695, 985)
    set.shadows(d, [205])

def shot_like(canvas, d, part, mouths, arms):
    _home(d)
    set.yellow_banner(d, 40, 330, 330, 388, "ИСКРЕННЕ.", tsize=22)
    _nin(canvas, d, part, mouths, x=150, mood="smile", armL=10, armR=66, reels_phone=True)
    set.chat_panel(d, 345, 425, 695, 985, like=True)
    set.shadows(d, [150])

def shot_tv(canvas, d, part, mouths, arms):
    _home(d)
    set.yellow_banner(d, 40, 240, 680, 302, "МЫСЛИ → МУЛЬТИКИ", tsize=26)
    set.desk(d, 255, 692, 800)
    rect = set.monitor(d, 285, 500, 640, 768)
    set.goose_screen(d, rect, with_house=True)
    set.plant(d, 662, 796, s=0.75)
    _nin(canvas, d, part, mouths, x=185, mood="smile", armL=10, armR=52)
    set.shadows(d, [185])

def shot_vacation(canvas, d, part, mouths, arms):
    _home(d)
    set.sofa(d, 40, 680)
    set.coffee_table(d, 445, 868)
    set.kettle(d, 445, 864, s=0.85)
    set.yellow_banner(d, 300, 430, 690, 490, "ЧАЙНИК В ОТПУСКЕ", tsize=21)
    set.plant(d, 668, FLOOR, s=0.85)
    m = mouths.get("nin", 0)
    draw_stick_sitting(canvas, 285, 857, FLOOR, mouth=m, badge=True, scale=CSC, d=d)

def shot_geese(canvas, d, part, mouths, arms):
    _home(d)
    set.yellow_banner(d, 330, 330, 700, 392, "НА ВСЕХ ХВАТИТ", tsize=24)
    set.plant(d, 655, FLOOR, s=1.0)
    draw_goose(canvas, 470, FLOOR, scale=1.05, tie=SALMON, facing=1, d=d)
    draw_goose(canvas, 585, FLOOR, scale=0.88, facing=-1, d=d)
    # small goose peeking from behind plant pot
    draw_goose(canvas, 690, FLOOR, scale=0.55, facing=-1, d=d)
    _nin(canvas, d, part, mouths, x=250, mood="smile", armL=10, armR=58)
    set.shadows(d, [250])

SHOTS = {
    "office": shot_office,
    "kitchen": shot_kitchen,
    "sofa": shot_sofa,
    "reels": shot_reels,
    "gpt": shot_gpt,
    "mult": shot_mult,
    "profile": shot_profile,
    "calendar": shot_calendar,
    "bosschat": shot_bosschat,
    "like": shot_like,
    "tv": shot_tv,
    "vacation": shot_vacation,
    "geese": shot_geese,
}

def draw(canvas, d, part, mouths, arms, tick=0):
    SHOTS[part["shot"]](canvas, d, part, mouths, arms)
