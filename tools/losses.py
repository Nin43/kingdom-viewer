# -*- coding: utf-8 -*-
"""Потери 2-й серии: кто пал, кто остался в строю.

Пустыня теряет больше половины (284 из 567) и отступает; лес теряет 126 из 639.
"""
import json
import random
import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

FALLEN_F = 126
FALLEN_D = 284


def build(roster=None):
    r = roster or json.load(open("data/roster.json", encoding="utf-8"))
    forest = [f["user"] for f in r["fighters"] if f["side"] == "FOREST"]
    desert = [f["user"] for f in r["fighters"] if f["side"] == "DESERT"]
    rf, rd = random.Random("fallen-forest"), random.Random("fallen-desert")
    fallen = set(rf.sample(forest, FALLEN_F)) | set(rd.sample(desert, FALLEN_D))
    return {
        "fallen": sorted(fallen),
        "forest_total": len(forest), "desert_total": len(desert),
        "forest_lost": FALLEN_F, "desert_lost": FALLEN_D,
        "forest_left": len(forest) - FALLEN_F,
        "desert_left": len(desert) - FALLEN_D,
    }


def main():
    d = build()
    json.dump(d, open("data/losses.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print("павших", len(d["fallen"]),
          "| лес", d["forest_total"], "→", d["forest_left"],
          f"(−{d['forest_lost']})",
          "| пустыня", d["desert_total"], "→", d["desert_left"],
          f"(−{d['desert_lost']})")
    print("доля потерь пустыни %.1f%%" %
          (100 * d["desert_lost"] / d["desert_total"]))


if __name__ == "__main__":
    main()
