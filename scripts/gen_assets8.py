#!/usr/bin/env python3
"""gen_assets8.py — pre-render all chibi sprites + backgrounds to work/assets8/."""
import json
import os
import sys

sys.path.insert(0, "scripts")
from chibi8 import render_sprite, POSE_CANVAS

OUT = "work/assets8"
os.makedirs(OUT, exist_ok=True)

SPRITES = [
    ("nin", "bust", "neutral"), ("nin", "bust", "smile"), ("nin", "bust", "shock"), ("nin", "bust", "love"),
    ("nin", "closeup", "neutral"), ("nin", "closeup", "smile"), ("nin", "closeup", "shock"), ("nin", "closeup", "love"),
    ("nin", "stand", "smile"), ("nin", "stand", "neutral"),
    ("lika", "bust", "neutral"), ("lika", "bust", "blush"), ("lika", "bust", "sad"),
    ("lika", "closeup", "neutral"), ("lika", "closeup", "angry"), ("lika", "closeup", "blush"),
    ("lika", "closeup", "sad"), ("lika", "closeup", "happy"), ("lika", "closeup", "shock"),
    ("lika", "stand", "neutral"), ("lika", "stand", "angry"),
    ("orange", "closeup", "smile"), ("orange", "closeup", "shock"), ("orange", "closeup", "sad"),
    ("orange", "stand", "smile"), ("orange", "wave", "smile"),
    ("silver", "closeup", "smug"), ("silver", "closeup", "smile"), ("silver", "closeup", "love"),
    ("silver", "bust", "smug"), ("silver", "stand", "smile"),
]

meta = {}
for ch, pose, ex in SPRITES:
    name = f"{ch}_{pose}_{ex}"
    im, m = render_sprite(ch, pose, ex)
    im.save(f"{OUT}/spr_{name}.png")
    meta[name] = m
    print("sprite", name)

json.dump(meta, open(f"{OUT}/meta.json", "w"), indent=1)

import bg8
bg8.bg_hall(f"{OUT}/bg_hall.jpg")
bg8.bg_pink(f"{OUT}/bg_pink.jpg")
bg8.bg_cinema(f"{OUT}/bg_cinema.jpg")
bg8.bg_night_clock(f"{OUT}/bg_night_clock.jpg")
bg8.bg_night_city(f"{OUT}/bg_night_city.jpg")
bg8.bg_endcard(f"{OUT}/bg_endcard.jpg")
print("bgs done")
