"""Scene dispatcher for vacation skit: big characters (scale ~1.9, FLOOR=1000)."""
import chars, set as S_
from chars import draw_stick
from art import *

FLOOR = S_.FLOOR
CSC = 1.9                 # hero scale — big like the reference
NIN_X, BOSS_X = 235, 525

NIN_KW = dict(badge=True)
BOSS_KW = dict(glasses="round", tie=VIOLET, mustache=True)

def _nin(canvas, d, mouths, arms, x=NIN_X, scale=CSC, **kw):
    p = dict(NIN_KW); p.update(kw)
    al = p.pop("armL", arms.get("nin_l", 10.0))
    ar = p.pop("armR", arms.get("nin_r", 10.0))
    draw_stick(canvas, x, FLOOR, mouth=mouths.get("nin", 0),
               armL=al, armR=ar, d=d, scale=scale, **p)

def _boss(canvas, d, mouths, arms, x=BOSS_X, scale=CSC * 1.03, **kw):
    p = dict(BOSS_KW); p.update(kw)
    al = p.pop("armL", arms.get("boss_l", 10.0))
    ar = p.pop("armR", arms.get("boss_r", 10.0))
    draw_stick(canvas, x, FLOOR, mouth=mouths.get("boss", 0),
               armL=al, armR=ar, d=d, scale=scale, **p)

def _queue_person(canvas, d, x, scale=1.15, mouth=0, wave=False):
    draw_stick(canvas, x, 935, mouth=mouth, armL=10, armR=120 if wave else 10,
               d=d, scale=scale)

def draw(canvas, d, part, mouths, arms, tick=0):
    shot = part["shot"]
    flags = part
    if shot == "fence":
        # queue of candidates behind the picket fence, big characters in front
        for i, qx in enumerate((78, 172, 266, 360)):
            _queue_person(canvas, d, qx, scale=1.1 + 0.05 * (i % 2),
                          mouth=0, wave=(i == 2))
        S_.fence(d)
        S_.floor_line(d)
        S_.shadows(d, [NIN_X, BOSS_X])
        _nin(canvas, d, mouths, arms)
        _boss(canvas, d, mouths, arms,
              armL=float(flags.get("boss_point", 55)))
    elif shot == "office":
        S_.windows_detail(d, "ОФИС")
        S_.floor_line(d)
        S_.plant(d, 660)
        S_.clock(d, 88, 250, "18:00")
        S_.shadows(d, [NIN_X, BOSS_X])
        _nin(canvas, d, mouths, arms)
        _boss(canvas, d, mouths, arms)
    elif shot == "desk_nin":
        S_.windows_detail(d, "ОФИС")
        S_.floor_line(d)
        S_.desk(d, 100, 470)
        S_.laptop(d, 290)
        S_.poster(d, 510, 300, 690, 470, "ПЛАН", ["сделать", "сделать", "…"], accent=False)
        S_.shadows(d, [300])
        _nin(canvas, d, mouths, arms, x=300, armL=45, armR=45)
    elif shot == "desk_boss":
        S_.windows_detail(d, "ОФИС")
        S_.floor_line(d)
        S_.desk(d, 250, 620)
        S_.laptop(d, 430)
        S_.folder_stack(d, 585, labels=["ОТЧЁТ", "СРОЧНО", ""])
        S_.shadows(d, [430])
        _boss(canvas, d, mouths, arms, x=430, armL=45, armR=45)
    elif shot == "panel":
        S_.windows_detail(d, "ОФИС")
        S_.floor_line(d)
        title, lines = flags["panel"]
        S_.poster(d, 340, 300, 690, 700, title, lines, accent=True)
        S_.shadows(d, [170])
        who = flags.get("who", "boss")
        if who == "boss":
            _boss(canvas, d, mouths, arms, x=170, armR=120)  # points at panel
        else:
            _nin(canvas, d, mouths, arms, x=170, armR=120)
        if flags.get("clock"):
            S_.clock(d, 620, 200, flags["clock"])
    elif shot == "suitcase":
        S_.windows_detail(d, "ОФИС")
        S_.floor_line(d)
        S_.plant(d, 660)
        S_.suitcase(d, 365)
        S_.shadows(d, [NIN_X, BOSS_X])
        _nin(canvas, d, mouths, arms)
        _boss(canvas, d, mouths, arms)
    else:
        raise ValueError(f"unknown shot {shot}")

# re-export for scenes that referenced draw_stick via chars
