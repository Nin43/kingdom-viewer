# -*- coding: utf-8 -*-
"""Определение стороны по тексту комментария — единая логика для всего проекта."""
import re

FOREST_KEYS = ["лес", "les", "елс", "🌳", "🌲", "🌴", "елк", "лесн"]
DESERT_KEYS = ["пустын", "пустин", "песок", "песоч", "desert", "🌵", "песчан", "пуст"]
PEACE_KEYS = ["друж", "мир"]


def norm(t: str) -> str:
    t = (t or "").lower().replace("ё", "е").replace("э", "е").replace("і", "и").replace("ї", "и")
    t = re.sub(r"([а-яa-z])\1{2,}", r"\1", t)  # леееееес -> лес
    t = re.sub(r"\bл[еи]с\w*", "лес", t)         # ліс, лесу, лесом -> лес
    t = re.sub(r"\s+", " ", t)
    return t


def classify(txt: str) -> str:
    t = norm(txt)
    forest = any(k in t for k in FOREST_KEYS)
    desert = any(k in t for k in DESERT_KEYS)
    peace = any(k in t for k in PEACE_KEYS)
    if forest and desert:
        return "PEACE"
    if desert:
        return "DESERT"
    if forest:
        return "FOREST"
    if peace:
        return "PEACE"
    return "NONE"


def resolve(votes):
    """votes — список сторон из всех комментариев одного аккаунта."""
    sides = [v for v in votes if v in ("FOREST", "DESERT")]
    if len(set(sides)) > 1:
        return "PEACE"
    if sides:
        return max(set(sides), key=sides.count)
    if "PEACE" in votes:
        return "PEACE"
    return "NONE"
