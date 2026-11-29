# -*- coding: utf-8 -*-
"""Сборка списка бойцов из выгрузки комментариев Instagram.

Использование:
    .venv/bin/python tools/ingest.py comments_DgDa4T_tbPv.json
    .venv/bin/python tools/ingest.py comments_DgDa4T_tbPv.csv
    .venv/bin/python tools/ingest.py comments_DgDa4T_tbPv_dom.json

Понимает три формата:
  * .json  от tools/ig_comments.js        (user, text, likes, created, reply_to)
  * .csv   от tools/ig_comments.js        (user,text,likes,created)
  * .json  от igScrapeDOM()               (user, text)
  * .xlsx  старую выгрузку Dropbox        (автоопределение колонок)

Результат: data/subscribers.json + печать сводки (сколько за кого).
Повторный запуск БЕЗОПАСЕН: никто не теряется, история комментариев
дополняется, решения не перезатираются, если не появилось новых голосов.
"""
import csv
import json
import os
import re
import sys
import zipfile
from datetime import datetime, timezone
from xml.etree import ElementTree as ET

sys.path.insert(0, os.path.dirname(__file__))
from sides import classify, resolve  # noqa: E402

OUT = "data/subscribers.json"
NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"


def fix_mojibake(s):
    """Dropbox/Excel иногда отдают кириллицу как latin-1 поверх utf-8."""
    if not isinstance(s, str) or not s:
        return s or ""
    try:
        return s.encode("latin-1").decode("utf-8")
    except (UnicodeEncodeError, UnicodeDecodeError):
        return s


# ------------------------------------------------------------------ читалки
def read_mine_json(path):
    """Формат tools/ig_comments.js."""
    d = json.load(open(path, encoding="utf-8"))
    if isinstance(d, dict):
        d = d.get("comments") or d.get("data") or []
    out = []
    for r in d:
        out.append({
            "user": (r.get("user") or r.get("username") or "").strip(),
            "text": fix_mojibake(r.get("text") or r.get("comment") or ""),
            "likes": r.get("likes") or 0,
            "reply_to": r.get("reply_to") or "",
            "created": r.get("created") or r.get("date") or "",
        })
    return out


def read_csv(path):
    out = []
    with open(path, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            out.append({
                "user": (r.get("user") or "").strip(),
                "text": fix_mojibake(r.get("text") or ""),
                "likes": int(float(r.get("likes") or 0)),
                "reply_to": "",
                "created": r.get("created") or "",
            })
    return out


def read_xlsx(path):
    z = zipfile.ZipFile(path)
    shared = ["".join(t.text or "" for t in si.iter(NS + "t"))
              for si in ET.fromstring(z.read("xl/sharedStrings.xml")).findall(NS + "si")]
    rows = []
    for row in ET.fromstring(z.read("xl/worksheets/sheet1.xml")).iter(NS + "row"):
        cells = {}
        for c in row.findall(NS + "c"):
            col = re.match(r"[A-Z]+", c.get("r")).group()
            v = c.find(NS + "v")
            if c.get("t") == "s" and v is not None:
                cells[col] = shared[int(v.text)]
            elif v is not None:
                cells[col] = v.text
            else:
                cells[col] = ""
        rows.append(cells)
    out = []
    for r in rows[7:]:
        u = (r.get("C") or "").strip()
        if not u:
            continue
        dt = float(r.get("F") or 0)
        when = (datetime.fromtimestamp((dt - 25569) * 86400, tz=timezone.utc)
                .strftime("%d.%m.%Y %H:%M") if dt else "")
        out.append({"user": u, "text": fix_mojibake(r.get("H") or ""),
                    "likes": int(float(r.get("G") or 0)) if (r.get("G") or "").replace(".", "").isdigit() else 0,
                    "reply_to": "", "created": when})
    return out


def load(path):
    low = path.lower()
    if low.endswith(".csv"):
        return read_csv(path)
    if low.endswith(".xlsx"):
        return read_xlsx(path)
    return read_mine_json(path)


# ------------------------------------------------------------------ слияние
def merge(records):
    if os.path.exists(OUT):
        db = json.load(open(OUT, encoding="utf-8"))
    else:
        db = {"fighters": [], "no_side": [], "meta": {}}
    index = {f["user"].lower(): f for f in db["fighters"] + db.get("no_side", [])}

    added_people = added_comments = 0
    for r in records:
        u = r["user"].strip().lstrip("@")
        if not u or len(u) < 2:
            continue
        key = u.lower()
        side = classify(r["text"])
        ent = index.get(key)
        if ent is None:
            ent = {"user": u, "comments": [], "votes": [], "side": "NONE", "likes": 0,
                   "first_seen": r["created"] or ""}
            index[key] = ent
            added_people += 1
        seen = {c.lower().strip() for c in ent["comments"]}
        if r["text"] and r["text"].lower().strip() not in seen:
            ent["comments"].append(r["text"])
            added_comments += 1
        if side != "NONE":
            if side not in ent["votes"] or ent["votes"].count(side) == 0:
                ent["votes"].append(side)
        ent["likes"] = max(ent.get("likes", 0), r["likes"] or 0)

    every = list(index.values())
    for e in every:
        e["side"] = resolve(e["votes"])
        e.pop("sides", None)

    fighters = sorted([e for e in every if e["side"] in ("FOREST", "DESERT", "PEACE")],
                      key=lambda e: e["user"].lower())
    no_side = sorted([e for e in every if e["side"] == "NONE"], key=lambda e: e["user"].lower())

    db = {"fighters": fighters, "no_side": no_side,
          "meta": {"updated": datetime.now(timezone.utc).strftime("%d.%m.%Y %H:%M UTC"),
                   "comments": sum(len(e["comments"]) for e in every)}}
    json.dump(db, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    cnt = {k: sum(1 for e in fighters if e["side"] == k) for k in ("FOREST", "DESERT", "PEACE")}
    print(f"Новых аккаунтов: {added_people}, новых комментариев: {added_comments}")
    print(f"Всего бойцов: {len(fighters)}  |  Лес: {cnt['FOREST']}  Пустыня: {cnt['DESERT']}  "
          f"Мир/оба: {cnt['PEACE']}  |  без стороны: {len(no_side)}")
    if no_side:
        print("  без стороны (пока не в бою):", ", ".join(e["user"] for e in no_side[:12]),
              "…" if len(no_side) > 12 else "")
    print(f"→ {OUT}")
    return db


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(0)
    recs = load(sys.argv[1])
    print(f"Прочитано записей: {len(recs)} из {sys.argv[1]}")
    merge(recs)
