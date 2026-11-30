# -*- coding: utf-8 -*-
"""Вырезка спрайтов с фона по однородности заливки (region growing + заливка дыр)."""
import numpy as np
from PIL import Image
from scipy import ndimage as ndi


def cutout(path, box, tol=20, pad=2, fill_holes=True, keep_largest=True):
    im = Image.open(path).convert("RGB").crop(box)
    a = np.array(im).astype(np.int16)
    h, w, _ = a.shape
    bg = np.zeros((h, w), bool)
    seeds = []
    border = 3
    for x in range(0, w, 1):
        seeds += [(0, x), (h - 1, x)]
    for y in range(0, h, 1):
        seeds += [(y, 0), (y, w - 1)]
    bg |= _flood(a, seeds, tol)
    fg = ~bg
    if keep_largest:
        lbl, n = ndi.label(fg)
        if n > 1:
            sizes = ndi.sum(fg, lbl, range(1, n + 1))
            # сохраняем все компоненты, что больше 5% от крупнейшей (мелкие детали)
            big = sizes.max()
            keep = [i + 1 for i, s in enumerate(sizes) if s > big * 0.02]
            fg = np.isin(lbl, keep)
    if fill_holes:
        fg = ndi.binary_fill_holes(fg)
    fg = ndi.binary_closing(fg, np.ones((3, 3)))
    alpha = (fg * 255).astype(np.uint8)
    # сгладить край
    alpha = np.array(Image.fromarray(alpha).filter(ImageFilter.GaussianBlur(0.6)))
    out = np.dstack([np.array(im), alpha])
    img = Image.fromarray(out, "RGBA")
    bb = img.getbbox()
    return img.crop(bb) if bb else img


from PIL import ImageFilter  # noqa: E402


def _flood(a, seeds, tol):
    h, w, _ = a.shape
    out = np.zeros((h, w), bool)
    import collections
    dq = collections.deque()
    for (y, x) in seeds:
        if not out[y, x]:
            dq.append((y, x))
    while dq:
        y, x = dq.popleft()
        if y < 0 or x < 0 or y >= h or x >= w or out[y, x]:
            continue
        out[y, x] = True
        base = a[y, x]
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            ny, nx = y + dy, x + dx
            if 0 <= ny < h and 0 <= nx < w and not out[ny, nx]:
                if abs(int(a[ny, nx, 0]) - int(base[0])) + abs(int(a[ny, nx, 1]) - int(base[1])) + abs(int(a[ny, nx, 2]) - int(base[2])) < tol:
                    dq.append((ny, nx))
    return out
