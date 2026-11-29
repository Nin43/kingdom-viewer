# -*- coding: utf-8 -*-
"""РОСТЕР АРМИИ: случайное разделение подписчиков по сторонам + уникальный вид.

Использование:
    .venv/bin/python tools/roster.py                    # из data/subscribers.json
    .venv/bin/python tools/roster.py followers_1.json   # + добавить список ников
    .venv/bin/python tools/roster.py names.txt          # один ник на строку

Понимает:
  • выгрузку Instagram (followers_1.json / following.json) — {"string_list_data":[{...}]}
  • обычный JSON-массив ников или {"followers": ["..."]}
  • CSV с первой колонкой user/username/nickname
  • TXT — один ник на строку

Правило сторон: если человек реально писал «лес»/«пустыня» — уважаем его выбор.
Остальным (и всем новым из списка подписчиков) сторона выпадает СЛУЧАЙНО,
но детерминированно: перезапуск даёт тот же результат (seed от ника).
"""
import csv
import json
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
from looks import look, describe, seed_of  # noqa: E402

DATA = "data/subscribers.json"
OUT = "data/roster.json"
WEAPONS_TOTAL = 598          # 598 лайков = 598 вооружённых
FOREST_SHARE = 0.55          # лес чуть больше — как в 1-й серии


# ---------------------------------------------------------------- чтение ников
def read_names(path):
    low = path.lower()
    if low.endswith(".csv"):
        names = []
        with open(path, encoding="utf-8-sig", newline="") as f:
            for row in csv.reader(f):
                if not row:
                    continue
                cell = row[0].strip().lstrip("@")
                if cell and cell.lower() not in ("user", "username", "nickname", "ник"):
                    names.append(cell)
        return names
    if low.endswith(".txt"):
        with open(path, encoding="utf-8-sig") as f:
            return [l.strip().lstrip("@") for l in f if l.strip()]

    raw = json.load(open(path, encoding="utf-8"))
    names = []

    def walk(obj):
        if isinstance(obj, str):
            if 1 < len(obj) < 60 and " " not in obj.strip():
                names.append(obj.strip().lstrip("@"))
        elif isinstance(obj, list):
            for x in obj:
                walk(x)
        elif isinstance(obj, dict):
            if "string_list_data" in obj:                 # выгрузка Instagram
                for it in obj["string_list_data"]:
                    if isinstance(it, dict) and it.get("value"):
                        names.append(str(it["value"]).strip().lstrip("@"))
                return
            for key in ("user", "username", "nick", "nickname", "name", "value", "href"):
                if isinstance(obj.get(key), str):
                    names.append(obj[key].strip().lstrip("@").split("/")[-1])
                    return
            for v in obj.values():
                walk(v)

    walk(raw)
    return names


# ---------------------------------------------------------------- сборка
def build(followers=None, extra_names=None):
    """followers — список подписчиков (главный источник).
    extra_names — ники из комментариев: НЕ добавляем новых людей, но если такой
    человек есть среди подписчиков — уважаем его реальный выбор стороны."""
    db = json.load(open(DATA, encoding="utf-8")) if os.path.exists(DATA) else {"fighters": [], "no_side": []}
    votes = {}
    for e in db["fighters"]:
        votes[e["user"].lower()] = e["side"]
    for e in db.get("no_side", []):
        votes[e["user"].lower()] = e["side"]

    if followers:
        known = {}
        for nm in followers:
            nm = nm.strip().lstrip("@")
            if len(nm) >= 2:
                known.setdefault(nm.lower(), {"user": nm, "vote": votes.get(nm.lower(), "NONE")})
        for nm in (extra_names or []):
            key = nm.strip().lstrip("@").lower()
            if key in known and votes.get(key) not in (None, "NONE"):
                known[key]["vote"] = votes[key]
    else:
        known = {}
        for e in db["fighters"]:
            known[e["user"].lower()] = {"user": e["user"], "vote": e["side"]}
        for e in db.get("no_side", []):
            known.setdefault(e["user"].lower(), {"user": e["user"], "vote": e["side"]})
        for nm in (extra_names or []):
            nm = nm.strip().lstrip("@")
            if len(nm) >= 2:
                known.setdefault(nm.lower(), {"user": nm, "vote": "NONE"})

    people = sorted(known.values(), key=lambda e: e["user"].lower())
    n = len(people)
    honoured = sum(1 for p in people if p["vote"] in ("FOREST", "DESERT"))

    # --- стороны ---
    forest = []
    desert = []
    peace = []
    for p in people:
        vote = p["vote"]
        if vote == "FOREST":
            forest.append(p)
        elif vote == "DESERT":
            desert.append(p)
        elif vote == "PEACE":
            peace.append(p)
        else:
            r = random.Random(seed_of(p["user"] + "|side"))
            (forest if r.random() < FOREST_SHARE else desert).append(p)

    # --- оружие: ровно 598 на всю армию, но не больше, чем людей ---
    armed_total = min(WEAPONS_TOTAL, n)
    pool = [p for p in people]
    rnd = random.Random(598)
    rnd.shuffle(pool)
    armed = {p["user"].lower() for p in pool[:armed_total]}

    def fix(v):
        for k in ("body", "helm_col", "crest", "cape", "shield", "hair", "skin"):
            if isinstance(v.get(k), list):
                v[k] = tuple(v[k])
        return v

    roster = []
    for group, side in ((forest, "FOREST"), (desert, "DESERT")):
        for p in group:
            v = look(p["user"], side, p["user"].lower() in armed)
            roster.append({
                "user": p["user"], "side": side, "peace": False,
                "armed": p["user"].lower() in armed,
                "look": fix(v), "desc": describe(v),
            })
    # «за оба лагеря»: сражается в рядах той стороны, где меньше солдат
    smaller = "DESERT" if len(desert) < len(forest) else "FOREST"
    for p in peace:
        v = look(p["user"], smaller, p["user"].lower() in armed)
        roster.append({
            "user": p["user"], "side": smaller, "peace": True,
            "armed": p["user"].lower() in armed,
            "look": fix(v), "desc": "оба лагеря (" + describe(v) + ")",
        })

    counts = {k: sum(1 for r in roster if r["side"] == k and not r["peace"]) for k in ("FOREST", "DESERT")}
    counts["PEACE"] = sum(1 for r in roster if r["peace"])
    out = {
        "total": n,
        "honoured": honoured,
        "forest": counts["FOREST"],
        "desert": counts["DESERT"],
        "peace": counts["PEACE"],
        "armed": sum(1 for r in roster if r["armed"]),
        "unarmed": sum(1 for r in roster if not r["armed"]),
        "fighters": roster,
    }
    os.makedirs("data", exist_ok=True)
    json.dump(out, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    print(f"Всего подписчиков: {n}")
    if followers:
        print(f"  из них выбрали сторону ещё в 1-й серии: {honoured} (голос учтён, остальные — случайно)")
    print(f"  🌳 Лес: {counts['FOREST']}   🏜 Пустыня: {counts['DESERT']}   ☮ Мир: {counts['PEACE']}")
    print(f"  ⚔ С оружием: {out['armed']} (лайков на оружие: {WEAPONS_TOTAL})   ✋ Без оружия: {out['unarmed']}")
    if n <= WEAPONS_TOTAL:
        print(f"  ⚠ Людей меньше, чем лайков на оружие — вооружать пока некого. "
              f"Нужен полный список подписчиков (≈{WEAPONS_TOTAL * 1.6:.0f}+), чтобы часть осталась без оружия.")
    uniq = len({json.dumps(r["look"], sort_keys=True) for r in roster})
    print(f"  Уникальных внешностей: {uniq} из {n}")
    print(f"→ {OUT}")
    return out


if __name__ == "__main__":
    followers, extra = [], []
    for path in sys.argv[1:]:
        got = read_names(path)
        print(f"{path}: прочитано ников {len(got)}")
        if "social_media" in path.lower() or "posts" in path.lower():
            extra += got
        elif not followers and "follow" in path.lower():
            followers = followers + got
        else:
            extra += got
    build(followers or None, extra)
