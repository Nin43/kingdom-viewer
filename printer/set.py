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
            ctext(d, S(bx0 + 42), S(y0 + 57), "БЕЗ", F(S(15)), INK)
            ctext(d, S(bx0 + 42), S(y0 + 79), "СОСИСОК", F(S(13)), INK)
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

def bubble_fit(d, cx, y0, text, boxw, size=22, fill=PROP, edge=PROP_EDGE, color=INK, maxw=240):
    """Chat bubble sized to wrapped text; text stays inside the box."""
    fnt = fit_font(d, text, S(maxw), size, floor=13)
    lines = wrapn(d, text, fnt, S(maxw))
    lh = S(size + 8)
    h = lh * len(lines) + S(30)
    x0, x1 = S(cx) - S(boxw) // 2, S(cx) + S(boxw) // 2
    d.rounded_rectangle([x0, S(y0), x1, S(y0) + h], radius=S(14), fill=fill, outline=edge, width=S(2))
    for i, ln in enumerate(lines):
        ctext(d, S(cx), S(y0) + S(22) + lh * i + lh // 2, ln, fnt, color)
    return h

def chat_content(d):
    phone_panel(d, "РАБОЧИЙ ЧАТ")
    bubble_fit(d, 540, 430, "КОЛЛЕГИ! СЕРЬЁЗНЕЕ ОТНОСИТЕСЬ К ОПОЗДАНИЯМ. "
                            "ДАЖЕ 10 МИНУТ ВЛИЯЮТ НА РЕЗУЛЬТАТ", 240, size=21, maxw=210)

def balance_content(d):
    phone_panel(d, "БАЛАНС")
    ctext(d, S(541), S(620), "0 ₽", F(S(90)), INK)
    ctext(d, S(541), S(700), "ЗАРПЛАТЫ ПОКА НЕТ", F(S(22)), GRAY)

def msg_friday_content(d, stage):
    phone_panel(d, "КОМПАНИЯ")
    bubble_fit(d, 540, 430, "ПО ЗАРПЛАТЕ ОРИЕНТИРУЕМСЯ НА ПЯТНИЦУ", 240, size=21,
               fill=ORANGE, edge=INK, color=WHITE, maxw=210)
    if stage >= 2:
        bubble_fit(d, 480, 610, "НА ЭТУ?", 130, size=21, maxw=100)
    if stage >= 3:
        bubble_fit(d, 540, 710, "ПОКА НЕ МОЖЕМ ТОЧНО СКАЗАТЬ", 240, size=21,
                   fill=ORANGE, edge=INK, color=WHITE, maxw=210)

def msg_nin_content(d):
    phone_panel(d, "НИН")
    bubble_fit(d, 540, 430, "ПО ВЫХОДУ НА РАБОТУ ОРИЕНТИРУЮСЬ НА 09:00", 240, size=20, maxw=210)
    bubble_fit(d, 520, 600, "ПОКА НЕ МОГУ ТОЧНО СКАЗАТЬ", 200, size=20, maxw=170)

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

# ================= PRINTER PROJECT: detailed sets =================

def shadows(d, positions, floor=960, w=100, h=14):
    for px in positions:
        d.ellipse([S(px - w // 2), S(floor - h // 2 + 6), S(px + w // 2), S(floor + h // 2 + 6)],
                  fill=(236, 236, 241))

def blinds(d, x0, x1, y0, n=4):
    for i in range(n):
        y = y0 + 14 + i * 20
        d.line([(S(x0 + 8), S(y)), (S(x1 - 8), S(y))], fill=PROP_EDGE, width=S(2))

def windows_detail(d, label="ОФИС"):
    for x0, x1 in [(24, 236), (273, 485), (522, 696)]:
        d.rectangle([S(x0), S(336), S(x1), S(816)], outline=INK, width=S(4))
        d.line([(S(x0), S(576)), (S(x1), S(576))], fill=INK, width=S(3))
        blinds(d, x0, x1, 336)
    ctext(d, S(379), S(382), label, F(S(34)), INK)

def poster(d, x0, y0, x1, y1, title, rows):
    d.rectangle([S(x0), S(y0), S(x1), S(y1)], fill=WHITE, outline=INK, width=S(4))
    ctext(d, S((x0 + x1) // 2), S(y0 + 26), title, F(S(20)), INK)
    for i, r in enumerate(rows):
        d.line([(S(x0 + 16), S(y0 + 52 + i * 22)), (S(x1 - 16), S(y0 + 52 + i * 22))],
               fill=PROP_EDGE, width=S(3))

def plant(d, cx, base_y):
    d.polygon([(S(cx - 26), S(base_y)), (S(cx + 26), S(base_y)),
               (S(cx + 18), S(base_y - 40)), (S(cx - 18), S(base_y - 40))], fill=PROP, outline=INK)
    for seg in [((cx - 26, base_y), (cx - 18, base_y - 40)), ((cx + 26, base_y), (cx + 18, base_y - 40)),
                ((cx - 18, base_y - 40), (cx + 18, base_y - 40)), ((cx - 26, base_y), (cx + 26, base_y))]:
        d.line([ (S(seg[0][0]), S(seg[0][1])), (S(seg[1][0]), S(seg[1][1])) ], fill=INK, width=S(3))
    d.line([(S(cx), S(base_y - 40)), (S(cx), S(base_y - 92))], fill=INK, width=S(4))
    for ang, ln in [(-55, 52), (-20, 64), (20, 60), (55, 48)]:
        a = math.radians(ang - 90)
        ex, ey = cx + math.cos(a) * ln, base_y - 92 + math.sin(a) * ln
        d.line([(S(cx), S(base_y - 92)), (S(ex), S(ey))], fill=INK, width=S(4))
        d.ellipse([S(ex - 9), S(ey - 13), S(ex + 9), S(ey + 13)], fill=GREEN, outline=INK, width=S(2))

def desk(d, x0, x1, y):
    d.line([(S(x0), S(y)), (S(x1), S(y))], fill=INK, width=S(6))
    for lx in (x0 + 26, x1 - 26):
        d.line([(S(lx), S(y)), (S(lx), S(y + 160))], fill=INK, width=S(5))

def printer_prop(d, x, y, tick=0, paper=True):
    """Printer on desk: body, trays, sheet, blinking LED, cable."""
    d.rounded_rectangle([S(x), S(y - 96), S(x + 190), S(y)], radius=S(10), fill=PROP, outline=INK, width=S(4))
    d.rectangle([S(x + 18), S(y - 66), S(x + 172), S(y - 46)], fill=WHITE, outline=INK, width=S(3))
    if paper:
        d.rectangle([S(x + 40), S(y - 150), S(x + 150), S(y - 94)], fill=WHITE, outline=INK, width=S(3))
        for i in range(3):
            d.line([(S(x + 52), S(y - 138 + i * 14)), (S(x + 138), S(y - 138 + i * 14))], fill=PROP_EDGE, width=S(2))
    led = GREEN if (tick // 12) % 2 == 0 else PROP_EDGE
    d.ellipse([S(x + 158), S(y - 88), S(x + 170), S(y - 76)], fill=led, outline=INK, width=S(2))
    d.line([(S(x + 10), S(y)), (S(x - 14), S(y + 60))], fill=INK, width=S(3))

def hex_bolt(d, cx, cy, r):
    pts = []
    for i in range(6):
        a = math.radians(60 * i - 30)
        pts.append((S(cx + r * math.cos(a)), S(cy + r * math.sin(a))))
    d.polygon(pts, fill=PROP, outline=INK)
    d.line([(S(cx - r * 0.5), S(cy)), (S(cx + r * 0.5), S(cy))], fill=INK, width=S(3))

def bolts_badge(d, cx=560, cy=560):
    d.ellipse([S(cx - 92), S(cy - 92), S(cx + 92), S(cy + 92)], fill=WHITE, outline=INK, width=S(5))
    hex_bolt(d, cx - 32, cy, 26)
    hex_bolt(d, cx + 34, cy + 8, 26)
    d.line([(S(cx - 60), S(cy + 96)), (S(cx - 130), S(cy + 160))], fill=INK, width=S(3))

def chart_bars(d):
    """Board: obligations bars grow vs salary tiny."""
    d.rounded_rectangle([S(330), S(430), S(680), S(830)], radius=S(10), fill=WHITE, outline=INK, width=S(5))
    ctext(d, S(505), S(466), "РОСТ", F(S(26)), INK)
    d.line([(S(370), S(770)), (S(650), S(770))], fill=INK, width=S(4))
    d.line([(S(370), S(510)), (S(370), S(770))], fill=INK, width=S(4))
    for i, h in enumerate((120, 190, 260)):
        x = 396 + i * 62
        d.rectangle([S(x), S(770 - h), S(x + 40), S(770)], fill=ORANGE, outline=INK, width=S(3))
    d.rectangle([S(600), S(742), S(640), S(770)], fill=NAVY, outline=INK, width=S(3))
    ctext(d, S(475), S(800), "ОБЯЗАННОСТИ", F(S(16)), INK)
    ctext(d, S(620), S(800), "ЗП", F(S(16)), INK)

def chart_table(d):
    d.rounded_rectangle([S(320), S(400), S(690), S(860)], radius=S(10), fill=WHITE, outline=INK, width=S(5))
    ctext(d, S(505), S(438), "СТОЛЫ ОПЛАТЫ", F(S(26)), INK)
    rows = [("СЕРВИС", "ДОПЛАТА", ORANGE), ("ПИЦЦЕРИЯ", "ДОПЛАТА", ORANGE),
            ("БАРБЕР", "ДОПЛАТА", ORANGE), ("НИН", "БЕЗЛИМИТ", PROP_EDGE)]
    for i, (name, pill, col) in enumerate(rows):
        y = 500 + i * 88
        d.line([(S(340), S(y - 44)), (S(670), S(y - 44))], fill=PROP_EDGE, width=S(2))
        d.text((S(356), S(y)), name, font=F(S(24)), fill=INK, anchor="lm")
        d.rounded_rectangle([S(520), S(y - 26), S(656), S(y + 26)], radius=S(20), fill=col, outline=INK, width=S(3))
        ctext(d, S(588), S(y + 1), pill, F(S(18)), WHITE if col == ORANGE else INK)

def traffic_cone(d, cx, base_y):
    d.polygon([(S(cx), S(base_y - 78)), (S(cx - 30), S(base_y)), (S(cx + 30), S(base_y))],
              fill=ORANGE, outline=INK)
    d.line([(S(cx - 16), S(base_y - 42)), (S(cx + 16), S(base_y - 42))], fill=WHITE, width=S(10))
    d.line([(S(cx - 40), S(base_y)), (S(cx + 40), S(base_y))], fill=INK, width=S(5))

def truck(d, x, y, plate="ШЕФА"):
    """Box van side view; x,y = bottom-left of cargo body."""
    d.rounded_rectangle([S(x), S(y - 190), S(x + 260), S(y)], radius=S(8), fill=WHITE, outline=INK, width=S(5))
    ctext(d, S(x + 130), S(y - 100), plate, F(S(30)), GRAY)
    # cab
    d.polygon([(S(x + 260), S(y)), (S(x + 260), S(y - 130)), (S(x + 330), S(y - 130)),
               (S(x + 366), S(y - 70)), (S(x + 366), S(y))], fill=WHITE, outline=INK)
    d.polygon([(S(x + 272), S(y - 118)), (S(x + 322), S(y - 118)), (S(x + 350), S(y - 74)), (S(x + 272), S(y - 74))],
              fill=PROP, outline=INK)
    # wheels
    for wx in (x + 62, x + 300):
        d.ellipse([S(wx - 34), S(y - 34), S(wx + 34), S(y + 34)], fill=INK)
        d.ellipse([S(wx - 14), S(y - 14), S(wx + 14), S(y + 14)], fill=PROP)
    d.line([(S(x), S(y)), (S(x - 14), S(y))], fill=INK, width=S(4))

def tools_wall(d, x0, y0, x1, y1):
    d.rectangle([S(x0), S(y0), S(x1), S(y1)], fill=PROP, outline=INK, width=S(4))
    for r in range(3):
        for c in range(5):
            d.ellipse([S(x0 + 24 + c * 34), S(y0 + 20 + r * 34), S(x0 + 30 + c * 34), S(y0 + 26 + r * 34)], fill=PROP_EDGE)
    # wrench
    d.line([(S(x0 + 40), S(y0 + 40)), (S(x0 + 40), S(y0 + 110))], fill=INK, width=S(6))
    d.pieslice([S(x0 + 24), S(y0 + 18), S(x0 + 56), S(y0 + 50)], 200, 60, fill=PROP, outline=INK, width=S(3))
    # screwdriver
    d.line([(S(x0 + 96), S(y0 + 44)), (S(x0 + 96), S(y0 + 96))], fill=INK, width=S(4))
    d.rounded_rectangle([S(x0 + 88), S(y0 + 96), S(x0 + 104), S(y0 + 126)], radius=S(6), fill=ORANGE, outline=INK, width=S(3))
    # hammer
    d.line([(S(x0 + 152), S(y0 + 40)), (S(x0 + 152), S(y0 + 116))], fill=INK, width=S(5))
    d.rectangle([S(x0 + 132), S(y0 + 26), S(x0 + 172), S(y0 + 50)], fill=PROP, outline=INK, width=S(3))

def autoservice(d, tools=False):
    d.rectangle([S(0), S(300), S(720), S(360)], fill=INK)
    ctext(d, S(360), S(330), "А В Т О С Е Р В И С", F(S(30)), WHITE)
    floor_line(d)
    # sectional gate behind (left part)
    d.rectangle([S(24), S(360), S(300), S(966)], outline=INK, width=S(4))
    for i in range(6):
        y = 420 + i * 96
        d.line([(S(24), S(y)), (S(300), S(y))], fill=PROP_EDGE, width=S(3))
    # oil stain
    d.ellipse([S(360), S(940), S(470), S(962)], fill=PROP)
    traffic_cone(d, 640, 966)
    if tools:
        tools_wall(d, 480, 420, 690, 640)

def pizza(d, cx, cy, tick=0):
    d.ellipse([S(cx - 82), S(cy - 34), S(cx + 82), S(cy + 34)], fill=WHITE, outline=INK, width=S(4))
    d.ellipse([S(cx - 66), S(cy - 26), S(cx + 66), S(cy + 26)], outline=ORANGE, width=S(6))
    for i, (dx, dy) in enumerate([(-36, -8), (0, 6), (36, -6), (-12, -16), (18, 12), (-44, 8)]):
        d.ellipse([S(cx + dx - 9), S(cy + dy - 6), S(cx + dx + 9), S(cy + dy + 6)], fill=ORANGE)
    for i in range(3):  # steam
        sx = cx - 30 + i * 30
        off = (tick * 2 + i * 8) % 24
        d.arc([S(sx - 8), S(cy - 66 - off), S(sx + 8), S(cy - 40 - off)], 90, 270, fill=PROP_EDGE, width=S(3))

def pizzeria(d, tick=0):
    d.rectangle([S(0), S(300), S(720), S(364)], fill=INK)
    ctext(d, S(360), S(332), "П И Ц Ц Е Р И Я", F(S(30)), WHITE)
    floor_line(d)
    # menu board
    d.rectangle([S(400), S(400), S(660), S(560)], fill=WHITE, outline=INK, width=S(4))
    ctext(d, S(530), S(428), "МЕНЮ", F(S(22)), INK)
    for i in range(3):
        d.line([(S(420), S(460 + i * 30)), (S(560), S(460 + i * 30))], fill=PROP_EDGE, width=S(3))
        ctext(d, S(622), S(460 + i * 30), ["400", "550", "+120"][i], F(S(18)), INK)
    # oven arch
    d.pieslice([S(60), S(620), S(280), S(880)], 180, 360, fill=PROP, outline=INK, width=S(4))
    d.pieslice([S(100), S(680), S(240), S(860)], 180, 360, fill=INK)
    d.pieslice([S(130), S(740), S(210), S(830)], 180, 360, fill=ORANGE)
    # counter + pizza
    desk(d, 330, 700, 810)
    pizza(d, 520, 780, tick)

def barbershop(d):
    d.rectangle([S(0), S(300), S(720), S(364)], fill=INK)
    ctext(d, S(360), S(332), "Б А Р Б Е Р Ш О П", F(S(30)), WHITE)
    floor_line(d)
    # striped pole
    d.rounded_rectangle([S(60), S(420), S(104), S(880)], radius=S(22), fill=WHITE, outline=INK, width=S(4))
    for i in range(6):
        y = 440 + i * 74
        d.polygon([(S(60), S(y + 40)), (S(104), S(y)), (S(104), S(y + 30)), (S(60), S(y + 70))],
                  fill=ORANGE if i % 2 == 0 else PROP)
    # mirror
    d.rectangle([S(400), S(420), S(660), S(760)], fill=PROP, outline=INK, width=S(4))
    d.line([(S(430), S(730)), (S(560), S(450))], fill=WHITE, width=S(16))
    # shelf with bottles
    d.line([(S(180), S(560)), (S(360), S(560))], fill=INK, width=S(4))
    for i, h in enumerate((46, 60, 38)):
        bx = 210 + i * 56
        d.rectangle([S(bx), S(560 - h), S(bx + 30), S(560)], fill=PROP, outline=INK, width=S(3))
        d.rectangle([S(bx + 9), S(560 - h - 12), S(bx + 21), S(560 - h)], fill=PROP, outline=INK, width=S(2))
    # chair
    d.line([(S(480), S(966)), (S(480), S(830))], fill=INK, width=S(8))
    d.line([(S(420), S(966)), (S(540), S(966))], fill=INK, width=S(6))
    d.rounded_rectangle([S(420), S(800), S(540), S(836)], radius=S(10), fill=PROP, outline=INK, width=S(4))

def office_printer(d, tick=0):
    windows_detail(d, "ОФИС")
    floor_line(d)
    clock(d, 598, 398, 44, 10, 5)
    poster(d, 60, 380, 220, 520, "ПЛАН", ["", "", ""])
    plant(d, 120, 940)
    desk(d, 300, 680, 810)
    printer_prop(d, 420, 808, tick)
