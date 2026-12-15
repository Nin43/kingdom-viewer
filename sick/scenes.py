"""Scene dispatcher for sick-leave skit: ref4 framing (hero ~388px tall, FLOOR=975).
Shots: phone (home + boss phone panel), therm, instr, call40, chart, virus, logic,
write10, fridge, payments, desk, password, bed, sicknote, office, podmena, premia."""
import chars, set as S_
from chars import draw_stick
from art import *

FLOOR = S_.FLOOR
CSC = 2.03                # hero scale — ref4 framing (hero ~388px: head top ~585, feet 975)
NIN_X = 195

NIN_KW = dict(badge=True)
BOSS_KW = dict(glasses="round", tie=VIOLET, mustache=True)
SAD_SHOTS = {"phone", "therm", "instr", "call40", "chart", "virus", "logic",
             "write10", "payments", "desk", "password", "sicknote", "premia"}
NO_BAND = {"fridge", "bed", "office", "podmena"}

def _g(part, key, default):
    return float(part.get("gest", {}).get(key, default))

def _nin(canvas, d, part, mouths, x=NIN_X, scale=CSC, sad=True, band=True,
         armL=10.0, armR=10.0, silent_mouth=None, **kw):
    p = dict(NIN_KW); p.update(kw)
    m = mouths.get("nin", 0)
    if m == 0:
        m = silent_mouth if silent_mouth is not None else (5 if sad else 0)
    draw_stick(canvas, x, FLOOR, mouth=m, armL=_g(part, "nin_l", armL),
               armR=_g(part, "nin_r", armR), d=d, scale=scale, band=band, **p)

def _boss_in_panel(canvas, d, mouths, x0=395, y0=505, x1=675, y1=975):
    S_.boss_panel(d, x0, y0, x1, y1)
    m = mouths.get("boss", 0)
    draw_stick(canvas, (x0 + x1) // 2, y1 - 20, mouth=m, armL=115.0, armR=10.0,
               d=d, scale=1.49, **BOSS_KW)

def draw(canvas, d, part, mouths, arms, tick=0):
    shot = part["shot"]
    sad = shot in SAD_SHOTS
    band = shot not in NO_BAND

    if shot == "phone":
        S_.home(d)
        S_.shadows(d, [NIN_X])
        _boss_in_panel(canvas, d, mouths)
        _nin(canvas, d, part, mouths, sad=sad, band=band, phone=True, armR=122.0)
    elif shot == "therm":
        S_.home(d)
        S_.temp_panel(d)
        S_.shadows(d, [NIN_X])
        _nin(canvas, d, part, mouths, sad=sad, band=band, thermo=True, armR=70.0)
    elif shot == "instr":
        S_.home(d)
        S_.button_board(d)
        S_.shadows(d, [NIN_X])
        _nin(canvas, d, part, mouths, sad=sad, band=band, booklet=True, armR=70.0)
    elif shot == "call40":
        S_.home(d)
        S_.call40_panel(d)
        S_.shadows(d, [NIN_X])
        _nin(canvas, d, part, mouths, sad=sad, band=band, phone=True, armR=122.0)
    elif shot == "chart":
        S_.home(d)
        S_.chart_panel(d)
        S_.shadows(d, [NIN_X])
        _nin(canvas, d, part, mouths, sad=sad, band=band, armR=118.0)
    elif shot == "virus":
        S_.home(d)
        S_.virus_panel(d)
        S_.shadows(d, [NIN_X])
        _nin(canvas, d, part, mouths, sad=sad, band=band, armR=118.0)
    elif shot == "logic":
        S_.home(d)
        S_.logic_panel(d, hl=int(part.get("hl", 0)))
        S_.shadows(d, [NIN_X])
        _nin(canvas, d, part, mouths, sad=sad, band=band, phone=True, armR=122.0)
    elif shot == "write10":
        S_.home(d)
        S_.write10_panel(d)
        S_.shadows(d, [NIN_X])
        _nin(canvas, d, part, mouths, sad=sad, band=band, phone=True, armR=122.0)
    elif shot == "fridge":
        S_.kitchen(d)
        S_.fridge(d)
        S_.shadows(d, [285])
        _nin(canvas, d, part, mouths, x=285, sad=False, band=False, mug=True,
             armR=52.0, silent_mouth=2)
    elif shot == "payments":
        S_.home(d)
        S_.payments_panel(d)
        S_.shadows(d, [NIN_X])
        _nin(canvas, d, part, mouths, sad=sad, band=band, armR=118.0)
    elif shot == "desk":
        S_.home(d, sofa=False)
        S_.desk_work(d)
        if part.get("redbox"):
            S_.redbox(d, 320, 480, 690, 585, part["redbox"])
        S_.shadows(d, [140])
        _nin(canvas, d, part, mouths, x=140, sad=sad, band=band, armR=35.0)
    elif shot == "password":
        S_.home(d)
        S_.password_panel(d)
        S_.shadows(d, [NIN_X])
        _nin(canvas, d, part, mouths, sad=sad, band=band, armR=30.0)
    elif shot == "bed":
        S_.window4(d)
        S_.floor_line(d)
        S_.bed(d)
        S_.meeting_panel(d)
        S_.shadows(d, [230])
        _nin(canvas, d, part, mouths, x=230, sad=True, band=False, phone=True, armR=122.0)
        S_.blanket(d, 230)
    elif shot == "sicknote":
        S_.home(d)
        S_.sicknote_panel(d)
        S_.shadows(d, [NIN_X])
        _nin(canvas, d, part, mouths, sad=sad, band=band, armR=118.0)
    elif shot == "office":
        S_.office(d)
        # colleague behind desk
        draw_stick(canvas, 580, FLOOR, mouth=1, armL=10, armR=10, d=d, scale=CSC)
        S_.desk_work(d)
        if part.get("redbox"):
            S_.redbox(d, 265, 455, 670, 560, part["redbox"])
        S_.shadows(d, [125])
        _nin(canvas, d, part, mouths, x=125, sad=False, band=False, armR=10.0)
    elif shot == "podmena":
        S_.office(d)
        S_.podmena_panel(d, hl=int(part.get("hl", 0)))
        S_.shadows(d, [170])
        _nin(canvas, d, part, mouths, x=170, sad=False, band=False, armR=118.0)
    elif shot == "premia":
        S_.home(d)
        S_.premia_panel(d)
        S_.shadows(d, [NIN_X])
        _nin(canvas, d, part, mouths, sad=sad, band=band, phone=True, armR=122.0)
    else:
        raise ValueError(f"unknown shot {shot}")
