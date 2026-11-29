# -*- coding: utf-8 -*-
"""Финальный кадр серии: призыв подписаться."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import art
import scene

OUT = "out/outro"


def main():
    os.makedirs(OUT, exist_ok=True)
    c = scene.blank((246, 250, 236), (206, 226, 186))
    art.draw_text_center(c, "БИТВА КОРОЛЕВСТВ", 300, size=40, fill=(46, 34, 26), stroke=7)
    art.draw_text_center(c, "2 серия окончена", 380, size=30, fill=(176, 96, 30), stroke=6)
    art.draw_text_center(c, "подписывайся", 560, size=46, fill=(38, 104, 54), stroke=7)
    art.draw_text_center(c, "и пиши в комментариях:", 640, size=26, fill=(86, 96, 78), stroke=5)
    art.draw_text_center(c, "«пополнить ряды»", 700, size=34, fill=(46, 34, 26), stroke=6)
    art.draw_text_center(c, "осталось мало солдат", 770, size=26, fill=(168, 102, 26), stroke=5)
    art.draw_text_center(c, "в 3-й серии — новое сражение", 960, size=24,
                         fill=(96, 104, 88), stroke=4)
    scene.watermark(c)
    p = os.path.join(OUT, "o0000.png")
    c.convert("RGB").save(p)
    json.dump({"pages": [{"file": p, "dur": 5.0}]},
              open("out/outro.json", "w"), ensure_ascii=False)
    print("ok", p)


if __name__ == "__main__":
    main()
