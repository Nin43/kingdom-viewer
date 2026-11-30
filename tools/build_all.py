# -*- coding: utf-8 -*-
"""Полная сборка 2-й серии: перекличка, бой, отступление, призыв, итоги, финал."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import art
import callout as callout_mod
import field
import lists as lists_mod
import outro as outro_mod
import pipe
import retreat as retreat_mod
import rollcall as rollcall_mod
import scene

OUT = "out"


def seg_rollcall():
    """перекличка: страницы рисуем и сразу пишем в пайп"""
    r = scene.load()
    forest = [f for f in r["fighters"] if f["side"] == "FOREST"]
    desert = [f for f in r["fighters"] if f["side"] == "DESERT"]
    p = pipe.Pipe(f"{OUT}/seg1_rollcall.mp4")
    # титр
    card = rollcall_mod.card([("БИТВА КОРОЛЕВСТВ", 46, (46, 34, 26)),
                              ("2 серия", 34, (176, 96, 30))],
                             sub="перекличка подписчиков",
                             big="потом — бой и отступление")
    for _ in range(int(3.4 * 30)):
        p.write(card)
    for side, people in (("FOREST", forest), ("DESERT", desert)):
        title = "ЛЕС" if side == "FOREST" else "ПУСТЫНЯ"
        col = rollcall_mod.F_COL if side == "FOREST" else rollcall_mod.D_COL
        armed = sum(1 for f in people if f["armed"])
        card = rollcall_mod.card(
            [(title, 60, col)],
            sub=f"{len(people)} солдат · с оружием {armed} · без оружия {len(people)-armed}")
        for _ in range(int(2.6 * 30)):
            p.write(card)
        for i in range(0, len(people), rollcall_mod.PER_PAGE):
            chunk = people[i:i + rollcall_mod.PER_PAGE]
            page = rollcall_mod.draw_page(chunk, side, i + 1, len(people))
            for _ in range(int(2.7 * 30)):
                p.write(page)
        print("перекличка:", title, len(people), flush=True)
    card = rollcall_mod.card([("ПЕРЕКЛИЧКА", 44, (46, 34, 26)),
                              ("окончена", 44, (46, 34, 26))],
                             sub=f"всего {r['total']} подписчиков на поле",
                             big="дальше — сражение")
    for _ in range(int(3.4 * 30)):
        p.write(card)
    return p.close()


def seg_slides(pages, dst, key="pages"):
    """слайды с длительностями -> видео"""
    p = pipe.Pipe(dst)
    for pg in pages:
        img = __import__("PIL.Image", fromlist=["Image"]).open(pg["file"]).convert("RGB")
        for _ in range(int(pg["dur"] * 30)):
            p.write(img)
    return p.close()


def main():
    os.makedirs(OUT, exist_ok=True)
    parts = []
    import royals_scene
    royals_scene.main()
    parts.append(seg_slides(json.load(open("out/royals.json", encoding="utf-8"))["pages"],
                            f"{OUT}/seg0_royals.mp4"))
    print("0/5 король и королева ok", flush=True)
    parts.append(seg_rollcall())
    print("1/5 перекличка ok", flush=True)
    # бой
    import battle_ep
    battle_ep.FPS = 30
    battle_ep.render_pipe(f"{OUT}/seg2_battle.mp4")
    parts.append(f"{OUT}/seg2_battle.mp4")
    print("2/5 бой ok", flush=True)
    # отступление
    retreat_mod.render_pipe(f"{OUT}/seg3_retreat.mp4")
    parts.append(f"{OUT}/seg3_retreat.mp4")
    print("3/5 отступление ok", flush=True)
    # призыв + итоги + финал
    callout_mod.main()
    lists_mod.main()
    outro_mod.main()
    for man, name in (("out/callout.json", "seg4_callout"),
                      ("out/lists.json", "seg5_lists"),
                      ("out/outro.json", "seg6_outro")):
        pages = json.load(open(man, encoding="utf-8"))["pages"]
        seg_slides(pages, f"{OUT}/{name}.mp4")
        parts.append(f"{OUT}/{name}.mp4")
    print("4/5 призыв и списки ok", flush=True)
    import final
    final.speed(parts, f"{OUT}/series2_fast.mp4", factor=3.0)
    print("5/5 готово", flush=True)


if __name__ == "__main__":
    main()
