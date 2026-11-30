# -*- coding: utf-8 -*-
"""Собираем озвученную версию: блоки под голос + дорожка голоса."""
import json
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(__file__))
import pipe
import voice

FF = voice.FF
FPS = 30
A = "audio"


def seg_from_manifest(man, dst, key="pages", speed=None, min_first=None,
                      min_last=None, tail_hold=0.6):
    """слайды из манифеста -> видео; при speed — ускоряем"""
    m = json.load(open(man, encoding="utf-8"))
    pages = [dict(p) for p in m[key]]
    if min_first:
        pages[0]["dur"] = max(pages[0]["dur"], min_first)
    if min_last:
        pages[-1]["dur"] = max(pages[-1]["dur"], min_last)
    pages[-1]["dur"] += tail_hold
    p = pipe.Pipe(dst, fps=FPS)
    for pg in pages:
        img = __import__("PIL.Image", fromlist=["Image"]).open(pg["file"]).convert("RGB")
        n = int(pg["dur"] * FPS * (1 if not speed else 1))
        for _ in range(n):
            p.write(img)
    p.close()
    if speed:
        tmp = dst.replace(".mp4", "_t.mp4")
        subprocess.run([FF, "-y", "-hide_banner", "-loglevel", "error", "-i", dst,
                        "-vf", f"setpts=PTS/{speed},fps={FPS}", "-an",
                        "-c:v", "libx264", "-preset", "veryfast", "-crf", "21",
                        tmp], check=True)
        os.replace(tmp, dst)
    return dst


def main():
    # --- видео под голос
    # 1) короли: голос 6.1 c, три кадра -> даём по 2.4 c
    seg_from_manifest("out/royals.json", "out/v0_royals.mp4", min_first=2.2,
                      min_last=2.2, tail_hold=0.2)
    # 2) перекличка: ускоренная x3 + держим первый кадр под вступление
    seg_roll = "out/seg1_rollcall.mp4"
    if not os.path.exists("out/v1_roll.mp4"):
        subprocess.run([FF, "-y", "-hide_banner", "-loglevel", "error", "-i", seg_roll,
                        "-vf", f"setpts=PTS/3,fps={FPS}", "-an", "-c:v", "libx264",
                        "-preset", "veryfast", "-crf", "21", "out/v1_roll.mp4"], check=True)
    # 3) бой x3
    if not os.path.exists("out/v2_battle.mp4"):
        subprocess.run([FF, "-y", "-hide_banner", "-loglevel", "error", "-i",
                        "out/seg2_battle.mp4", "-vf", f"setpts=PTS/3,fps={FPS}", "-an",
                        "-c:v", "libx264", "-preset", "veryfast", "-crf", "21",
                        "out/v2_battle.mp4"], check=True)
    # 4) отступление x3, но голос 7 c — замедляем до 7 c
    dur_ret = voice.dur("out/seg3_retreat.mp4")
    speed = dur_ret / 9.0        # в 9 секунд под голос (растягиваем)
    subprocess.run([FF, "-y", "-hide_banner", "-loglevel", "error", "-i",
                    "out/seg3_retreat.mp4", "-vf",
                    f"setpts=PTS/{speed},fps={FPS}", "-an", "-c:v", "libx264",
                    "-preset", "veryfast", "-crf", "21", "out/v3_retreat.mp4"], check=True)
    # 5) призыв: голос 18.3 c
    seg_from_manifest("out/callout.json", "out/v4_call.mp4", min_first=2.4,
                      min_last=6.0)
    # 6) списки: голос 18.3 c — ускоряем x3.6
    if not os.path.exists("out/v5_lists.mp4"):
        subprocess.run([FF, "-y", "-hide_banner", "-loglevel", "error", "-i",
                        "out/seg5_lists.mp4", "-vf", f"setpts=PTS/3.6,fps={FPS}", "-an",
                        "-c:v", "libx264", "-preset", "veryfast", "-crf", "21",
                        "out/v5_lists.mp4"], check=True)
    # 7) финал: голос 9.6 c
    seg_from_manifest("out/outro.json", "out/v6_outro.mp4", min_first=9.4,
                      tail_hold=0.3)

    parts = ["out/v0_royals.mp4", "out/v1_roll.mp4", "out/v2_battle.mp4",
             "out/v3_retreat.mp4", "out/v4_call.mp4", "out/v5_lists.mp4",
             "out/v6_outro.mp4"]
    lens = [voice.dur(p) for p in parts]
    print("длительности:", [round(x, 2) for x in lens], "сумма", round(sum(lens), 2))

    # --- голос по расписанию
    starts, acc = [], 0.0
    lead = [0.35, 1.1, 0.5, 0.4, 0.3, 0.6, 0.2]
    for L, ld in zip(lens, lead):
        starts.append(acc + ld)
        acc += L
    total = sum(lens)
    audio = [f"{A}/v01_intro.mp3", f"{A}/v02_roll.mp3", f"{A}/v03_battle.mp3",
             f"{A}/v04_retreat.mp3", f"{A}/v05_call.mp3", f"{A}/v06_lists.mp3",
             f"{A}/v07_outro.mp3"]
    voice.build_audio(audio, "out/voice_track.m4a", starts, total)

    # --- склейка видео
    import tempfile
    with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False,
                                     encoding="utf-8") as fh:
        for p in parts:
            fh.write(f"file '{os.path.abspath(p)}'\n")
        listing = fh.name
    subprocess.run([FF, "-y", "-hide_banner", "-loglevel", "error",
                    "-f", "concat", "-safe", "0", "-i", listing,
                    "-c", "copy", "out/series2_voice_only.mp4"], check=True)
    os.unlink(listing)
    voice.mux("out/series2_voice_only.mp4", "out/voice_track.m4a",
              "out/series2_voiced.mp4")
    print("итог:", round(voice.dur("out/series2_voiced.mp4"), 2), "c")


if __name__ == "__main__":
    main()
