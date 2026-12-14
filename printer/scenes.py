"""Scene dispatcher: shot id -> set + characters + props.
Cast: Нин (badge), Шеф (glasses/tie/mustache, scale 1.03), Гоша-мастер (orange cap, beard),
Пиццайоло (chef hat, apron), Барбер (beard, apron)."""
from art import *
import set as S_
from chars import draw_stick

FLOOR = 960
NIN_X, BOSS_X = 185, 545
NIN_KW = dict(badge=True)
BOSS_KW = dict(glasses="round", tie=VIOLET, mustache=True)
GOSHA_KW = dict(cap=True, cap_color=ORANGE, beard=True)
COOK_KW = dict(chef=True, mustache=True, apron=True)
BARBER_KW = dict(beard=True, apron=True)

def _nin(canvas, d, mouths, arms, x=NIN_X, scale=1.0, **kw):
    p = dict(NIN_KW); p.update(kw)
    al = p.pop("armL", arms.get("nin_l", 10.0))
    ar = p.pop("armR", arms.get("nin_r", 10.0))
    draw_stick(canvas, x, FLOOR, mouth=mouths.get("nin", 0),
               armL=al, armR=ar,
               phone_arm=ar == "phone" or p.pop("phone_arm", False),
               scale=scale, d=d, **p)

def _boss(canvas, d, mouths, arms, x=BOSS_X, scale=1.03, **kw):
    p = dict(BOSS_KW); p.update(kw)
    al = p.pop("armL", arms.get("boss_l", 10.0))
    ar = p.pop("armR", arms.get("boss_r", 10.0))
    draw_stick(canvas, x, FLOOR, mouth=mouths.get("boss", 0),
               armL=al, armR=ar,
               phone_arm=ar == "phone" or p.pop("phone_arm", False),
               scale=scale, d=d, **p)

def _gosha(canvas, d, x=505, scale=0.98, **kw):
    p = dict(GOSHA_KW); p.update(kw)
    draw_stick(canvas, x, FLOOR, mouth=0, d=d, scale=scale, **p)

def draw(canvas, d, part, mouths, arms, tick=0):
    shot = part["shot"]
    flags = part
    if shot in ("office", "office_printer", "bolts"):
        S_.office_printer(d, tick)
        chars = []
        if not flags.get("no_nin"):
            chars.append(NIN_X)
        chars.append(BOSS_X)
        S_.shadows(d, chars)
        if not flags.get("no_nin"):
            _nin(canvas, d, mouths, arms)
        if flags.get("boss_only_point"):
            _boss(canvas, d, mouths, arms)
        else:
            _boss(canvas, d, mouths, arms,
                  cash=bool(flags.get("cash")), )
        if shot == "bolts":
            S_.bolts_badge(d, 555, 585)
        if flags.get("pill"):
            S_.red_pill(d, flags["pill"], y=700, x0=250, x1=470)
    elif shot == "desk_nin":
        S_.windows_detail(d, "ОФИС")
        S_.floor_line(d)
        S_.desk(d, 320, 690, 803)
        d.rounded_rectangle([S(400), S(640), S(620), S(800)], radius=S(10), fill=PROP, outline=INK, width=S(4))
        d.rectangle([S(416), S(656), S(604), S(742)], outline=INK, width=S(3))
        ctext(d, S(510), S(700), "РАБОТА", F(S(28)), INK)
        ctext(d, S(510), S(772), "…", F(S(28)), GRAY)
        S_.shadows(d, [NIN_X])
        _nin(canvas, d, mouths, arms, armL=45)
    elif shot == "chart":
        S_.windows_detail(d, "ОФИС")
        S_.floor_line(d)
        S_.chart_bars(d)
        S_.shadows(d, [NIN_X])
        _boss(canvas, d, mouths, arms, x=170, armR=130)  # points at board
        _nin(canvas, d, mouths, arms, x=265, scale=0.99)
    elif shot == "chart_table":
        S_.windows_detail(d, "ОФИС")
        S_.floor_line(d)
        S_.chart_table(d)
        S_.shadows(d, [175])
        _nin(canvas, d, mouths, arms, x=175, armR=75)
    elif shot == "autoservice":
        S_.autoservice(d, tools=bool(flags.get("tools")))
        S_.truck(d, 90, 940)
        S_.shadows(d, [585])
        if flags.get("wrench"):
            _gosha(canvas, d, x=585, wrench=True, armR=120, toolbox=False, armL=10)
        else:
            _gosha(canvas, d, x=585, toolbox=True, armL=18, armR=10)
        if flags.get("brake"):
            d.ellipse([S(470), S(880), S(530), S(940)], fill=PROP, outline=INK, width=S(4))
            d.ellipse([S(492), S(902), S(508), S(918)], fill=WHITE, outline=INK, width=S(2))
    elif shot == "pizzeria":
        S_.pizzeria(d, tick)
        S_.shadows(d, [175, 400])
        _nin(canvas, d, mouths, arms, x=175, scale=0.99)
        draw_stick(canvas, 400, FLOOR, mouth=0, armL=10, armR=40, d=d, scale=1.0, **COOK_KW)
    elif shot == "barbershop":
        S_.barbershop(d)
        S_.shadows(d, [270, 590])
        _nin(canvas, d, mouths, arms, x=270, scale=0.99)
        draw_stick(canvas, 590, FLOOR, mouth=0, armL=10, armR=95, d=d, scale=1.0,
                   scissors=True, **BARBER_KW)
    elif shot == "master_office":
        # boss pays master; nin watches (and learns)
        S_.office_printer(d, tick)
        S_.shadows(d, [150, 380, 600])
        _nin(canvas, d, mouths, arms, x=150)
        _boss(canvas, d, mouths, arms, x=380, armR=55, cash=True)
        _gosha(canvas, d, x=600, toolbox=True, armL=16, armR=55)
    elif shot == "desk_min":
        S_.windows_detail(d, "ОФИС")
        S_.floor_line(d)
        S_.poster(d, 60, 380, 220, 520, "ПЛАН", ["", "", ""])
        S_.desk(d, 330, 690, 803)
        d.rounded_rectangle([S(410), S(640), S(630), S(800)], radius=S(10), fill=PROP, outline=INK, width=S(4))
        d.rectangle([S(426), S(656), S(614), S(742)], outline=INK, width=S(3))
        ctext(d, S(520), S(692), "МИНИ-", F(S(26)), INK)
        ctext(d, S(520), S(722), "МУМ", F(S(26)), INK)
        S_.shadows(d, [NIN_X, 560])
        _nin(canvas, d, mouths, arms, x=NIN_X)
        _boss(canvas, d, mouths, arms, x=560, armL=40, armR=40)
    else:
        raise ValueError(f"unknown shot {shot}")
