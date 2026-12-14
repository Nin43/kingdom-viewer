"""Sets & props: office, kitchen, door, boat, desk, calendar, phone panels, cards.
All line art in INK on white, gray prop fills, orange accent."""
import math
from art import *

def floor_line(d):
    d.line([(0, S(970)), (S(720), S(970))], fill=INK, width=S(4))

def windows(d, label="ОФИС"):
    for x0, x1 in [(24, 236), (273, 485), (522, 696)]:
        d.rectangle([S(x0), S(336), S(x1), S(816)], outline=INK, width=S(4))
        d.line([(S(x0), S(576)), (S(x1), S(576))], fill=INK, width=S(3))
    ctext(d, S(379), S(382), label, F(S(34)), INK)

def office(d, clock_time=(10, 0)):
    windows(d, "ОФИС")
    floor_line(d)
    clock(d, 598, 398, 44, *clock_time)

def clock(d, cx, cy, r, hour, minute):
    d.ellipse([S(cx - r), S(cy - r), S(cx + r), S(cy + r)], outline=INK, width=S(4))
    for i in range(12):
        a = math.radians(i * 30)
        x0 = cx + math.sin(a) * (r - 10); y0 = cy - math.cos(a) * (r - 10)
        x1 = cx + math.sin(a) * (r - 4);  y1 = cy - math.cos(a) * (r - 4)
        d.line([(S(x0), S(y0)), (S(x1), S(y1))], fill=INK, width=S(2))
    ha = math.radians(((hour % 12) + minute / 60.0) * 30)
    ma = math.radians(minute * 6)
    d.line([(S(cx), S(cy)), (S(cx + math.sin(ha) * r * 0.5), S(cy - math.cos(ha) * r * 0.5))], fill=INK, width=S(6))
    d.line([(S(cx), S(cy)), (S(cx + math.sin(ma) * r * 0.78), S(cy - math.cos(ma) * r * 0.78))], fill=INK, width=S(3))

def desk_laptop(d, text="РАБОТА С 9 ДО 18", label=None):
    """Desk with laptop on the right half; optional window label above."""
    windows(d, label or "ОФИС")
    floor_line(d)
    d.line([(S(180), S(803)), (S(680), S(803))], fill=INK, width=S(5))
    d.rounded_rectangle([S(315), S(640), S(545), S(800)], radius=S(10), fill=PROP, outline=INK, width=S(4))
    d.rectangle([S(331), S(656), S(529), S(744)], outline=INK, width=S(3))
    ctext(d, S(430), S(700), text, F(S(26)), INK)

def calendar(d, num="5"):
    windows(d, "ОФИС")
    floor_line(d)
    d.rounded_rectangle([S(380), S(430), S(645), S(860)], radius=S(8), fill=WHITE, outline=INK, width=S(5))
    d.rectangle([S(380), S(430), S(645), S(505)], fill=ORANGE, outline=INK, width=S(5))
    ctext(d, S(512), S(468), "ДЕКАБРЬ", F(S(30)), WHITE)
    ctext(d, S(512), S(640), num, F(S(150)), INK)
    ctext(d, S(512), S(790), "ЗАРПЛАТА БЫЛА", F(S(22)), INK)
    ctext(d, S(512), S(822), "ОБЕЩАНА 5-ГО", F(S(22)), INK)

def kitchen(d):
    # window left, shelf with boxes right, table
    for x0, x1 in [(24, 236), (273, 430)]:
        d.rectangle([S(x0), S(336), S(x1), S(700)], outline=INK, width=S(4))
        d.line([(S(x0), S(520)), (S(x1), S(520))], fill=INK, width=S(3))
    floor_line(d)
    # shelf
    d.rectangle([S(470), S(336), S(690), S(700)], outline=INK, width=S(4))
    for y in (457, 578):
        d.line([(S(470), S(y)), (S(690), S(y))], fill=INK, width=S(3))
    for row, y0 in enumerate((360, 481, 602)):
        for col in range(2):
            bx0 = 486 + col * 100
            d.rectangle([S(bx0), S(y0 + 30), S(bx0 + 84), S(y0 + 95)], fill=PROP, outline=INK, width=S(3))
            ctext(d, S(bx0 + 42), S(y0 + 55), "БЕЗ", F(S(20)), INK)
            ctext(d, S(bx0 + 42), S(y0 + 80), "СОСИСОК", F(S(20)), INK)
    # table with macaroni pack
    d.line([(S(150), S(810)), (S(690), S(810))], fill=INK, width=S(5))
    d.rectangle([S(330), S(730), S(430), S(808)], fill=PROP, outline=INK, width=S(3))
    ctext(d, S(380), S(760), "МАКА", F(S(20)), INK)
    ctext(d, S(380), S(785), "РОНЫ", F(S(20)), INK)

def door(d):
    windows(d, "ОФИС")
    floor_line(d)
    d.rectangle([S(400), S(400), S(620), S(968)], outline=INK, width=S(5))
    d.rectangle([S(400), S(400), S(620), S(470)], fill=ORANGE, outline=INK, width=S(5))
    ctext(d, S(510), S(436), "К ШЕФУ", F(S(30)), WHITE)
    d.ellipse([S(590), S(680), S(606), S(696)], fill=INK)

def boat(d):
    floor_line(d)
    # waves
    for k in range(3):
        y = 890 + k * 30
        pts = []
        for x in range(0, 721, 20):
            pts.append((S(x), S(y + (8 if (x // 20 + k) % 2 == 0 else -8))))
        d.line(pts, fill=INK, width=S(3), joint="curve")
    # hull
    d.polygon([(S(150), S(780)), (S(570), S(780)), (S(510), S(900)), (S(210), S(900))],
              fill=WHITE, outline=INK)
    for seg in [((150, 780), (210, 900)), ((570, 780), (510, 900)), ((210, 900), (510, 900)), ((150, 780), (570, 780))]:
        d.line([seg[0], seg[1]], fill=INK, width=S(5))

def boat_front(d):
    """Re-draw hull over characters' legs (they stand inside the boat)."""
    d.polygon([(S(150), S(780)), (S(570), S(780)), (S(510), S(900)), (S(210), S(900))],
              fill=WHITE, outline=INK)
    for seg in [((150, 780), (210, 900)), ((570, 780), (510, 900)), ((210, 900), (510, 900)), ((150, 780), (570, 780))]:
        d.line([seg[0], seg[1]], fill=INK, width=S(5))

def report_desk(d):
    windows(d, "ОФИС")
    floor_line(d)
    d.line([(S(180), S(803)), (S(690), S(803))], fill=INK, width=S(5))
    # report board
    d.rounded_rectangle([S(360), S(520), S(610), S(800)], radius=S(8), fill=PROP, outline=INK, width=S(4))
    ctext(d, S(485), S(555), "ОТЧЁТ", F(S(30)), INK)
    for i in range(4):
        y = 600 + i * 42
        d.line([(S(385), S(y)), (S(585), S(y))], fill=INK, width=S(3))
        d.line([(S(440), S(y - 42 + 8)), (S(440), S(y))], fill=INK, width=S(2))
    # half-report small box
    d.rounded_rectangle([S(215), S(700), S(330), S(800)], radius=S(6), fill=WHITE, outline=INK, width=S(3))
    ctext(d, S(272), S(735), "ПОЛО-", F(S(20)), INK)
    ctext(d, S(272), S(762), "ВИНА", F(S(20)), INK)

def card(d, title, line1, line2):
    windows(d, "ОФИС")
    floor_line(d)
    d.rounded_rectangle([S(370), S(400), S(665), S(900)], radius=S(12), fill=WHITE, outline=INK, width=S(5))
    d.rectangle([S(370), S(400), S(665), S(478)], fill=ORANGE, outline=INK, width=S(5))
    ctext(d, S(517), S(440), title, F(S(32)), WHITE)
    ctext(d, S(517), S(620), line1, F(S(26)), INK)
    d.line([(S(420), S(665)), (S(615), S(665))], fill=INK, width=S(3))
    ctext(d, S(517), S(730), line2, F(S(26)), INK)

def phone_panel(d, header):
    d.rounded_rectangle([S(390), S(290), S(692), S(1090)], radius=S(22), fill=WHITE, outline=INK, width=S(6))
    d.rounded_rectangle([S(402), S(302), S(680), S(1078)], radius=S(16), outline=PROP_EDGE, width=S(2))
    ctext(d, S(541), S(345), header, F(S(26)), GRAY)
    d.line([(S(402), S(380)), (S(680), S(380))], fill=PROP_EDGE, width=S(2))

def phone_floor():
    return 960

def red_pill(d, text, y=440, x0=150, x1=570):
    d.rounded_rectangle([S(x0), S(y), S(x1), S(y + 62)], radius=S(31), fill=ORANGE, outline=INK, width=S(4))
    ctext(d, S((x0 + x1) // 2), S(y + 32), text, F(S(28)), WHITE)

def chat_content(d):
    phone_panel(d, "РАБОЧИЙ ЧАТ")
    msgs = ["КОЛЛЕГИ! СЕРЬЁЗНЕЕ", "ОТНОСИТЕСЬ К ОПОЗДАНИЯМ.", "ДАЖЕ 10 МИНУТ", "ВЛИЯЮТ НА РЕЗУЛЬТАТ"]
    d.rounded_rectangle([S(425), S(430), S(655), S(700)], radius=S(14), fill=PROP, outline=PROP_EDGE, width=S(2))
    for i, m in enumerate(msgs):
        ctext(d, S(540), S(478 + i * 58), m, F(S(22)), INK)

def balance_content(d):
    phone_panel(d, "БАЛАНС")
    ctext(d, S(541), S(620), "0 ₽", F(S(90)), INK)
    ctext(d, S(541), S(700), "ЗАРПЛАТЫ ПОКА НЕТ", F(S(22)), GRAY)

def msg_friday_content(d, stage):
    phone_panel(d, "КОМПАНИЯ")
    d.rounded_rectangle([S(425), S(430), S(655), S(560)], radius=S(14), fill=ORANGE, outline=INK, width=S(3))
    ctext(d, S(540), S(472), "ПО ЗАРПЛАТЕ", F(S(22)), WHITE)
    ctext(d, S(540), S(505), "ОРИЕНТИРУЕМСЯ", F(S(22)), WHITE)
    ctext(d, S(540), S(538), "НА ПЯТНИЦУ", F(S(22)), WHITE)
    if stage >= 2:
        d.rounded_rectangle([S(425), S(600), S(560), S(660)], radius=S(14), fill=PROP, outline=PROP_EDGE, width=S(2))
        ctext(d, S(492), S(631), "НА ЭТУ?", F(S(22)), INK)
    if stage >= 3:
        d.rounded_rectangle([S(425), S(700), S(655), S(790)], radius=S(14), fill=ORANGE, outline=INK, width=S(3))
        ctext(d, S(540), S(732), "ПОКА НЕ МОЖЕМ", F(S(22)), WHITE)
        ctext(d, S(540), S(765), "ТОЧНО СКАЗАТЬ", F(S(22)), WHITE)

def msg_nin_content(d):
    phone_panel(d, "НИН")
    d.rounded_rectangle([S(425), S(430), S(655), S(590)], radius=S(14), fill=PROP, outline=PROP_EDGE, width=S(2))
    ctext(d, S(540), S(468), "ПО ВЫХОДУ НА РАБОТУ", F(S(20)), INK)
    ctext(d, S(540), S(500), "ОРИЕНТИРУЮСЬ НА 09:00", F(S(20)), INK)
    d.rounded_rectangle([S(425), S(630), S(600), S(700)], radius=S(14), fill=PROP, outline=PROP_EDGE, width=S(2))
    ctext(d, S(512), S(656), "ПОКА НЕ МОГУ", F(S(20)), INK)
    ctext(d, S(512), S(682), "ТОЧНО СКАЗАТЬ", F(S(20)), INK)

def grechka(d):
    windows(d, "ОФИС")
    floor_line(d)
    d.line([(S(280), S(810)), (S(700), S(810))], fill=INK, width=S(5))
    # jar "ГРЕЧКА"
    d.rectangle([S(340), S(690), S(450), S(808)], fill=PROP, outline=INK, width=S(4))
    d.rectangle([S(340), S(670), S(450), S(692)], fill=WHITE, outline=INK, width=S(3))
    ctext(d, S(395), S(750), "ГРЕЧКА", F(S(22)), INK)
    # box "ДОСТАВКА"
    d.rectangle([S(510), S(710), S(650), S(808)], fill=WHITE, outline=INK, width=S(4))
    ctext(d, S(580), S(750), "ДОСТАВКА", F(S(20)), INK)
    ctext(d, S(580), S(778), "ОБЕД", F(S(20)), INK)

def cta_phone(canvas, d):
    d.rounded_rectangle([S(215), S(310), S(625), S(1060)], radius=S(26), fill=WHITE, outline=INK, width=S(6))
    ctext(d, S(420), S(360), "NIN", F(S(30)), GRAY)
    d.line([(S(240), S(395)), (S(600), S(395))], fill=PROP_EDGE, width=S(2))
    # orange button
    d.rounded_rectangle([S(262), S(558), S(578), S(644)], radius=S(43), fill=ORANGE, outline=INK, width=S(4))
    ctext(d, S(420), S(602), "ССЫЛКА В ШАПКЕ", F(S(25)), WHITE)
    # small stick figure with raised arm
    from chars import draw_stick
    draw_stick(canvas, 420, 940, mouth=0, armL=10, armR=150, scale=0.55, badge=True, d=d)
    # arrow up
    d.line([(S(420), S(760)), (S(420), S(670))], fill=INK, width=S(6))
    d.polygon([(S(408), S(690)), (S(432), S(690)), (S(420), S(664))], fill=INK)
