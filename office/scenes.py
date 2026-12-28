"""Scene library for the office series (refs 7-13).
Data-driven generic shots: cfg/part keys select cast, poses, board, phone, clock.
Speaker keys for mouth anim: nin / shef / kli / tren / dir / masha / none.
Board lines style: plain|big|orange|orangebox|scratch|small."""
import math
from PIL import Image
from art import *
import set
from chars import draw_stick, draw_stick_sitting

FLOOR = set.FLOOR
CSC = 2.45

def _g(part, key, default):
    gest = part.get("gest", {})
    return gest.get(key, default)

def _mouth(mouths, key, idle=1):
    m = mouths.get(key, 0)
    return m if m else idle

def _office(d, plant_at=None, cooler=True, clock=None):
    set.base(d)
    set.window_grid(d, 30, 290)
    if cooler:
        set.water_cooler(d, 252)
    set.graph_poster(d, 365, 330)
    if clock:
        hh, mm, lab = clock
        set.clockt(d, 480, 250, hh=hh, mm=mm, label=lab)
    else:
        set.clockt(d, 480, 250, hh=9, mm=0)
    set.shelf_binders(d, 570, 290)
    if plant_at:
        set.plant(d, plant_at, FLOOR, s=0.8)

# ------------------------------------------------------------ cast helpers

def draw_cast(canvas, d, part, mouths, cast, xs, scale=CSC, scales=None,
              sitting=None, phone_who=None, paper_who=None, **kw):
    """cast: list like ['nin','shef'] — drawn left to right at xs."""
    for i, who in enumerate(cast):
        x = xs[i]
        sc = (scales[i] if scales else scale)
        sit = sitting and sitting[i]
        arms = dict(armL=_g(part, f"{who}_l", 10.0), armR=_g(part, f"{who}_r", 10.0))
        m = _mouth(mouths, who, 1)
        extra = {}
        if who == "nin":
            extra = dict(glasses="square", badge="N")
        elif who == "shef":
            extra = dict(glasses="round", tie=INK)
        elif who == "kli":
            extra = dict(cap="kepka")
        elif who == "tren":
            extra = dict(hair="cap", badge="A4")
        elif who == "dir":
            extra = dict(cap="peak", mustache=True, tie=INK)
        elif who == "masha":
            extra = dict(hair="bob")
        if phone_who == who:
            extra["phone"] = True
            arms["armR"] = _g(part, f"{who}_r", 42.0)
        if paper_who == who:
            extra["paper"] = True
            arms["armR"] = _g(part, f"{who}_r", 40.0)
        if sit:
            seat, fl = sit
            if who == "shef":
                extra.pop("tie", None)
            draw_stick_sitting(canvas, x, seat, fl, mouth=m, scale=sc, d=d,
                               armL=arms["armL"] + 4, armR=arms["armR"] + 4, **extra)
        else:
            draw_stick(canvas, x, FLOOR, mouth=m, scale=sc, d=d, **arms, **extra)

def _parse_board(part):
    """board cfg: [title, [(text,style),...], sub] or None."""
    return part.get("board")

# ------------------------------------------------------------ shots

def shot_card(canvas, d, part, mouths, arms):
    """Big centered board; optional characters. cfg: board=[title,lines,sub],
    cast/xs optional."""
    _office(d)
    cast = part.get("cast", [])
    board = _parse_board(part)
    x0, y0, x1, y1 = (250, 350, 690, 640)
    if not cast:
        x0, y0, x1, y1 = (120, 330, 600, 700)
    if board:
        set.big_board(d, x0, y0, x1, y1, lines=board[1], title=board[0], sub=board[2])
    if cast:
        xs = part.get("xs", [150, 590])
        draw_cast(canvas, d, part, mouths, cast, xs,
                  phone_who=part.get("phone_who"), paper_who=part.get("paper_who"))
        set.shadows(d, xs)

def shot_two(canvas, d, part, mouths, arms):
    """Two-shot dialogue. part: cast (2), xs, optional angry (who), phone_who,
    paper_who, clock=(hh,mm,label), var='desks' draws desks behind."""
    _office(d, clock=part.get("clock"))
    cast = part.get("cast", ["nin", "shef"])
    xs = part.get("xs", [200, 500])
    if part.get("var") == "desks":
        set.desk(d, 60, 300, 800)
        set.laptop(d, 180, 800, "РАБОТА", s=0.9)
        set.desk(d, 420, 660, 800)
        set.paper_pile(d, 540, 800, n=4, s=0.9)
    draw_cast(canvas, d, part, mouths, cast, xs, phone_who=part.get("phone_who"),
              paper_who=part.get("paper_who"))
    if part.get("angry") == cast[0] or part.get("angry") == "left":
        pass  # angry brows need redraw; handled via gest overrides in practice
    set.shadows(d, xs)

def shot_nin_desk(canvas, d, part, mouths, arms):
    """Nin sitting at desk (laptop / papers pile / mug). cfg: on=['laptop','pile','mug'],
    pile_n, labels: laptop label; clock."""
    _office(d, clock=part.get("clock"))
    on = part.get("on", ["laptop"])
    set.desk(d, 380, 690, 790)
    if "laptop" in on:
        set.laptop(d, 585, 790, part.get("laptop_label", "РАБОТА"))
    if "pile" in on:
        set.paper_pile(d, 452, 790, n=part.get("pile_n", 6), s=1.0)
    if "mug" in on:
        set.mug_on(d, 445, 790, "КОФЕ")
    seat = 800
    draw_cast(canvas, d, part, mouths, ["nin"], [262], sitting=[(seat, FLOOR)])
    set.shadows(d, [262])

def shot_board(canvas, d, part, mouths, arms):
    """Wall board with content + optional char presenting. cfg: board, cast/xs,
    door (label), clock."""
    _office(d, clock=part.get("clock"))
    if part.get("door"):
        set.door(d, 500, FLOOR, label=part.get("door"))
    board = _parse_board(part)
    cast = part.get("cast", [])
    if board:
        x0, x1 = (235, 660) if cast else (150, 570)
        set.big_board(d, x0, 380, x1, 700, lines=board[1], title=board[0], sub=board[2])
    if cast:
        xs = part.get("xs", [130])
        draw_cast(canvas, d, part, mouths, cast, xs,
                  phone_who=part.get("phone_who"), paper_who=part.get("paper_who"))
        set.shadows(d, xs)

def shot_phone(canvas, d, part, mouths, arms):
    """Big chat phone right + character left. cfg: who, rows [(text,mark)],
    clock_label (phone header time), button (orange big button text)."""
    _office(d, clock=part.get("clock"))
    who = part.get("who", "nin")
    rows = part.get("rows", [("РАБОЧИЙ ЧАТ", 0)])
    n = len(rows)
    y1 = 430 + 120 + n * 68 + 40 + (80 if part.get("button") else 0)
    rect = set.big_phone(d, 375, 425, 690, min(y1, 960), header=part.get("hdr", "РАБОЧИЙ ЧАТ"))
    if part.get("clock_label"):
        set.phone_clock(d, rect, part.get("clock_label"))
        set.chat_rows(d, rect, rows, start_dy=140)
    else:
        set.chat_rows(d, rect, rows)
    if part.get("button"):
        set.phone_button(d, rect, part["button"], dy=140 + n * 68 + 6)
    draw_cast(canvas, d, part, mouths, [who], [155], phone_who=who)
    set.shadows(d, [155])

def shot_form(canvas, d, part, mouths, arms):
    """A4 form center + char(s). cfg: form=[title, rows, footer, foot_orange],
    cast/xs, paper_who."""
    _office(d)
    form = part.get("form", ("АНКЕТА", [], None, False))
    cast = part.get("cast", [])
    if cast:
        fx0, fw = 300, 270
    else:
        fx0, fw = 225, 270
    set.a4_form(d, fx0, 340, fw, title=form[0], rows=form[1], footer=form[2],
                foot_orange=form[3] if len(form) > 3 else False)
    if cast:
        xs = part.get("xs", [130, 640])
        draw_cast(canvas, d, part, mouths, cast, xs, paper_who=part.get("paper_who"))
        set.shadows(d, xs)

def shot_star(canvas, d, part, mouths, arms):
    """1-star review card + cast. cfg: text, cast/xs."""
    _office(d)
    set.review_card(d, 230, 420, 300, stars=1, text=part.get("card_text", "НЕ УМЕЮТ РАБОТАТЬ"))
    cast = part.get("cast", ["nin", "shef"])
    xs = part.get("xs", [170, 560])
    draw_cast(canvas, d, part, mouths, cast, xs)
    set.shadows(d, xs)

def shot_calendar(canvas, d, part, mouths, arms):
    """One big or three-in-a-row calendars. cfg: months=[..], mark, ring,
    triple=True."""
    _office(d)
    months = part.get("months", ["МАРТ"])
    mark = part.get("mark")
    if part.get("triple"):
        for i, m in enumerate(months[:3]):
            set.calendar(d, 170 + i * 190, 520, w=170, h=190, month=m,
                         mark=mark if i == len(months[:3]) - 1 else None,
                         ring=part.get("ring", False) and i == len(months[:3]) - 1)
    else:
        set.calendar(d, 360, 540, w=230, h=240, month=months[0], mark=mark,
                     ring=part.get("ring", False))
    cast = part.get("cast", [])
    if cast:
        xs = part.get("xs", [120, 610])
        draw_cast(canvas, d, part, mouths, cast, xs)
        set.shadows(d, xs)

def shot_bucket(canvas, d, part, mouths, arms):
    """Bucket labeled (ОБРАТНАЯ СВЯЗЬ) + form + cast. cfg: bucket label."""
    _office(d)
    set.bucket(d, 520, 900, s=1.15, label=part.get("bucket", "ОБРАТНАЯ СВЯЗЬ"))
    cast = part.get("cast", ["nin", "shef"])
    xs = part.get("xs", [150, 330])
    draw_cast(canvas, d, part, mouths, cast, xs, paper_who=part.get("paper_who"))
    set.shadows(d, xs)

def shot_situation(canvas, d, part, mouths, arms):
    """A4 'situation' form (like a resume) handed over. cfg: form, cast."""
    shot_form(canvas, d, part, mouths, arms)

def shot_puddle(canvas, d, part, mouths, arms):
    """Nin standing in a puddle (soaked shoes). cfg: cast/xs."""
    _office(d, cooler=False)
    set.puddle(d, 260, FLOOR, w=380)
    cast = part.get("cast", ["nin", "shef"])
    xs = part.get("xs", [260, 560])
    draw_cast(canvas, d, part, mouths, cast, xs)
    set.shadows(d, [560])

def shot_trainer(canvas, d, part, mouths, arms):
    """Trainer at flipchart. cfg: board lines, cast (trainer + nin)."""
    _office(d, cooler=False, plant_at=690)
    board = _parse_board(part)
    set.big_board(d, 260, 370, 660, 640, lines=board[1] if board else [],
                  title=board[0] if board else "ТРЕНИНГ", sub=None)
    cast = part.get("cast", ["tren", "nin"])
    xs = part.get("xs", [120, 560])
    draw_cast(canvas, d, part, mouths, cast, xs, paper_who=part.get("paper_who"))
    set.shadows(d, xs)

def shot_breathe(canvas, d, part, mouths, arms):
    """Everyone breathes: trainer + nin, eyes closed (frown-mouth idle),
    small arcs above heads. cfg: board optional."""
    _office(d, cooler=False, plant_at=690)
    if part.get("board"):
        b = part["board"]
        set.big_board(d, 260, 370, 660, 600, lines=b[1], title=b[0])
    cast = part.get("cast", ["tren", "nin"])
    xs = part.get("xs", [200, 520])
    draw_cast(canvas, d, part, mouths, cast, xs)
    for x in xs:
        for k in range(2):
            d.arc([S(x - 30 + k * 26), S(560 - k * 14), S(x - 4 + k * 26), S(586 - k * 14)],
                  200, 340, fill=GRAY, width=S(4))
    set.shadows(d, xs)

def shot_leave(canvas, d, part, mouths, arms):
    """Character walks to the ДОМОЙ door. cfg: who, door label, clock."""
    _office(d, clock=part.get("clock"))
    set.door(d, 510, FLOOR, label=part.get("door", "ДОМОЙ"))
    who = part.get("who", "nin")
    draw_cast(canvas, d, part, mouths, [who], [part.get("x", 300)],
              phone_who=part.get("phone_who"))
    set.shadows(d, [part.get("x", 300)])

def shot_equal_desks(canvas, d, part, mouths, arms):
    """Two desks: same ЗАРПЛАТА banner, Nin's pile huge, Kli's tiny.
    cfg: names=(l,r), piles=(n_big,n_small), bar text."""
    _office(d)
    names = part.get("names", ("НИН", "ГОША"))
    piles = part.get("piles", (8, 2))
    bar = part.get("bar", "ЗАРПЛАТА = ЗАРПЛАТА")
    set.desk(d, 50, 330, 800)
    set.paper_pile(d, 290, 800, n=piles[0], s=1.05)
    set.desk(d, 420, 700, 800)
    set.paper_pile(d, 660, 800, n=piles[1], s=1.0)
    set.nameplate(d, 190, 700, names[0], w=130, h=40)
    set.nameplate(d, 560, 700, names[1], w=130, h=40)
    # top equality bar
    d.rectangle([S(120), S(360), S(620), S(420)], fill=WHITE, outline=INK, width=S(4))
    fnt = fit_font(d, bar, S(460), 26, floor=15)
    ctext(d, S(370), S(390), bar, fnt, ORANGE)
    cast = part.get("cast", ["nin", "kli"])
    xs = part.get("xs", [130, 500])
    draw_cast(canvas, d, part, mouths, cast, xs, sitting=[(800, FLOOR), (800, FLOOR)])
    set.shadows(d, [130, 500])

def shot_thanks_form(canvas, d, part, mouths, arms):
    """СПАСИБО form: ЗА ПЕРЕРАБОТКИ / ДОПЛАТА 0₽. cfg: rows."""
    _office(d)
    form = part.get("form", ("СПАСИБО", ["ЗА ПЕРЕРАБОТКИ", "ДОПЛАТА: 0 ₽"], None, False))
    set.a4_form(d, 300, 360, 280, title=form[0], rowspec=[(t, "plain") for t in form[1]],
                footer=form[2], foot_orange=True)
    cast = part.get("cast", ["kli"])
    xs = part.get("xs", [130])
    draw_cast(canvas, d, part, mouths, cast, xs, paper_who=part.get("paper_who"))
    set.shadows(d, xs)

def shot_rent(canvas, d, part, mouths, arms):
    """Rent form: АРЕНДА КВАРТИРЫ / К ОПЛАТЕ: РУБЛИ / «СПАСИБО» НЕ ПРИНИМАЕМ."""
    _office(d)
    set.a4_form(d, 290, 340, 300, title="АРЕНДА КВАРТИРЫ",
                rowspec=[("К ОПЛАТЕ: РУБЛИ", "plain"), ("«СПАСИБО» НЕ ПРИНИМАЕМ", "orange")])
    cast = part.get("cast", ["kli"])
    xs = part.get("xs", [120])
    draw_cast(canvas, d, part, mouths, cast, xs)
    set.shadows(d, xs)

def shot_dinner(canvas, d, part, mouths, arms):
    """Gosha eats dinner, NO laptop: table + plate, clock 20:00, УЖИН БЕЗ НОУТБУКА."""
    _office(d, clock=(20, 0, "20:00"), cooler=False)
    set.desk(d, 380, 690, 790)
    set.tray_salad(d, 540, 786)
    set.nameplate(d, 360, 430, "УЖИН БЕЗ НОУТБУКА", w=300, h=46)
    cast = part.get("cast", ["kli"])
    xs = part.get("xs", [560])
    draw_cast(canvas, d, part, mouths, cast, xs, sitting=[(800, FLOOR)])
    set.shadows(d, [560])

def shot_laptop_closed(canvas, d, part, mouths, arms):
    """18:00, laptop closed — Kli about to leave."""
    _office(d, clock=(18, 0, "18:00"))
    set.desk(d, 380, 690, 790)
    d.rectangle([S(505), S(768), S(665), S(786)], fill=PROP, outline=INK, width=S(4))
    ctext(d, S(585), S(752), "ЗАКРЫТ", F(S(15)), GRAY)
    cast = part.get("cast", ["kli", "nin"])
    xs = part.get("xs", [560, 170])
    draw_cast(canvas, d, part, mouths, cast, xs)
    set.shadows(d, xs)

def shot_cta(canvas, d, part, mouths, arms):
    """Final CTA: gift box + handwritten link card + Nin. cfg: lines."""
    _office(d, cooler=False, plant_at=120)
    set.gift_box(d, 500, 900, s=1.1, label="НА ПОДАРОК")
    set.link_card(d, 150, 540, 380,
                  lines=part.get("cta_lines", ("НУЖНА ПОМОЩЬ", "НА ПОДАРОК",
                                               "yoomoney.ru/fundraise/",
                                               "1MF3NQ4GJID.261228")))
    draw_cast(canvas, d, part, mouths, ["nin"], [610], scale=1.35)
    d.line([(S(545), S(700)), (S(430), S(640))], fill=ORANGE, width=S(6))
    d.polygon([(S(430), S(640)), (S(452), S(636)), (S(444), S(660))], fill=ORANGE)
    set.shadows(d, [610])

def shot_photos(canvas, d, part, mouths, arms):
    """Wall with 3 employee photos, 2 crossed out. cfg: crossed count."""
    _office(d, cooler=False)
    n = part.get("crossed", 2)
    for i in range(3):
        set.photo_frame(d, 130 + i * 180, 400, w=130, h=160, crossed=i < n)
    ctext(d, S(370), S(620), part.get("cap", "БЫЛО 3 — ОСТАЛСЯ 1"), F(S(22)), INK)
    cast = part.get("cast", ["nin"])
    xs = part.get("xs", [360])
    draw_cast(canvas, d, part, mouths, cast, xs, scale=1.35)
    set.shadows(d, xs)

def shot_vacancy(canvas, d, part, mouths, arms):
    """Empty chair + desk + ВАКАНСИЯ НЕ ОТКРЫТА sign."""
    _office(d)
    set.desk(d, 300, 560, 800)
    set.laptop(d, 430, 800, "", s=0.95)
    d.rounded_rectangle([S(190), S(560), S(470), S(620)], radius=S(10), fill=WHITE,
                        outline=INK, width=S(4))
    ctext(d, S(330), S(590), part.get("sign", "ВАКАНСИЮ ТАК И НЕ ОТКРЫЛИ"), F(S(17)), ORANGE)
    cast = part.get("cast", ["nin"])
    xs = part.get("xs", [620])
    draw_cast(canvas, d, part, mouths, cast, xs)
    set.shadows(d, xs)

def shot_money_split(canvas, d, part, mouths, arms):
    """ПРЕМИЯ 0₽ vs КОРПОРАТИВ 20 000₽ board + cast."""
    _office(d)
    set.big_board(d, 220, 360, 680, 660, title=part.get("title", "ДЕКАБРЬ"),
                  lines=[("ПРЕМИЯ: 0 ₽", "big"), ("КОРПОРАТИВ: 20 000 ₽", "orange")])
    cast = part.get("cast", ["nin", "shef"])
    xs = part.get("xs", [110, 640])
    draw_cast(canvas, d, part, mouths, cast, xs)
    set.shadows(d, xs)

def shot_record_year(canvas, d, part, mouths, arms):
    """Director with wine glass: РЕКОРДНЫЙ ГОД."""
    _office(d)
    set.big_board(d, 240, 360, 660, 560, title=None,
                  lines=[("РЕКОРДНЫЙ ГОД", "big")])
    cast = part.get("cast", ["dir", "nin"])
    xs = part.get("xs", [170, 560])
    draw_cast(canvas, d, part, mouths, cast, xs)
    # wine glass for dir
    gx, gy = xs[0] + 70, 700
    d.line([(S(gx), S(gy)), (S(gx), S(gy + 40))], fill=INK, width=S(4))
    d.ellipse([S(gx - 16), S(gy - 26), S(gx + 16), S(gy + 6)], fill=WHITE, outline=INK,
              width=S(3))
    d.arc([S(gx - 16), S(gy - 20), S(gx + 16), S(gy + 4)], 0, 180, fill=ORANGE, width=S(4))
    set.shadows(d, xs)

def shot_contest(canvas, d, part, mouths, arms):
    """КОНКУРС: изобрази счастливого сотрудника — banner + dir + nin not standing."""
    _office(d)
    set.big_board(d, 230, 360, 670, 560, title="КОНКУРС",
                  lines=[("ИЗОБРАЗИ СЧАСТЛИВОГО", "plain"), ("СОТРУДНИКА", "big")])
    cast = part.get("cast", ["dir", "nin"])
    xs = part.get("xs", [170, 560])
    draw_cast(canvas, d, part, mouths, cast, xs)
    set.shadows(d, xs)

def shot_statement(canvas, d, part, mouths, arms):
    """Заявление-трансформер: ПРОШУ НИНА ЗАХОТЕТЬ УВОЛИТЬСЯ."""
    _office(d)
    set.a4_form(d, 250, 330, 300, title="ЗАЯВЛЕНИЕ НАЧАЛЬНИКА",
                rowspec=[("ПРОШУ НИНА", "big"), ("ЗАХОТЕТЬ УВОЛИТЬСЯ", "big")],
                footer="подпись __________", foot_orange=False)
    cast = part.get("cast", ["nin", "shef"])
    xs = part.get("xs", [110, 630])
    draw_cast(canvas, d, part, mouths, cast, xs, paper_who=part.get("paper_who"))
    set.shadows(d, xs)

def shot_rassrochka(canvas, d, part, mouths, arms):
    """РАССРОЧКА ОФОРМЛЕНА banner (fridge bought)."""
    _office(d)
    set.big_board(d, 230, 380, 670, 620, title=None,
                  lines=[("РАССРОЧКА", "big"), ("ОФОРМЛЕНА", "orangebox")])
    cast = part.get("cast", ["nin", "shef"])
    xs = part.get("xs", [140, 590])
    draw_cast(canvas, d, part, mouths, cast, xs)
    set.shadows(d, xs)

def shot_send(canvas, d, part, mouths, arms):
    """Phone with ОТПРАВЛЕНО (anketa sent). cfg: rows / button."""
    part2 = dict(part)
    part2.setdefault("hdr", "АНКЕТА")
    part2.setdefault("rows", [("ОТПРАВЛЕНО", 1)])
    shot_phone(canvas, d, part2, mouths, arms)

SHOTS = {
    "card": shot_card,
    "two": shot_two,
    "nin_desk": shot_nin_desk,
    "board": shot_board,
    "phone": shot_phone,
    "form": shot_form,
    "star": shot_star,
    "calendar": shot_calendar,
    "bucket": shot_bucket,
    "situation": shot_situation,
    "puddle": shot_puddle,
    "trainer": shot_trainer,
    "breathe": shot_breathe,
    "leave": shot_leave,
    "equal_desks": shot_equal_desks,
    "thanks_form": shot_thanks_form,
    "rent": shot_rent,
    "dinner": shot_dinner,
    "laptop_closed": shot_laptop_closed,
    "cta": shot_cta,
    "photos": shot_photos,
    "vacancy": shot_vacancy,
    "money_split": shot_money_split,
    "record_year": shot_record_year,
    "contest": shot_contest,
    "statement": shot_statement,
    "rassrochka": shot_rassrochka,
    "send": shot_send,
}

def draw(canvas, d, part, mouths, arms, tick=0):
    SHOTS[part["shot"]](canvas, d, part, mouths, arms)
