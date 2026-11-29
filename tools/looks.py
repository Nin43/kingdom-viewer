# -*- coding: utf-8 -*-
"""ВАРИАНТЫ ВНЕШНОСТИ БОЙЦОВ — каждый подписчик выглядит по-своему.

Детерминированно: вид зависит только от ника, поэтому у одного и того же
человека в кадрах, на постере и в финальном списке ОДИН И ТОТ ЖЕ солдат.
Палитра — из 1-й серии, поэтому разнообразие не ломает стиль.

Что варьируется (16 384 комбинации до черт лица, а с чертами — миллионы):
  • рост            — 6 значений
  • шлем            — 6 форм (купол/купол с гребнем/островерхий/круглый/
                      ободок/рогатый) × 2 варианта ношения
  • перо/гребень    — 5 цветов
  • накидка/плащ    — 5 цветов, включая «нет»
  • щит              — 5 цветов, включая «нет»
  • оружие          — меч / копьё / топор (только у 598 вооружённых)
  • глаза          — 4 формы, брови 3, улыбка 4, веснушки/румянец, очки
  • борода/усы      — 4 варианта
  • волосы из-под шлема — 4 цвета
  • детали          — царапина, повязка, серьга
"""
import hashlib
import random

# ---------- палитры в стиле 1-й серии ----------
BODY_F = [(62, 150, 66), (78, 168, 82), (52, 132, 60), (94, 180, 96), (44, 118, 54)]
BODY_D = [(226, 160, 74), (214, 140, 60), (240, 178, 92), (196, 124, 52), (232, 150, 66)]
HELM_F = [(58, 122, 56), (44, 104, 48), (78, 142, 70), (36, 90, 44), (96, 158, 86)]
HELM_D = [(240, 196, 70), (222, 170, 54), (250, 212, 96), (200, 150, 44), (236, 184, 62)]
CREST = [(86, 209, 116), (250, 226, 120), (232, 96, 78), (108, 176, 246), (240, 150, 200),
         (255, 255, 255), (168, 128, 240)]
CAPE = [(196, 60, 48), (40, 74, 140), (128, 74, 160), (36, 36, 44), (150, 110, 60),
        (60, 130, 110)]
SHIELD = [(214, 168, 60), (170, 60, 54), (62, 100, 160), (120, 150, 80), (60, 60, 70)]
HAIR_COL = [(122, 79, 40), (62, 44, 34), (196, 150, 70), (150, 70, 40), (230, 220, 210)]
HELM_SHAPES = ["dome", "dome_crest", "point", "round", "band", "horn"]
EYES = ["dot", "happy", "wide"]
BROWS = ["none", "up", "thick"]
SMILES = ["smile", "open", "grin"]
BEARDS = ["none", "none", "none", "goatee", "full"]   # без усов — они ели рот
WEAPONS = ["sword", "spear", "axe"]
H = [150, 158, 164, 170, 176, 182]


def seed_of(name: str) -> int:
    return int(hashlib.md5(name.lower().encode("utf-8")).hexdigest()[:12], 16)


def look(name: str, side: str, armed: bool, force_variant: int = None):
    """Возвращает словарь-описание внешности. Одинаков для ника всегда."""
    rnd = random.Random(seed_of(name) if force_variant is None else force_variant)
    side = "desert" if side == "DESERT" else "forest"
    v = {
        "name": name,
        "side": side,
        "h": rnd.choice(H),
        "body": rnd.choice(BODY_F if side == "forest" else BODY_D),
        "helm_col": rnd.choice(HELM_F if side == "forest" else HELM_D),
        "helm": rnd.choice(HELM_SHAPES),
        "crest": rnd.choice(CREST),
        "cape": rnd.choice([None] + CAPE),
        "shield": rnd.choice([None] + SHIELD),
        "weapon": (rnd.choice(WEAPONS) if armed else None),
        "eyes": rnd.choice(EYES),
        "brows": rnd.choice(BROWS),
        "smile": rnd.choice(SMILES),
        "beard": rnd.choice(BEARDS),
        "hair": rnd.choice(HAIR_COL),
        "cheeks": rnd.random() < 0.35,
        "freckles": rnd.random() < 0.22,
        "glasses": rnd.random() < 0.07,
        "scar": rnd.random() < 0.08,
        "bandage": rnd.random() < 0.08,
        "earring": rnd.random() < 0.10,
        "horns": 1 if rnd.random() < 0.5 else 2,
        "skin": (246, 220, 174) if rnd.random() < 0.6 else (226, 190, 142),
    }
    if v["helm"] in ("dome_crest", "point"):
        v["crest_on"] = True
    elif v["helm"] == "round":
        v["crest_on"] = False
    else:
        v["crest_on"] = rnd.random() < 0.45
    return v


def describe(v) -> str:
    """Короткое человекочитаемое описание — для финального списка."""
    parts = []
    parts.append("лес" if v["side"] == "forest" else "пустыня")
    if v["weapon"]:
        parts.append({"sword": "меч", "spear": "копьё", "axe": "топор"}[v["weapon"]])
    else:
        parts.append("без оружия")
    if v["shield"]:
        parts.append("щит")
    if v["beard"] != "none":
        parts.append({"mustache": "усы", "goatee": "бородка", "full": "борода"}[v["beard"]])
    if v["glasses"]:
        parts.append("очки")
    return ", ".join(parts)
