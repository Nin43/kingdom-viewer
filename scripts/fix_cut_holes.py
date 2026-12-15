#!/usr/bin/env python3
"""Repair sprite cutouts made with the global white-threshold rule.

The cut made EVERY pure-white pixel transparent, including interior whites
(eye sclera, highlights, teeth, white clothes). When composited on colored
backgrounds those regions show through as hollow holes.

All transparent pixels retain their original white RGB, so the fix is exact:
restore alpha=255 for transparent pixels NOT connected to the image border
(interior holes); keep border-connected transparent regions as background.
"""
import sys
from collections import deque
from pathlib import Path

import numpy as np
from PIL import Image


def repair(path):
    im = Image.open(path).convert("RGBA")
    a = np.array(im)
    h, w = a.shape[:2]
    hole = a[..., 3] == 0
    if not hole.any():
        return 0, 0
    outside = np.zeros_like(hole)
    dq = deque()
    for x in range(w):
        for y in (0, h - 1):
            if hole[y, x] and not outside[y, x]:
                outside[y, x] = True
                dq.append((y, x))
    for y in range(h):
        for x in (0, w - 1):
            if hole[y, x] and not outside[y, x]:
                outside[y, x] = True
                dq.append((y, x))
    while dq:
        y, x = dq.popleft()
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            ny, nx = y + dy, x + dx
            if 0 <= ny < h and 0 <= nx < w and hole[ny, nx] and not outside[ny, nx]:
                outside[ny, nx] = True
                dq.append((ny, nx))
    fill = hole & ~outside
    a[..., 3][fill] = 255
    # filled pixels keep their original RGB (white for sclera etc.)
    Image.fromarray(a).save(path)
    return int(fill.sum()), int(hole.sum())


def main():
    targets = sorted(Path("work/assets6/cut").glob("*.png"))
    chip = Path("work/assets6/chip.png")
    if chip.exists():
        targets.append(chip)
    for p in targets:
        filled, holes = repair(p)
        print(f"{p}: restored {filled} interior px (of {holes} transparent)")
    print("done")


if __name__ == "__main__":
    main()
