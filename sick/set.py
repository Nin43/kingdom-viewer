"""Sick-leave skit set: home (window/shelf/couch), office windows, kitchen+fridge,
desk with РАБОТА laptop, bed, and all phone/panel props. FLOOR=1000, big chars (scale ~1.9)."""
from PIL import ImageDraw
from art import *

FLOOR = 975
RED = ORANGE  # accent (ref uses coral red boxes; our style accent)

def floor_line(d):
    d.line([S(30), S(FLOOR), S(690), S(FLOOR)], fill=INK, width=S(5))
    for x in range(60, 700, 60):
        d.line([S(x), S(FLOOR), S(x - 18), S(FLOOR + 26)], fill=PROP_EDGE, width=S(3))

def shadows(d, xs, floor=FLOOR):
    for x in xs:
        d.ellipse([S(x - 105), S(floor - 12), S(x + 105), S(floor + 18)], fill=PROP)

# ---------- backdrops ----------
def window4(d, x0=40, y0=345, x1=240, y1=615):
    d.rectangle([S(x0), S(y0), S(x1), S(y1)], fill=WHITE, outline=INK, width=S(4))
    xm, ym = (x0 + x1) // 2, (y0 + y1) // 2
    d.line([S(xm), S(y0), S(xm), S(y1)], fill=INK, width=S(3))
    d.line([S(x0), S(ym), S(x1), S(ym)], fill=INK, width=S(3))

def bookshelf(d, x0=540, y0=430, x1=680, y1=800):
    d.rectangle([S(x0), S(y0), S(x1), S(y1)], fill=WHITE, outline=INK, width=S(4))
    ym = (y0 + y1) // 2
    d.line([S(x0), S(ym), S(x1), S(ym)], fill=INK, width=S(3))
    for row_y0, row_y1 in ((y0 + 12, ym - 6), (ym + 12, y1 - 6)):
        bx = x0 + 12
        while bx < x1 - 22:
            bw = 14 + (bx % 3) * 4
            bh = (row_y1 - row_y0) - (bx % 2) * 14
            d.rectangle([S(bx), S(row_y1 - bh), S(bx + bw), S(row_y1)],
                        fill=WHITE, outline=INK, width=S(3))
            bx += bw + 6

def couch(d, x0=325, x1=675, y0=795, floor=FLOOR):
    d.rounded_rectangle([S(x0), S(y0), S(x1), S(y0 + 105)], radius=S(18),
                        fill=WHITE, outline=INK, width=S(4))
    d.rounded_rectangle([S(x0 - 12), S(y0 + 95), S(x1 + 12), S(y0 + 155)], radius=S(16),
                        fill=WHITE, outline=INK, width=S(4))
    for lx in (x0 + 30, x1 - 30):
        d.rectangle([S(lx - 8), S(y0 + 155), S(lx + 8), S(floor)], fill=WHITE,
                    outline=INK, width=S(3))

def home(d, shelf=True, sofa=True):
    window4(d)
    if shelf:
        bookshelf(d)
    if sofa:
        couch(d)
    floor_line(d)

def office(d):
    for x0, x1 in ((25, 235), (272, 482), (518, 712)):
        d.rectangle([S(x0), S(330), S(x1), S(815)], fill=WHITE, outline=INK, width=S(4))
        d.line([S(x0), S(570), S(x1), S(570)], fill=INK, width=S(3))
    ctext(d, S(377), S(375), "ОФИС", F(S(30)), INK)
    floor_line(d)

def kitchen(d):
    window4(d)
    # counter / cabinets behind hero
    d.rectangle([S(35), S(755), S(430), S(970)], fill=WHITE, outline=INK, width=S(4))
    d.line([S(232), S(755), S(232), S(970)], fill=INK, width=S(3))
    floor_line(d)

def fridge(d, x0=430, y0=435, x1=690, y1=965):
    # 3D side face
    d.polygon([(S(x1), S(y0 + 25)), (S(x1 + 28), S(y0)), (S(x1 + 28), S(y1 - 40)),
               (S(x1), S(y1))], fill=PROP, outline=INK, width=S(4))
    d.rounded_rectangle([S(x0), S(y0), S(x1), S(y1)], radius=S(14),
                        fill=WHITE, outline=INK, width=S(5))
    d.rounded_rectangle([S(x0 + 18), S(y0 + 20), S(x1 - 18), S(y1 - 20)], radius=S(8),
                        fill=WHITE, outline=INK, width=S(3))
    # shelves
    for sy in (y0 + 235, y0 + 330):
        d.line([S(x0 + 18), S(sy), S(x1 - 18), S(sy)], fill=INK, width=S(3))
    # tea box on top shelf
    d.rounded_rectangle([S(x0 + 45), S(y0 + 100), S(x1 - 45), S(y0 + 225)], radius=S(6),
                        fill=WHITE, outline=INK, width=S(4))
    ctext(d, S((x0 + x1) // 2), S(y0 + 162), "ЧАЙ?!", F(S(34)), INK)

# ---------- furniture ----------
def desk_work(d, x0=255, x1=575, top=840, floor=FLOOR, screen="РАБОТА"):
    # laptop screen facing viewer
    d.rounded_rectangle([S((x0 + x1) // 2 - 92), S(top - 160), S((x0 + x1) // 2 + 92), S(top - 6)],
                        radius=S(8), fill=PROP, outline=INK, width=S(4))
    d.rounded_rectangle([S((x0 + x1) // 2 - 78), S(top - 146), S((x0 + x1) // 2 + 78), S(top - 20)],
                        radius=S(4), fill=WHITE, outline=INK, width=S(3))
    ctext(d, S((x0 + x1) // 2), S(top - 83), screen, F(S(26)), INK)
    d.rectangle([S(x0), S(top), S(x1), S(top + 30)], fill=WHITE, outline=INK, width=S(4))
    for lx in (x0 + 24, x1 - 24):
        d.rectangle([S(lx - 10), S(top + 30), S(lx + 10), S(floor)], fill=WHITE,
                    outline=INK, width=S(3))

def bed(d, x0=75, x1=430, y0=805, floor=FLOOR):
    d.rounded_rectangle([S(x0), S(y0), S(x1), S(y0 + 110)], radius=S(18),
                        fill=WHITE, outline=INK, width=S(4))
    d.rounded_rectangle([S(x0 - 10), S(y0 + 100), S(x1 + 10), S(y0 + 160)], radius=S(14),
                        fill=WHITE, outline=INK, width=S(4))
    for lx in (x0 + 30, x1 - 30):
        d.rectangle([S(lx - 8), S(y0 + 160), S(lx + 8), S(floor)], fill=WHITE,
                    outline=INK, width=S(3))

def blanket(d, cx, y0=850, y1=965, w=190):
    d.rounded_rectangle([S(cx - w // 2), S(y0), S(cx + w // 2), S(y1)], radius=S(26),
                        fill=PROP, outline=INK, width=S(4))
    d.line([S(cx), S(y0 + 14), S(cx), S(y1 - 14)], fill=PROP_EDGE, width=S(3))

# ---------- panels ----------
def phone_frame(d, x0, y0, x1, y1, label=None, speaker=False):
    d.rounded_rectangle([S(x0), S(y0), S(x1), S(y1)], radius=S(16),
                        fill=WHITE, outline=INK, width=S(5))
    # side buttons
    d.rectangle([S(x1), S(y0 + 90), S(x1 + 7), S(y0 + 150)], fill=INK)
    d.rectangle([S(x1), S(y0 + 180), S(x1 + 7), S(y0 + 260)], fill=INK)
    if speaker:
        d.rounded_rectangle([S((x0 + x1) // 2 - 34), S(y0 + 14), S((x0 + x1) // 2 + 34), S(y0 + 26)],
                            radius=S(6), fill=INK)
    if label:
        fnt = fit_font(d, label, S(x1 - x0 - 40), 24, floor=14)
        ctext(d, S((x0 + x1) // 2), S(y0 + 52), label, fnt, INK)

def boss_panel(d, x0=395, y0=500, x1=675, y1=975, label="НАЧАЛЬНИК · ПО ТЕЛЕФОНУ"):
    d.rounded_rectangle([S(x0), S(y0), S(x1), S(y1)], radius=S(16),
                        fill=WHITE, outline=INK, width=S(5))
    fnt = fit_font(d, label, S(x1 - x0 - 30), 17, floor=11, bold=False)
    ctext(d, S((x0 + x1) // 2), S(y0 + 34), label, fnt, INK)
    return (x0, y0, x1, y1)

def temp_panel(d, x0=405, y0=470, x1=655, y1=615, line1="ТЕМПЕРАТУРА", line2="38,5 °C"):
    d.rounded_rectangle([S(x0), S(y0), S(x1), S(y1)], radius=S(14), fill=RED,
                        outline=INK, width=S(4))
    ctext(d, S((x0 + x1) // 2), S(y0 + 40), line1, F(S(22)), WHITE)
    ctext(d, S((x0 + x1) // 2), S(y0 + 95), line2, F(S(38)), WHITE)

def button_board(d, x0=390, y0=455, x1=665, y1=640, label="ОДНА КНОПКА"):
    d.rounded_rectangle([S(x0), S(y0), S(x1), S(y1)], radius=S(10),
                        fill=WHITE, outline=INK, width=S(4))
    ctext(d, S((x0 + x1) // 2), S(y0 + 48), label, F(S(24)), INK)
    bx, by = (x0 + x1) // 2, y0 + 120
    d.ellipse([S(bx - 28), S(by - 28), S(bx + 28), S(by + 28)], fill=RED,
              outline=INK, width=S(4))

def call40_panel(d, x0=360, y0=435, x1=680, y1=940):
    phone_frame(d, x0, y0, x1, y1, "СОЗВОН · 40 МИНУТ")
    cw, ch = 130, 170
    for i, (cxx, cyy) in enumerate(((x0 + 25, y0 + 95), (x0 + 165, y0 + 95),
                                    (x0 + 25, y0 + 285), (x0 + 165, y0 + 285))):
        d.rounded_rectangle([S(cxx), S(cyy), S(cxx + cw), S(cyy + ch)], radius=S(10),
                            fill=WHITE, outline=INK, width=S(3))
        # mini stick figure: head + body capsule + arms
        cxm = S(cxx + cw // 2); hym = S(cyy + 42); hrm = S(22)
        d.ellipse([cxm - hrm, hym - hrm, cxm + hrm, hym + hrm], fill=WHITE, outline=INK, width=S(3))
        for sgn in (-1, 1):
            ex = cxm + sgn * S(4)
            d.ellipse([ex - S(3), hym - S(8), ex + S(3), hym - S(2)], fill=INK)
        d.arc([cxm - S(7), hym + S(2), cxm + S(7), hym + S(14)], 15, 165, fill=INK, width=S(2))
        top = hym + hrm - S(2); bot = S(cyy + ch - 30)
        d.line([(cxm, top), (cxm, bot)], fill=INK, width=S(5))
        for sgn in (-1, 1):
            d.line([(cxm, top + S(18)), (cxm + sgn * S(30), top + S(52))], fill=INK, width=S(4))
            d.line([(cxm, bot), (cxm + sgn * S(16), bot + S(26))], fill=INK, width=S(4))

def chart_panel(d, x0=360, y0=435, x1=680, y1=940):
    phone_frame(d, x0, y0, x1, y1, "ПРОДАЖИ ПРОСЕЛИ")
    base = y1 - 120
    bw = 46
    hs = (200, 150, 105, 62)
    for i, hh in enumerate(hs):
        bx0 = x0 + 52 + i * (bw + 22)
        d.rectangle([S(bx0), S(base - hh), S(bx0 + bw), S(base)], fill=RED,
                    outline=INK, width=S(3))
    d.line([S(x0 + 36), S(base), S(x1 - 36), S(base)], fill=INK, width=S(3))
    ctext(d, S((x0 + x1) // 2), S(base + 44), "СРОЧНО ОБСУДИТЬ", F(S(19)), INK)

def virus_panel(d, x0=360, y0=435, x1=680, y1=940):
    import math
    phone_frame(d, x0, y0, x1, y1, "ОРГАНИЗМ ЗАНЯТ")
    spots = [(x0 + 75, y0 + 190, False), (x0 + 160, y0 + 190, True),
             (x0 + 245, y0 + 190, False), (x0 + 75, y0 + 330, True),
             (x0 + 160, y0 + 330, False)]
    for gx, gy, red in spots:
        for k in range(8):
            a = math.radians(k * 45)
            r0, r1 = 30, 44
            d.line([S(gx + r0 * math.cos(a)), S(gy + r0 * math.sin(a)),
                    S(gx + r1 * math.cos(a)), S(gy + r1 * math.sin(a))], fill=INK, width=S(3))
        d.ellipse([S(gx - 32), S(gy - 32), S(gx + 32), S(gy + 32)],
                  fill=RED if red else WHITE, outline=INK, width=S(4))

def logic_panel(d, hl=0, x0=360, y0=435, x1=680, y1=940):
    phone_frame(d, x0, y0, x1, y1, "ЛОГИКА НАЧАЛЬНИКА")
    rows = ["ОТВЕТИЛ = МОЖЕТ РАБОТАТЬ", "НОУТБУК = ВЫЗДОРОВЕЛ", "ТОЧКА = ВЕРНУТЬ КЛИЕНТОВ"]
    for i, txt in enumerate(rows):
        ry0 = y0 + 120 + i * 125
        d.rounded_rectangle([S(x0 + 22), S(ry0), S(x1 - 22), S(ry0 + 100)], radius=S(10),
                            fill=RED if i == hl else WHITE, outline=INK, width=S(4))
        fnt = fit_font(d, txt, S(x1 - x0 - 80), 19, floor=12)
        ctext(d, S((x0 + x1) // 2), S(ry0 + 50), txt, fnt, WHITE if i == hl else INK)

def write10_panel(d, x0=370, y0=470, x1=670, y1=790):
    d.rounded_rectangle([S(x0), S(y0), S(x1), S(y0 + 140)], radius=S(12),
                        fill=WHITE, outline=INK, width=S(4))
    ctext(d, S((x0 + x1) // 2), S(y0 + 40), "НАПИСАТЬ «Я ЗАБОЛЕЛ»", F(S(19)), INK)
    ctext(d, S((x0 + x1) // 2), S(y0 + 98), "10 СЕКУНД", F(S(34)), INK)
    d.rounded_rectangle([S(x0), S(y0 + 170), S(x1), S(y0 + 310)], radius=S(12),
                        fill=RED, outline=INK, width=S(4))
    ctext(d, S((x0 + x1) // 2), S(y0 + 210), "НОРМАЛЬНО РАБОТАТЬ", F(S(19)), WHITE)
    ctext(d, S((x0 + x1) // 2), S(y0 + 268), "8 ЧАСОВ", F(S(34)), WHITE)

def payments_panel(d, x0=360, y0=435, x1=680, y1=940):
    phone_frame(d, x0, y0, x1, y1, "СОГЛАСОВАНИЕ ПЛАТЕЖЕЙ")
    d.rounded_rectangle([S(x0 + 22), S(y0 + 105), S(x1 - 22), S(y0 + 220)], radius=S(10),
                        fill=RED, outline=INK, width=S(4))
    ctext(d, S((x0 + x1) // 2), S(y0 + 150), "В ТАКОМ", F(S(24)), WHITE)
    ctext(d, S((x0 + x1) // 2), S(y0 + 188), "СОСТОЯНИИ?", F(S(24)), WHITE)
    d.rounded_rectangle([S(x0 + 22), S(y0 + 250), S(x1 - 22), S(y0 + 330)], radius=S(10),
                        fill=WHITE, outline=INK, width=S(4))
    ctext(d, S((x0 + x1) // 2), S(y0 + 290), "ПРОВЕРИТЬ ЦИФРЫ", F(S(20)), INK)

def password_panel(d, x0=360, y0=435, x1=680, y1=940):
    phone_frame(d, x0, y0, x1, y1, "ВХОД")
    ctext(d, S((x0 + x1) // 2), S(y0 + 150), "ВВЕДИТЕ ПАРОЛЬ", F(S(22)), INK)
    d.rounded_rectangle([S(x0 + 40), S(y0 + 185), S(x1 - 40), S(y0 + 245)], radius=S(8),
                        outline=PROP_EDGE, width=S(3))
    ctext(d, S((x0 + x1) // 2), S(y0 + 215), "********", F(S(36)), INK)

def meeting_panel(d, x0=420, y0=425, x1=690, y1=955):
    phone_frame(d, x0, y0, x1, y1, speaker=True)
    ctext(d, S((x0 + x1) // 2), S(y0 + 90), "СОВЕЩАНИЕ", F(S(22)), INK)
    ctext(d, S((x0 + x1) // 2), S(y0 + 165), "2 ЧАСА СПУСТЯ", F(S(22)), INK)
    ctext(d, S((x0 + x1) // 2), S(y0 + 290), "НА", F(S(26)), INK)
    ctext(d, S((x0 + x1) // 2), S(y0 + 332), "БОЛЬНИЧНОМ", F(S(26)), INK)

def sicknote_panel(d, x0=400, y0=470, x1=665, y1=730):
    d.rounded_rectangle([S(x0), S(y0), S(x1), S(y1)], radius=S(12),
                        fill=WHITE, outline=INK, width=S(4))
    ctext(d, S((x0 + x1) // 2), S(y0 + 60), "БОЛЬНИЧНЫЙ", F(S(26)), INK)
    ctext(d, S((x0 + x1) // 2), S(y0 + 130), "ВРЕМЯ НА", F(S(20)), INK)
    ctext(d, S((x0 + x1) // 2), S(y0 + 168), "ВОССТАНОВЛЕНИЕ", F(S(20)), INK)

def podmena_panel(d, hl=0, x0=365, y0=445, x1=675, y1=940):
    d.rounded_rectangle([S(x0), S(y0), S(x1), S(y1)], radius=S(14),
                        fill=WHITE, outline=INK, width=S(5))
    rows = ["ПОДМЕНА", "ИНСТРУКЦИИ", "ДОСТУПЫ"]
    for i, txt in enumerate(rows):
        ry0 = y0 + 55 + i * 140
        d.rounded_rectangle([S(x0 + 25), S(ry0), S(x1 - 25), S(ry0 + 105)], radius=S(10),
                            fill=RED if i == hl else WHITE, outline=INK, width=S(4))
        ctext(d, S((x0 + x1) // 2), S(ry0 + 52), txt, F(S(24)), WHITE if i == hl else INK)

def premia_panel(d, x0=360, y0=435, x1=680, y1=940):
    phone_frame(d, x0, y0, x1, y1)
    d.rounded_rectangle([S(x0 + 22), S(y0 + 30), S(x1 - 22), S(y0 + 115)], radius=S(10),
                        fill=RED, outline=INK, width=S(4))
    ctext(d, S((x0 + x1) // 2), S(y0 + 72), "НЕЗАМЕНИМОСТЬ", F(S(22)), WHITE)
    for i, txt in enumerate(("ПРЕМИЯ: НЕТ", "ПОЛЕЖАТЬ: НЕЛЬЗЯ")):
        ry0 = y0 + 150 + i * 105
        d.rounded_rectangle([S(x0 + 22), S(ry0), S(x1 - 22), S(ry0 + 80)], radius=S(10),
                            fill=WHITE, outline=INK, width=S(4))
        ctext(d, S((x0 + x1) // 2), S(ry0 + 40), txt, F(S(21)), INK)

def redbox(d, x0, y0, x1, y1, text, size=26):
    d.rounded_rectangle([S(x0), S(y0), S(x1), S(y1)], radius=S(12), fill=RED,
                        outline=INK, width=S(4))
    fnt = fit_font(d, text, S(x1 - x0 - 36), size, floor=13)
    ctext(d, S((x0 + x1) // 2), S((y0 + y1) // 2), text, fnt, WHITE)
