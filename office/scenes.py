"""Shot dispatcher: background + character placement per shot id."""
import set as SET
import chars as CH
from art import *

NIN_KW   = dict(badge=True)
BOSS_KW  = dict(glasses="round", tie=VIOLET, mustache=True)
LAND_KW  = dict(cap=True)

def _nin(canvas, cx, floor, mouth, arms, gest):
    return CH.draw_stick(canvas, cx, floor, mouth=mouth,
                         armL=arms.get("nin_l", 10), armR=arms.get("nin_r", 10),
                         phone_arm=gest.get("nin_r") == "phone", scale=1.0, **NIN_KW)

def _boss(canvas, cx, floor, mouth, arms):
    return CH.draw_stick(canvas, cx, floor, mouth=mouth,
                         armL=arms.get("boss_l", 10), armR=arms.get("boss_r", 10),
                         scale=1.03, **BOSS_KW)

def _land(canvas, cx, floor, mouth, scale=0.62, armR=60):
    return CH.draw_stick(canvas, cx, floor, mouth=mouth, armL=10, armR=armR,
                         phone_arm=True, scale=scale, **LAND_KW)

def draw(canvas, d, part, mouths, arms):
    """mouths: dict char->state; arms: dict posekey->angle (or 'phone' via gest)."""
    shot = part["shot"]
    gest = part.get("gest", {})
    mn = mouths.get("nin", 0)
    mb = mouths.get("boss", 0)
    ml = mouths.get("land", 0)
    phone_nin = gest.get("nin_r") == "phone"

    if shot == "office":
        SET.office(d, (10, 0))
        _nin(canvas, 190, 970, mn, arms, gest)
        _boss(canvas, 553, 970, mb, arms)

    elif shot == "office_clock9":
        SET.office(d, (9, 0))
        SET.red_pill(d, "08:00:08 — НИ СЕКУНДОЙ ПОЗЖЕ")
        _nin(canvas, 190, 970, mn, arms, gest)
        _boss(canvas, 553, 970, mb, arms)

    elif shot == "office_laptop":
        SET.desk_laptop(d, "РАБОТА С 9 ДО 18")
        CH.draw_stick(canvas, 200, 970, mouth=mn,
                      armL=arms.get("nin_l", 10), armR=arms.get("nin_r", 72), **NIN_KW)

    elif shot == "office_work":
        SET.desk_laptop(d, "РАБОТА", label="БУХГАЛТЕРИЯ")
        CH.draw_stick(canvas, 200, 970, mouth=mn,
                      armL=arms.get("nin_l", 10), armR=arms.get("nin_r", 72), **NIN_KW)

    elif shot == "calendar5":
        SET.calendar(d, "5")
        CH.draw_stick(canvas, 185, 970, mouth=mn,
                      armL=arms.get("nin_l", 10), armR=arms.get("nin_r", 55), **NIN_KW)

    elif shot == "calendar12":
        SET.calendar(d, "12")
        CH.draw_stick(canvas, 185, 970, mouth=mn,
                      armL=arms.get("nin_l", 10), armR=arms.get("nin_r", 55), **NIN_KW)

    elif shot == "phone_land":
        SET.office(d, (10, 0))
        CH.draw_stick(canvas, 180, 970, mouth=mn,
                      armL=arms.get("nin_l", 10), phone_arm=True, **NIN_KW)
        SET.phone_panel(d, "АРЕНДОДАТЕЛЬ")
        _land(canvas, 541, 950, ml)
        # green call button
        d.ellipse([S(505), S(990), S(575), S(1050)], fill=GREEN, outline=INK, width=S(3))

    elif shot == "kitchen":
        SET.kitchen(d)
        CH.draw_stick(canvas, 215, 970, mouth=mn,
                      armL=arms.get("nin_l", 10), armR=arms.get("nin_r", 65), **NIN_KW)

    elif shot == "report":
        SET.report_desk(d)
        CH.draw_stick(canvas, 195, 970, mouth=mn,
                      armL=arms.get("nin_l", 10), armR=arms.get("nin_r", 70), **NIN_KW)

    elif shot == "card_nin":
        SET.card(d, "НИН", "ОТЧЁТ НЕ СДАЛ", "ПОДВЁЛ КОМПАНИЮ")
        CH.draw_stick(canvas, 180, 970, mouth=mn,
                      armL=arms.get("nin_l", 10), armR=arms.get("nin_r", 80), **NIN_KW)

    elif shot == "card_comp":
        SET.card(d, "КОМПАНИИ", "ДЕНЬГИ НЕ ПРИШЛИ", "ОБСТОЯТЕЛЬСТВА")
        CH.draw_stick(canvas, 180, 970, mouth=mn,
                      armL=arms.get("nin_l", 10), armR=arms.get("nin_r", 80), **NIN_KW)

    elif shot == "chat":
        SET.office(d, (10, 0))
        CH.draw_stick(canvas, 180, 970, mouth=mn,
                      armL=arms.get("nin_l", 10), phone_arm=True, **NIN_KW)
        SET.chat_content(d)

    elif shot == "balance":
        SET.office(d, (10, 0))
        CH.draw_stick(canvas, 180, 970, mouth=mn,
                      armL=arms.get("nin_l", 10), phone_arm=True, **NIN_KW)
        SET.balance_content(d)

    elif shot == "door":
        SET.door(d)
        CH.draw_stick(canvas, 285, 970, mouth=mn,
                      armL=arms.get("nin_l", 10), armR=arms.get("nin_r", 10), **NIN_KW)

    elif shot == "boat":
        SET.boat(d)
        CH.draw_stick(canvas, 280, 865, mouth=mn, armL=10,
                      armR=arms.get("nin_r", 10), scale=0.95, **NIN_KW)
        CH.draw_stick(canvas, 465, 865, mouth=mb, armL=10,
                      armR=arms.get("boss_r", 45), scale=0.98, **BOSS_KW)
        SET.boat_front(d)

    elif shot == "grechka":
        SET.grechka(d)
        CH.draw_stick(canvas, 195, 970, mouth=mn,
                      armL=arms.get("nin_l", 10), armR=arms.get("nin_r", 70), **NIN_KW)

    elif shot == "msg_fri":
        SET.office(d, (10, 0))
        CH.draw_stick(canvas, 180, 970, mouth=mn,
                      armL=arms.get("nin_l", 10), phone_arm=True, **NIN_KW)
        SET.msg_friday_content(d, part.get("stage", 1))

    elif shot == "boss_call":
        SET.office(d, (10, 0))
        CH.draw_stick(canvas, 180, 970, mouth=mn,
                      armL=arms.get("nin_l", 10), phone_arm=True, **NIN_KW)
        SET.phone_panel(d, "ШЕФ")
        CH.draw_stick(canvas, 541, 950, mouth=mb, armL=10, armR=55,
                      scale=0.6, phone_arm=True, **BOSS_KW)
        d.ellipse([S(505), S(990), S(575), S(1050)], fill=GREEN, outline=INK, width=S(3))

    elif shot == "msg_nin":
        SET.office(d, (10, 0))
        CH.draw_stick(canvas, 180, 970, mouth=mn,
                      armL=arms.get("nin_l", 10), phone_arm=True, **NIN_KW)
        SET.msg_nin_content(d)

    elif shot == "cta":
        SET.floor_line(d)
        SET.cta_phone(canvas, d)
        CH.draw_stick(canvas, 130, 970, mouth=mn,
                      armL=arms.get("nin_l", 10), armR=arms.get("nin_r", 135), **NIN_KW)

    else:
        SET.office(d, (10, 0))
        _nin(canvas, 190, 970, mn, arms, gest)
        _boss(canvas, 553, 970, mb, arms)
