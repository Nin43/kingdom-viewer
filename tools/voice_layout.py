# -*- coding: utf-8 -*-
"""Точная раскладка голоса по таймлайну (без дыр > 8 c)."""
import os
import subprocess
import tempfile
import sys

sys.path.insert(0, os.path.dirname(__file__))
import voice

FF = voice.FF

# клип: (файл, длительность с)
CLIPS = {
    "intro": ("audio/v01_intro.mp3", 6.14),
    "roll": ("audio/v02_roll.mp3", 19.61),
    "more": ("audio/v08_roll2.mp3", 7.2),
    "desert": ("audio/v09_roll3.mp3", 7.1),
    "battle": ("audio/v03_battle.mp3", 12.02),
    "push": ("audio/v10_battle2.mp3", 7.5),
    "retreat": ("audio/v04_retreat.mp3", 7.04),
    "call": ("audio/v05_call.mp3", 18.33),
    "lists": ("audio/v06_lists.mp3", 18.33),
    "outro": ("audio/v07_outro.mp3", 9.62),
}

# (начало блока, конец) и план: клип -> когда стартует
BLOCKS = [("royals", 0.0, 11.0), ("roll", 11.0, 106.8),
          ("battle", 106.8, 150.4), ("retreat", 150.4, 159.4),
          ("call", 159.4, 173.8), ("lists", 173.8, 196.1),
          ("outro", 196.1, 205.8)]


SEQ = {
    "royals": ["intro"],
    "roll": ["roll", "more", "desert", "more", "roll", "more", "desert"],
    "battle": ["battle", "push", "battle"],
    "retreat": ["retreat"],
    "call": ["push"],          # короткая реплика под блок призыва
    "lists": ["lists", "more", "desert"],
    "outro": ["outro"],
}


def plan():
    out = []
    for name, a, b in BLOCKS:
        t = a + 0.35
        for key in SEQ.get(name, []):
            f, d = CLIPS[key]
            # хвост блока можно чуть перекрыть следующей сценой
            if t + d > b + 6.0:
                break
            out.append((f, t))
            t += d + 1.2
    return out


def build():
    items = plan()
    total = BLOCKS[-1][2]
    voice.build_audio([f for f, _ in items], "out/voice_track.m4a",
                      [t for _, t in items], total)
    parts = ["out/v0_royals.mp4", "out/v1_roll.mp4", "out/v2_battle.mp4",
             "out/v3_retreat.mp4", "out/v4_call.mp4", "out/v5_lists.mp4",
             "out/v6_outro.mp4"]
    with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False,
                                     encoding="utf-8") as fh:
        for p in parts:
            fh.write(f"file '{os.path.abspath(p)}'\n")
        listing = fh.name
    subprocess.run([FF, "-y", "-hide_banner", "-loglevel", "error",
                    "-f", "concat", "-safe", "0", "-i", listing, "-c", "copy",
                    "out/series2_voice_only.mp4"], check=True)
    os.unlink(listing)
    voice.mux("out/series2_voice_only.mp4", "out/voice_track.m4a",
              "out/series2_voiced.mp4")
    r = subprocess.run([FF, "-hide_banner", "-i", "out/series2_voiced.mp4",
                        "-af", "silencedetect=noise=-45dB:d=3", "-f", "null", "-"],
                       capture_output=True, text=True)
    for l in r.stderr.split("\n"):
        if "silence_start" in l:
            print(l.split("]")[-1].strip())
    print("длительность", round(voice.dur("out/series2_voiced.mp4"), 1), "c")


if __name__ == "__main__":
    build()
