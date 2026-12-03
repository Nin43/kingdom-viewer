#!/usr/bin/env python3
"""«NIN и носовой цикл»: flat-vector science explainer drawn in code.

Reference grammar: bright teal stage, a cartoon scientist, diagram panels with
thick outlines, a chapter chip in the corner, a caption strip at the bottom and
a comment CTA at the end. Everything is geometry; there are no image assets.
"""
from __future__ import annotations

import argparse
import json
import math
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import imageio_ffmpeg
import numpy as np
from PIL import Image, ImageDraw

from nin_lib.draw import (W, H, FPS, SS, RW, RH, S, box, font, draw_text, clamp, smooth,
                          ease_out, ease_in_out, lerp, keyframes, blend,
                          INK, TEAL, TEAL_LIGHT, TEAL_DARK, ORANGE, ORANGE_DARK, SKIN, SKIN_DARK,
                          PINK, PINK_DARK, YELLOW, PURPLE, PURPLE_DARK, WHITE, MINT, BLUE)
from nin_lib.rig import Toon, walk_pose, BASE

ROOT = Path(__file__).resolve().parent
CREAM = (248, 240, 226)
NAVY = (46, 34, 74)
NAVY_DARK = (32, 23, 52)
INK_SOFT = (92, 74, 62)
AIR = (44, 34, 58)
FLESH = (247, 218, 198)


def box2(x0, y0, x1, y1):
    return box((x0, y0, x1, y1))


def pts(values):
    return [(S(x), S(y)) for x, y in values]


def with_alpha(base, draw_fn):
    """Draw semi-transparent art correctly: PIL's RGBA draw replaces pixels."""
    layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
    draw_fn(ImageDraw.Draw(layer, "RGBA"))
    base.alpha_composite(layer)


def arrow_head(d, x, y, ang, size, color, width):
    for k in (-0.55, 0.55):
        d.line([(S(x), S(y)), (S(x - math.cos(ang + k) * size), S(y - math.sin(ang + k) * size))],
               fill=color, width=S(width), joint="curve")


def arrow(base, x0, y0, x1, y1, color=WHITE, width=5, head=16):
    d = ImageDraw.Draw(base, "RGBA")
    d.line([(S(x0), S(y0)), (S(x1), S(y1))], fill=color, width=S(width))
    arrow_head(d, x1, y1, math.atan2(y1 - y0, x1 - x0), head, color, width)


class ScienceFilm:
    def __init__(self):
        self.timeline = json.loads((ROOT / "timeline.json").read_text())
        self.scenes = self.timeline["scenes"]
        self.phrases = self.timeline["phrases"]
        self.total = self.timeline["total_frames"]
        self.big = Toon(S(660))
        self.mid = Toon(S(500))
        self.small = Toon(S(360))
        self.backgrounds = [self._background(i) for i in range(len(self.scenes))]

    # ------------------------------------------------------------------ sets
    KINDS = ["room", "board", "board", "history", "night", "split", "lab", "brain", "room", "cta"]

    def _background(self, index):
        base = Image.new("RGBA", (RW, RH), (*TEAL, 255))
        d = ImageDraw.Draw(base)
        getattr(self, f"_bg_{self.KINDS[index]}")(base, d)
        return base

    def _tiles(self, d, color_a, color_b, step=64):
        for row in range(0, int(H / step) + 1):
            for col in range(0, int(W / step) + 1):
                shade = color_a if (row + col) % 2 == 0 else color_b
                d.rectangle(box2(col * step, row * step, col * step + step, row * step + step),
                            fill=shade)

    def _floor(self, d, y=1006, color=(74, 158, 156), line=None):
        d.rectangle(box2(0, y, W, H), fill=color)
        d.line([(0, S(y)), (RW, S(y))], fill=line or (60, 138, 138), width=S(3))

    def _bg_room(self, base, d):
        self._tiles(d, (108, 198, 192), (99, 189, 185))
        # Wall chart: the cycle drawn as two mirrored waves.
        d.rounded_rectangle(box2(60, 168, 300, 344), radius=S(10), fill=(238, 246, 242),
                            outline=INK, width=S(5))
        wave_l, wave_r = [], []
        for k in range(25):
            x = 76 + k * 8.6
            wave_l.append((x, 256 + math.sin(k / 24 * 2 * math.pi) * 34))
            wave_r.append((x, 256 - math.sin(k / 24 * 2 * math.pi) * 34))
        d.line(pts(wave_l), fill=ORANGE, width=S(4))
        d.line(pts(wave_r), fill=(96, 150, 220), width=S(4))
        d.line([(S(76), S(256)), (S(284), S(256))], fill=(180, 200, 196), width=S(2))
        self._floor(d)

    def _bg_board(self, base, d):
        self._tiles(d, (108, 198, 192), (99, 189, 185))
        self._floor(d, 1024, (82, 166, 164))

    def _bg_night(self, base, d):
        base.paste(Image.new("RGBA", (RW, RH), (*PURPLE, 255)), (0, 0))
        d = ImageDraw.Draw(base)
        def _stars(dd):
            for k in range(18):
                x = (k * 173) % W
                y = (k * 231) % 380
                r = 2 + (k % 3)
                dd.ellipse(box2(x - r, y - r, x + r, y + r), fill=(214, 200, 250, 95))

        with_alpha(base, _stars)
        d.rectangle(box2(0, 1006, W, H), fill=NAVY_DARK)

    def _bg_history(self, base, d):
        base.paste(Image.new("RGBA", (RW, RH), (228, 210, 174, 255)), (0, 0))
        d = ImageDraw.Draw(base)
        def _bands(dd):
            for k in range(11):
                y = 60 + k * 92
                dd.line(pts([(0, y), (W, y + 14)]), fill=(208, 186, 146, 130), width=S(2))

        with_alpha(base, _bands)
        d.rectangle(box2(0, 1006, W, H), fill=(204, 184, 146))
        d.line([(0, S(1006)), (RW, S(1006))], fill=(172, 150, 112), width=S(3))

    def _bg_split(self, base, d):
        d.rectangle(box2(0, 0, W // 2, H), fill=(126, 206, 198))
        d.rectangle(box2(W // 2, 0, W, H), fill=(92, 172, 188))
        d.rectangle(box2(0, 1006, W, H), fill=(72, 146, 158))
        d.line([(S(W // 2), 0), (S(W // 2), S(1006))], fill=INK, width=S(5))

    def _bg_lab(self, base, d):
        self._tiles(d, (208, 238, 234), (199, 230, 227))
        d.rectangle(box2(0, 960, W, H), fill=(236, 246, 244))
        d.line([(0, S(960)), (RW, S(960))], fill=(176, 206, 202), width=S(4))

    def _bg_brain(self, base, d):
        base.paste(Image.new("RGBA", (RW, RH), (38, 50, 94, 255)), (0, 0))
        d = ImageDraw.Draw(base)
        def _stars(dd):
            for k in range(22):
                x, y = (k * 97) % W, (k * 157) % 420
                dd.ellipse(box2(x - 2, y - 2, x + 2, y + 2), fill=(160, 188, 246, 95))

        with_alpha(base, _stars)

    def _bg_cta(self, base, d):
        d.rectangle(box2(0, 0, W // 2, H), fill=(228, 94, 58))
        d.rectangle(box2(W // 2, 0, W, H), fill=(92, 176, 190))
        def _lines(dd):
            for k in range(9):
                y = 190 + k * 110
                dd.line(pts([(16, y), (326, y - 10)]), fill=(255, 255, 255, 26), width=S(3))
                dd.line(pts([(394, y), (704, y - 10)]), fill=(255, 255, 255, 26), width=S(3))

        with_alpha(base, _lines)

    # ------------------------------------------------------------------ panels
    def _card(self, base, x0, y0, x1, y1, fill=CREAM, radius=22, outline=INK, width=6,
              shadow=True):
        d = ImageDraw.Draw(base, "RGBA")
        if shadow:
            d.rounded_rectangle(box2(x0 + 6, y0 + 10, x1 + 6, y1 + 10), radius=S(radius),
                                fill=(28, 30, 40, 70))
        d.rounded_rectangle(box2(x0, y0, x1, y1), radius=S(radius), fill=fill,
                            outline=outline, width=S(width))

    def _pill(self, base, cx, cy, text, size=20, fill=INK, fg=CREAM, padx=26, pady=13):
        d = ImageDraw.Draw(base)
        tw = font(size).getlength(text) / SS
        d.rounded_rectangle([S(cx) - S(tw / 2 + padx / 2), S(cy) - S(size * 0.5 + pady),
                             S(cx) + S(tw / 2 + padx / 2), S(cy) + S(size * 0.5 + pady)],
                            radius=S(size), fill=fill)
        draw_text(base, (cx, cy), text, size, fg, anchor="mm", stroke=0)

    # ------------------------------------------------------------------ the nose
    def _shield(self, cx, cy, w, h, t):
        """Half-width of the nose silhouette at parameter t in [-0.5, 0.5]."""
        tt = t + 0.5
        if tt < 0.35:
            f = 0.20 + 0.42 * (tt / 0.35) ** 0.85
        elif tt < 0.72:
            f = 0.62 + 0.38 * math.sin((tt - 0.35) / 0.37 * math.pi / 2)
        else:
            f = 1.0 - 0.28 * ((tt - 0.72) / 0.28) ** 1.5
        return w * f

    def _nose_cutaway(self, base, cx, cy, w, h, left=0.55, right=0.55, line=INK,
                      arrows=True, phase=0.0, arrow_color=None, flesh=FLESH, air=AIR,
                      septum=(240, 220, 202)):
        """Front-on cutaway: two air passages, a septum and swelling tissue.

        ``left`` / ``right`` say how open each passage is: 0 = tissue has closed
        it down, 1 = wide open.
        """
        d = ImageDraw.Draw(base, "RGBA")
        n = 44
        left_pts, right_pts = [], []
        for i in range(n + 1):
            t = -0.5 + i / n
            half = self._shield(cx, cy, w, h, t)
            y = cy + t * h
            left_pts.append((cx - half, y))
            right_pts.append((cx + half, y))
        outline = left_pts + right_pts[::-1]
        d.polygon(pts(outline), fill=flesh)
        d.line(pts(outline + [outline[0]]), fill=line, width=S(7), joint="curve")

        # Air passages.
        t0, t1 = -0.315, 0.415
        for side, openness in ((-1, left), (1, right)):
            inner, outer = [], []
            for i in range(n + 1):
                t = t0 + i / n * (t1 - t0)
                half = self._shield(cx, cy, w, h, t)
                y = cy + t * h
                outer.append((cx + side * (half - w * 0.075), y))
                inner.append((cx + side * w * 0.062, y))
            # Taper the channel towards the nostril.
            tapered = []
            for i, (ox, oy) in enumerate(outer):
                t = t0 + i / n * (t1 - t0)
                k = 1.0 - 0.42 * smooth(clamp((t - 0.22) / 0.20))
                ix = cx + side * w * 0.062
                tapered.append((ix + (ox - ix) * k, oy))
            outer = tapered
            # Rounded bottom cap so each channel ends in a nostril.
            cap_r = abs(outer[-1][0] - inner[-1][0]) / 2
            cap_cx = (outer[-1][0] + inner[-1][0]) / 2
            cap_cy = cy + t1 * h
            cap = []
            for k in range(1, 10):
                ang = math.pi * k / 10
                cap.append((cap_cx + math.cos(ang) * cap_r * side, cap_cy + math.sin(ang) * cap_r))
            d.polygon(pts(outer + cap + inner[::-1]), fill=air)

            # Swollen erectile tissue hugging the outer wall.
            swell = clamp(1.0 - openness)
            if swell > 0.02:
                wall_a, wall_b = [], []
                for i in range(n + 1):
                    t = t0 + i / n * (t1 - t0)
                    half = self._shield(cx, cy, w, h, t)
                    y = cy + t * h
                    ox = cx + side * (half - w * 0.085)
                    k = 1.0 - 0.42 * smooth(clamp((t - 0.22) / 0.20))
                    ox = cx + side * w * 0.062 + (ox - (cx + side * w * 0.062)) * k
                    ix = cx + side * w * 0.068
                    room = abs(ox - ix)
                    bump = 0.80 + 0.20 * math.sin(t * 9.0 + 1.1)
                    wall_a.append((ox, y))
                    wall_b.append((ox - side * room * 0.94 * swell * bump, y))
                d.polygon(pts(wall_a + wall_b[::-1]), fill=PINK)
                d.line(pts(wall_a), fill=line, width=S(4), joint="curve")
                d.line(pts(wall_b), fill=PINK_DARK, width=S(5), joint="curve")
            # Nostril rim.
            d.arc([S(cap_cx - cap_r) - S(2), S(cap_cy - cap_r) - S(2),
                   S(cap_cx + cap_r) + S(2), S(cap_cy + cap_r) + S(2)],
                  0 if side > 0 else 180, 180 if side > 0 else 360, fill=line, width=S(4))
            if arrows:
                ac = arrow_color or (250, 246, 238)
                for k in range(3):
                    q = (phase * 0.75 + k / 3.0) % 1.0
                    t = t1 - q * (t1 - t0) * 0.92
                    half = self._shield(cx, cy, w, h, t)
                    ox = cx + side * (half - w * 0.09)
                    ix = cx + side * w * 0.07
                    ax = (ox + ix) / 2
                    y = cy + t * h
                    alpha = int(240 * math.sin(math.pi * q) * (0.15 + 0.85 * openness))
                    if alpha > 12:
                        col = (*ac[:3], alpha)

                        def _chev(dd, ax=ax, y=y, col=col):
                            dd.line([(S(ax), S(y + 12)), (S(ax), S(y - 12))], fill=col, width=S(4))
                            arrow_head(dd, ax, y - 14, -math.pi / 2, 10, col, 4)

                        with_alpha(base, _chev)

        # Septum between the passages.
        d.rounded_rectangle([S(cx - w * 0.062), S(cy + t0 * h + h * 0.02),
                             S(cx + w * 0.062), S(cy + t1 * h + h * 0.02)],
                            radius=S(w * 0.05), fill=septum, outline=line,
                            width=S(4))

    def _nose_card(self, base, cx, cy, w, h, left, right, labels=("ЛЕВАЯ", "ПРАВАЯ"),
                   label_col=None, card=True, phase=0.0, arrows=True, label_size=18,
                   line=INK, fill=NAVY, card_outline=None, pad=1.16, dark=True, pop=1.0):
        if pop < 0.999:
            layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
            self._nose_card(layer, cx, cy, w, h, left, right, labels=labels,
                            label_col=label_col, card=card, phase=phase, arrows=arrows,
                            label_size=label_size, line=line, fill=fill,
                            card_outline=card_outline, pad=pad, dark=dark)
            k = 0.86 + 0.14 * pop
            x0, y0 = S(cx - w * pad) - S(14), S(cy - h * 0.62) - S(14)
            x1, y1 = S(cx + w * pad) + S(14), S(cy + h * 0.86) + S(14)
            region = layer.crop((x0, y0, x1, y1))
            region = region.resize((max(1, round(region.width * k)),
                                    max(1, round(region.height * k))), Image.LANCZOS)
            region.putalpha(region.getchannel("A").point(lambda v: int(v * pop)))
            base.alpha_composite(region, ((x0 + x1 - region.width) // 2,
                                          (y0 + y1 - region.height) // 2))
            return
        if card:
            self._card(base, cx - w * pad, cy - h * 0.62, cx + w * pad, cy + h * 0.86, fill=fill,
                       outline=card_outline or INK)
        flesh = (243, 206, 184) if dark else FLESH
        air = (30, 22, 40) if dark else AIR
        self._nose_cutaway(base, cx, cy, w, h, left, right, line=line, arrows=arrows,
                           phase=phase, flesh=flesh, air=air,
                           septum=(247, 236, 219) if dark else (240, 220, 202))
        if label_col is None:
            label_col = (238, 232, 220) if dark else INK
        if labels:
            for side, text in ((-1, labels[0]), (1, labels[1])):
                draw_text(base, (cx + side * w * 0.52, cy + h * 0.70), text, label_size,
                          label_col, anchor="mm", stroke=0)

    # ------------------------------------------------------------------ props
    def _can(self, base, cx, cy, height, tilt=0.0, glow=True):
        h = S(height)
        w = h * 0.44
        layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        x, y = S(cx), S(cy)
        d.rounded_rectangle([x - w / 2, y - h / 2, x + w / 2, y + h / 2], radius=w * 0.16,
                            fill=(178, 216, 76), outline=INK, width=S(6))
        # Metal top and bottom rims.
        d.ellipse([x - w / 2, y - h / 2 - h * 0.035, x + w / 2, y - h / 2 + h * 0.045],
                  fill=(206, 212, 214), outline=INK, width=S(5))
        d.ellipse([x - w * 0.20, y - h / 2 + h * 0.004, x + w * 0.20, y - h / 2 + h * 0.020],
                  fill=(150, 158, 162), outline=INK, width=S(3))
        d.rectangle([x - w / 2 + S(3), y - h * 0.20, x + w / 2 - S(3), y + h * 0.16],
                    fill=(26, 30, 34))
        draw_text(layer, (cx, cy - height * 0.075), "NIN", max(12, round(height * 0.185)),
                  (200, 230, 96), anchor="mm", stroke=0)
        if height >= 205:
            bx, by, bw = x, y + h * 0.048, w * 0.26
            d.polygon([(bx + bw * 0.28, by - h * 0.048), (bx - bw * 0.42, by + h * 0.008),
                       (bx - bw * 0.02, by + h * 0.004), (bx - bw * 0.32, by + h * 0.054),
                       (bx + bw * 0.50, by - h * 0.010), (bx + bw * 0.04, by - h * 0.006)],
                      fill=(200, 230, 96))
        d.ellipse([x - w / 2, y + h / 2 - h * 0.035, x + w / 2, y + h / 2 + h * 0.030],
                  fill=(206, 212, 214), outline=INK, width=S(5))
        if glow:
            with_alpha(layer, lambda dd: dd.ellipse(
                [x - w * 0.09, y - h * 0.34, x - w * 0.04, y - h * 0.08],
                fill=(255, 255, 255, 34)))
        if tilt:
            layer = layer.rotate(tilt, resample=Image.BICUBIC, center=(x, y))
        base.alpha_composite(layer)

    def _smell_waves(self, base, cx, cy, radius, t, color=(250, 246, 238), count=4, span=42):
        def _waves(d):
            for k in range(count):
                q = (t * 0.55 + k / count) % 1.0
                r = S(radius * 0.25) + S(span) * q
                a = int(225 * (1 - q) ** 1.2)
                d.arc([S(cx) - r, S(cy) - r * 0.55 - S(span) * q, S(cx) + r,
                       S(cy) + r * 0.55 - S(span) * q],
                      200, 340, fill=(*color[:3], a), width=S(5))

        with_alpha(base, _waves)

    def _person_icon(self, base, cx, cy, scale=1.0, filled=True, color=INK, faded=False):
        s = S(40 * scale)
        x, y = S(cx), S(cy)
        alpha = 90 if faded else 255

        def _icon(d):
            fill = (*color[:3], alpha) if filled else None
            edge = (*color[:3], alpha) if not filled else INK
            d.ellipse([x - s * 0.16, y - s * 0.46, x + s * 0.16, y - s * 0.14],
                      fill=fill, outline=edge, width=S(3))
            d.rounded_rectangle([x - s * 0.21, y - s * 0.12, x + s * 0.21, y + s * 0.30],
                                radius=s * 0.10, fill=fill, outline=edge, width=S(3))

        with_alpha(base, _icon)

    def _clock_card(self, base, cx, cy, r, t):
        self._card(base, cx - r * 1.30, cy - r * 1.30, cx + r * 1.30, cy + r * 1.44)
        d = ImageDraw.Draw(base)
        # Twelve two-hour blocks around the dial, alternating nostrils.
        gap = 2.4
        for k in range(12):
            a0 = k * 30 - 90 + gap / 2
            a1 = (k + 1) * 30 - 90 - gap / 2
            col = (238, 96, 44) if k % 2 else (86, 146, 218)
            ring = []
            steps = 6
            for i in range(steps + 1):
                a = math.radians(a0 + (a1 - a0) * i / steps)
                ring.append((S(cx) + math.cos(a) * S(r), S(cy) + math.sin(a) * S(r)))
            for i in range(steps + 1):
                a = math.radians(a1 - (a1 - a0) * i / steps)
                ring.append((S(cx) + math.cos(a) * S(r * 0.62), S(cy) + math.sin(a) * S(r * 0.62)))
            d.polygon(ring, fill=col, outline=INK, width=S(3))
        d.ellipse([S(cx - r * 0.54), S(cy - r * 0.54), S(cx + r * 0.54), S(cy + r * 0.54)],
                  fill=CREAM, outline=INK, width=S(5))
        hand = math.radians((t * 26) % 360 - 90)
        d.line([(S(cx), S(cy)), (S(cx + math.cos(hand) * r * 0.46),
                                 S(cy + math.sin(hand) * r * 0.46))],
               fill=INK, width=S(12))
        d.ellipse([S(cx - 13), S(cy - 13), S(cx + 13), S(cy + 13)], fill=ORANGE, outline=INK,
                  width=S(4))
        draw_text(base, (cx, cy + r * 0.24), "2 ч", 32, INK, anchor="mm")
        # Legend.
        for k, (col, label) in enumerate((((238, 96, 44), "ЛЕВАЯ"), ((86, 146, 218), "ПРАВАЯ"))):
            x = cx - r * 0.62 + k * r * 1.24
            d.rounded_rectangle([S(x - 34), S(cy + r * 1.16), S(x - 12), S(cy + r * 1.16 + 22)],
                                radius=S(5), fill=col, outline=INK, width=S(2))
            draw_text(base, (x + 28, cy + r * 1.16 + 11), label, 14, INK, anchor="mm", stroke=0)

    def _brain(self, base, cx, cy, s, pulse=0.0):
        """Two hemispheres built as a cluster of lobes, plus stem and cerebellum."""
        d = ImageDraw.Draw(base)
        x, y = S(cx), S(cy)
        u = S(s)
        lobes = [(-0.46, 0.04, 0.30), (-0.20, -0.12, 0.32), (0.16, -0.14, 0.30),
                 (0.44, 0.02, 0.28), (-0.34, 0.24, 0.27), (-0.06, 0.20, 0.29),
                 (0.26, 0.22, 0.27), (-0.18, 0.40, 0.20), (0.16, 0.40, 0.20)]
        # Ink silhouette first, then the flesh so the lobes merge into one organ.
        for (lx, ly, lr) in lobes:
            d.ellipse([x + (lx - lr) * u - S(7), y + (ly - lr) * u - S(7),
                       x + (lx + lr) * u + S(7), y + (ly + lr) * u + S(7)], fill=INK)
        d.ellipse([x - u * 0.30 - S(7), y + u * 0.46 - S(7), x + u * 0.30 + S(7),
                   y + u * 0.68 + S(7)], fill=INK)
        d.rectangle([x - u * 0.11 - S(7), y + u * 0.50, x + u * 0.11 + S(7), y + u * 0.78],
                    fill=INK)
        for (lx, ly, lr) in lobes:
            d.ellipse([x + (lx - lr) * u, y + (ly - lr) * u, x + (lx + lr) * u,
                       y + (ly + lr) * u], fill=(240, 178, 196))
        d.ellipse([x - u * 0.30, y + u * 0.46, x + u * 0.30, y + u * 0.68],
                  fill=(228, 160, 180))
        d.rectangle([x - u * 0.11, y + u * 0.52, x + u * 0.11, y + u * 0.78],
                    fill=(240, 178, 196))
        # Sulci.
        for (lx, ly, lr) in lobes:
            d.arc([x + (lx - lr * 0.75) * u, y + (ly - lr * 0.75) * u,
                   x + (lx + lr * 0.75) * u, y + (ly + lr * 0.75) * u],
                  200, 340, fill=(202, 124, 146), width=S(4))
        d.line([(x, y - u * 0.40), (x, y + u * 0.34)], fill=(202, 124, 146), width=S(4))
        d.line([(x - u * 0.22, y + u * 0.56), (x + u * 0.22, y + u * 0.56)],
               fill=(196, 116, 142), width=S(3))
        d.line([(x - u * 0.22, y + u * 0.62), (x + u * 0.22, y + u * 0.62)],
               fill=(196, 116, 142), width=S(3))
        # Pulse ring where the two signals meet.
        pr = u * (0.13 + 0.05 * pulse)
        a = int(90 + 120 * pulse)
        with_alpha(base, lambda dd: dd.ellipse([x - pr, y - pr, x + pr, y + pr],
                                               fill=(255, 238, 150, a)))

    # ------------------------------------------------------------------ overlays
    def _chapter(self, img, label, title):
        d = ImageDraw.Draw(img, "RGBA")
        tw = font(17).getlength(title) / SS
        d.rounded_rectangle(box2(28, 32, 108 + tw + 26, 100), radius=S(12), fill=(22, 20, 26, 215))
        d.rounded_rectangle(box2(28, 32, 92, 100), radius=S(12), fill=(*ORANGE, 255))
        draw_text(img, (60, 66), label, 24, WHITE, anchor="mm", stroke=0)
        draw_text(img, (106, 66), title, 17, WHITE, anchor="lm", stroke=0)

    def _caption(self, img, text, progress):
        pop = ease_out(min(1.0, progress / 0.18))
        size = 24
        avail = 560
        words = text.split(" ")
        lines, cur = [], ""
        for word in words:
            probe = (cur + " " + word).strip()
            if font(size).getlength(probe) / SS <= avail:
                cur = probe
            else:
                lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
        layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        line_h = size + 10
        total_h = len(lines) * line_h
        top = 1152 - total_h / 2
        widest = max(font(size).getlength(line) / SS for line in lines)
        d.rounded_rectangle([S(360) - S(widest / 2 + 24), S(top - 15),
                             S(360) + S(widest / 2 + 24), S(top + total_h + 13)],
                            radius=S(15), fill=(16, 15, 20, round(216 * pop)))
        for i, line in enumerate(lines):
            draw_text(layer, (360, top + line_h * i + size * 0.55), line, size,
                      (250, 248, 244, round(255 * pop)), anchor="mm", stroke=0)
        img.alpha_composite(layer)

    def _progress(self, img, frame):
        d = ImageDraw.Draw(img, "RGBA")
        d.rectangle(box2(0, 0, W, 4), fill=(255, 255, 255, 45))
        d.rectangle(box2(0, 0, W * frame / max(1, self.total - 1), 4), fill=(*ORANGE, 235))

    def _watermark(self, img):
        draw_text(img, (686, 1216), "[Nin]", 21, (250, 248, 244, 165), anchor="ra", stroke=0)

    # ------------------------------------------------------------------ scenes
    def _draw_person(self, base, toon, x, ground, pose, facing=1, shadow=True):
        if shadow:
            with_alpha(base, lambda d: d.ellipse(
                [S(x) - toon.h * 0.17, S(ground) - S(10), S(x) + toon.h * 0.17,
                 S(ground) + S(10)], fill=(18, 44, 42, 70)))
        toon.draw(base, S(x), S(ground), pose, facing=facing)

    def scene_s1(self, base, t, span):
        """Nin pinches one nostril and sniffs a can on the lab bench."""
        pose = keyframes(t, [
            (0.0, {"hand_r": (0.18, 0.26), "hand_l": (-0.18, 0.28), "head": 0.0, "lean": 0.0}),
            (1.0, {"hand_r": (-0.084, -0.064), "hand_l": (-0.175, 0.205), "head": 0.05,
                   "lean": 0.035, "brow": 0.8, "front_hand": 1}),
            (span, {"hand_r": (-0.086, -0.070), "hand_l": (-0.175, 0.205), "head": 0.055,
                    "lean": 0.04, "brow": 1.0, "mouth": 0.16, "front_hand": 1}),
        ])
        self._draw_person(base, self.big, 232, 1010, pose, facing=1)
        # Bench with the can.
        d = ImageDraw.Draw(base)
        d.rounded_rectangle(box2(420, 872, 690, 906), radius=S(8), fill=(226, 196, 146),
                            outline=INK, width=S(5))
        d.rectangle(box2(446, 906, 466, 1006), fill=(208, 178, 130), outline=INK, width=S(4))
        d.rectangle(box2(644, 906, 664, 1006), fill=(208, 178, 130), outline=INK, width=S(4))
        self._can(base, 556, 752, 240, tilt=-4)
        self._smell_waves(base, 556, 606, 52, t, count=4, span=54)

    def scene_s2(self, base, t, span):
        """Diagram: both passages open, air moving through the nose."""
        open_l = 0.74 + 0.12 * math.sin(t * 1.5)
        open_r = 0.74 + 0.12 * math.sin(t * 1.5 + 1.2)
        self._nose_card(base, 360, 556, 208, 326, open_l, open_r, label_size=19, phase=t,
                        pop=ease_out(min(1.0, t / 0.34)))
        self._pill(base, 360, 944, "ВОЗДУХ ИДЁТ ЧЕРЕЗ НОС", 16, fill=(22, 20, 24, 220))

    def scene_s3(self, base, t, span):
        """The erectile tissue swells: one passage narrows, the other opens."""
        left = clamp(0.52 + 0.46 * math.sin(t * 0.75 - 0.5))
        right = clamp(1.04 - left)
        self._nose_card(base, 360, 548, 204, 318, left, right, label_size=19, phase=t,
                        pop=ease_out(min(1.0, t / 0.34)))
        # Two gauges under the diagram.
        for side, x, value in ((-1, 212, left), (1, 508, right)):
            d = ImageDraw.Draw(base)
            d.rounded_rectangle(box2(x - 76, 900, x + 76, 920), radius=S(10), fill=(24, 20, 30),
                                outline=(240, 236, 226, 110), width=S(2))
            d.rounded_rectangle(box2(x - 76, 900, x - 76 + 152 * value, 920), radius=S(10),
                                fill=ORANGE if value < 0.6 else (150, 206, 96))
            draw_text(base, (x, 956), f"{round(value * 100)}%", 22, CREAM, anchor="mm", stroke=0)
        draw_text(base, (360, 1002), "ПРОХОД ДЛЯ ВОЗДУХА", 14, (232, 228, 246), anchor="mm",
                  stroke=0)

    def scene_s4(self, base, t, span):
        """1895: a German physician describes it; 70-80% of adults are the same."""
        self._card(base, 118, 160, 602, 344, fill=(246, 238, 222), width=5)
        draw_text(base, (360, 208), "1895", 48, (150, 96, 60), anchor="mm", stroke=0)
        draw_text(base, (360, 272), "НЕМЕЦКИЙ ВРАЧ ОПИСАЛ", 20, (86, 66, 48), anchor="mm",
                  stroke=0)
        draw_text(base, (360, 310), "НОСОВОЙ ЦИКЛ", 20, (86, 66, 48), anchor="mm", stroke=0)
        # Portrait plate.
        self._card(base, 216, 376, 504, 690, fill=(214, 190, 152), width=5, shadow=False)
        doctor = Toon(S(320), suit=(120, 94, 70), suit_dark=(96, 74, 56), hair=(232, 228, 218),
                      skin=(238, 208, 178))
        doctor.draw(base, S(360), S(686), {"hand_l": (-0.15, 0.27), "hand_r": (0.15, 0.27),
                                           "brow": 0.6, "mouth": 0.0}, facing=1)
        draw_text(base, (360, 742), "70–80%", 58, INK, anchor="mm", stroke=0)
        draw_text(base, (360, 794), "ЗДОРОВЫХ ВЗРОСЛЫХ", 17, (92, 72, 54), anchor="mm",
                  stroke=0)
        for i in range(10):
            col, row = i % 5, i // 5
            x = 168 + col * 96
            y = 892 + row * 100
            k = ease_out(clamp((t - 0.10 * i) / 0.24))
            if k <= 0.02:
                continue
            self._person_icon(base, x, y, 1.28 * k, filled=i < 8,
                              color=(176, 78, 44) if i < 8 else (140, 118, 92),
                              faded=i >= 8)
        draw_text(base, (360, 1038), "ОСТАЛЬНЫЕ — ТОЖЕ НОРМА", 14, (120, 96, 72),
                  anchor="mm", stroke=0)

    def scene_s5(self, base, t, span):
        """2016: 24-hour recordings; nostrils swap about every two hours."""
        draw_text(base, (360, 160), "2016 · СУТОЧНАЯ ЗАПИСЬ", 19, (248, 246, 255), anchor="mm",
                  stroke=0)
        self._clock_card(base, 360, 470, 148, t)
        draw_text(base, (360, 736), "НОЗДРИ МЕНЯЮТСЯ", 19, (226, 222, 246), anchor="mm",
                  stroke=0)
        d = ImageDraw.Draw(base)
        d.rounded_rectangle(box2(70, 762, 650, 826), radius=S(12), fill=(28, 22, 44),
                            outline=(212, 206, 238, 150), width=S(3))
        def _ticks(dd):
            for h in range(0, 25, 2):
                x = 70 + 580 * h / 24
                dd.line([(S(x), S(766)), (S(x), S(822))], fill=(212, 206, 238, 95), width=S(2))

        with_alpha(base, _ticks)
        pos = 70 + 580 * ((t * 2.4) % 24) / 24
        d.ellipse([S(pos) - S(15), S(780), S(pos) + S(15), S(810)], fill=ORANGE, outline=WHITE,
                  width=S(3))
        for h in (0, 6, 12, 18, 24):
            x = 70 + 580 * h / 24
            draw_text(base, (x, 850), str(h), 15, (216, 210, 240), anchor="mm", stroke=0)
        self._pill(base, 360, 930, "В СРЕДНЕМ КАЖДЫЕ ~2 ЧАСА", 18, fill=(20, 16, 34, 225))

    def scene_s6(self, base, t, span):
        """One side works, the other rests and recovers."""
        breathe = 0.55 + 0.45 * (0.5 + 0.5 * math.sin(t * 2.2))
        draw_text(base, (186, 176), "ДЫШИТ", 24, (26, 52, 48), anchor="mm", stroke=0)
        draw_text(base, (534, 176), "ОТДЫХАЕТ", 24, (22, 42, 46), anchor="mm", stroke=0)
        pop = ease_out(min(1.0, t / 0.34))
        self._nose_card(base, 186, 462, 126, 190, 0.80 + 0.16 * breathe, 0.02, labels=None,
                        phase=t, pop=pop)
        self._nose_card(base, 534, 462, 126, 190, 0.02, 0.02, labels=None, phase=t + 0.4,
                        pop=pop)
        draw_text(base, (186, 700), "воздух идёт", 17, (16, 40, 38), anchor="mm", stroke=0)
        draw_text(base, (534, 700), "ткань закрыла", 17, (12, 34, 38), anchor="mm", stroke=0)
        # Swap arrow.
        d = ImageDraw.Draw(base, "RGBA")
        d.line([(S(268), S(768)), (S(452), S(768))], fill=(250, 248, 244, 215), width=S(4))
        arrow_head(d, 452, 768, 0, 14, (250, 248, 244, 215), 4)
        draw_text(base, (360, 806), "через ~2 часа", 17, (250, 248, 244), anchor="mm", stroke=0)
        self._pill(base, 360, 898, "ОДНА РАБОТАЕТ — ДРУГАЯ ОТДЫХАЕТ", 16,
                   fill=(20, 34, 36, 225))

    def scene_s7(self, base, t, span):
        """1999: a slow airstream carries the smell better than a fast one."""
        self._pill(base, 360, 160, "1999 · ЧУВСТВИТЕЛЬНОСТЬ", 16, fill=(22, 20, 26, 220))
        for side, x, name, slow in ((-1, 192, "МЕДЛЕННЫЙ", True), (1, 528, "БЫСТРЫЙ", False)):
            self._card(base, x - 134, 218, x + 134, 848, fill=CREAM, width=5)
            d = ImageDraw.Draw(base)
            d.rounded_rectangle(box2(x - 100, 262, x + 100, 768), radius=S(14), fill=(40, 44, 52))
            # Receptor plate at the top.
            d.ellipse([S(x - 100), S(244), S(x + 100), S(300)], fill=(206, 212, 214),
                      outline=INK, width=S(4))
            draw_text(base, (x, 272), "РЕЦЕПТОР", 13, INK, anchor="mm", stroke=0)
            # Nose intake at the bottom.
            d.rounded_rectangle(box2(x - 40, 702, x + 40, 742), radius=S(14), fill=(222, 196, 172),
                                outline=INK, width=S(4))
            d.rounded_rectangle(box2(x - 54, 736, x + 54, 784), radius=S(18), fill=PINK,
                                outline=INK, width=S(4))
            for k in (-1, 1):
                d.ellipse([S(x + k * 22 - 13), S(750), S(x + k * 22 + 13), S(770)], fill=AIR)
            count = 10 if slow else 5
            speed = 0.34 if slow else 0.95
            for k in range(count):
                q = (t * speed + k / count) % 1.0
                py = 726 - q * 440
                px = x + math.sin(k * 2.1 + t * (1.0 if slow else 5.0)) * 62 * (1 - 0.3 * q)
                r = 8 if slow else 7
                col = (255, 246, 214) if slow else (222, 236, 255)
                d.ellipse([S(px - r), S(py - r), S(px + r), S(py + r)], fill=col)
            draw_text(base, (x, 872), name + " ПОТОК", 17, INK, anchor="mm", stroke=0)
        self._pill(base, 360, 930, "ДОЛЕТЕЛО БОЛЬШЕ МОЛЕКУЛ", 15, fill=(24, 74, 72))

    def scene_s8(self, base, t, span):
        """The brain folds both pictures into a single smell."""
        pulse = 0.5 + 0.5 * math.sin(t * 3.0)
        self._card(base, 118, 206, 602, 640, fill=(54, 42, 90), width=5,
                   outline=(226, 222, 246))
        self._brain(base, 360, 384, 168, pulse)
        draw_text(base, (360, 596), "МОЗГ СКЛАДЫВАЕТ СИГНАЛЫ", 17, (232, 228, 250),
                  anchor="mm", stroke=0)
        for side, x in ((-1, 174), (1, 546)):
            self._nose_card(base, x, 762, 62, 92, 0.86, 0.86, labels=None, phase=t + side,
                            label_size=13, fill=(74, 58, 108),
                            pop=ease_out(min(1.0, (t - 0.1) / 0.34)))
            arrow(base, x + side * 16, 676, x + side * 6, 648, (232, 228, 250, 230), 5, 12)
        self._pill(base, 360, 918, "ДВЕ КАРТИНКИ — ОДИН ЗАПАХ", 17, fill=(226, 222, 246),
                   fg=(34, 28, 58))

    def scene_s9(self, base, t, span):
        """So the same can smells different through each nostril."""
        pose = keyframes(t, [
            (0.0, {"hand_r": (0.20, 0.24), "hand_l": (-0.20, 0.26), "lean": 0.0}),
            (0.9, {"hand_r": (-0.075, -0.085), "hand_l": (-0.19, 0.23), "lean": 0.03,
                   "brow": 0.9, "head": 0.03, "front_hand": 1}),
            (span, {"hand_r": (-0.08, -0.09), "hand_l": (-0.20, 0.22), "lean": 0.035,
                    "brow": 1.0, "head": 0.04, "mouth": 0.18, "front_hand": 1}),
        ])
        self._draw_person(base, self.mid, 238, 1010, pose, facing=1)
        d = ImageDraw.Draw(base)
        d.rounded_rectangle(box2(392, 872, 664, 904), radius=S(8), fill=(226, 196, 146),
                            outline=INK, width=S(5))
        d.rectangle(box2(416, 904, 434, 1004), fill=(208, 178, 130), outline=INK, width=S(4))
        d.rectangle(box2(622, 904, 640, 1004), fill=(208, 178, 130), outline=INK, width=S(4))
        self._can(base, 528, 758, 228, tilt=-5)
        self._smell_waves(base, 520, 606, 46, t, count=3, span=46, color=(255, 250, 232, 255))
        self._smell_waves(base, 566, 620, 32, t * 0.7, count=2, span=32, color=(214, 226, 210, 255))
        # Speech bubble above the can.
        d = ImageDraw.Draw(base, "RGBA")
        d.rounded_rectangle(box2(320, 276, 600, 400), radius=S(20), fill=(250, 248, 244),
                            outline=INK, width=S(5))
        d.polygon(pts([(356, 398), (306, 466), (410, 402)]), fill=(250, 248, 244),
                  outline=INK, width=S(5))
        draw_text(base, (460, 320), "ЛЕВАЯ ≠ ПРАВАЯ", 20, INK, anchor="mm", stroke=0)
        draw_text(base, (460, 362), "но банка одна", 15, (108, 92, 80), anchor="mm", stroke=0)

    def scene_s10(self, base, t, span):
        """CTA: left or right? comment below."""
        for side, x, name in ((-1, 180, "ЛЕВАЯ"), (1, 540, "ПРАВАЯ")):
            draw_text(base, (x, 226), name, 38, WHITE, anchor="mm", stroke=0)
            self._nose_card(base, x, 508, 92, 136, 0.92 if side < 0 else 0.4,
                            0.92 if side < 0 else 0.4, labels=None,
                            phase=t + side * 0.5, label_size=13,
                            pop=ease_out(min(1.0, (t - (0.05 if side < 0 else 0.2)) / 0.34)))
            self._can(base, x, 812, 168)
        # Comment plate.
        d = ImageDraw.Draw(base, "RGBA")
        d.rounded_rectangle(box2(148, 914, 572, 1000), radius=S(20), fill=(250, 248, 244),
                            outline=INK, width=S(5))
        d.polygon(pts([(232, 998), (222, 1040), (286, 1000)]), fill=(250, 248, 244),
                  outline=INK, width=S(5))
        for k in range(3):
            d.ellipse([S(178 + k * 30), S(944), S(196 + k * 30), S(962)], fill=ORANGE)
        draw_text(base, (424, 956), "ПИШИ В КОММЕНТАРИЯХ", 19, INK, anchor="mm", stroke=0)

    # ------------------------------------------------------------------ frame
    SCENES = ["scene_s1", "scene_s2", "scene_s3", "scene_s4", "scene_s5",
              "scene_s6", "scene_s7", "scene_s8", "scene_s9", "scene_s10"]

    def render_scene(self, index, local_frame):
        scene = self.scenes[index]
        span = (scene["end_frame"] - scene["start_frame"]) / FPS
        base = self.backgrounds[index].copy()
        getattr(self, self.SCENES[index])(base, local_frame / FPS, span)
        return base

    def _decorate(self, img, scene, frame):
        local = frame - scene["start_frame"]
        phrase = next((p for p in self.phrases if p["start_frame"] <= frame < p["end_frame"]), None)
        if phrase:
            self._caption(img, phrase["display"], (frame - phrase["start_frame"]) / FPS)
        self._chapter(img, scene["label"], scene["short"])
        self._progress(img, frame)
        self._watermark(img)
        return img

    def compose(self, frame):
        index = next(i for i, s in enumerate(self.scenes) if s["start_frame"] <= frame < s["end_frame"])
        scene = self.scenes[index]
        local = frame - scene["start_frame"]
        img = self.render_scene(index, local)
        # A slow push-in keeps even the static diagram beats alive.
        drift = 1.0 + 0.018 * ease_in_out(clamp(local / max(1, scene["end_frame"] - scene["start_frame"])))
        if drift > 1.001:
            cw, ch = RW / drift, RH / drift
            x0 = (RW - cw) / 2
            y0 = (RH - ch) / 2
            img = img.resize((RW, RH), Image.BICUBIC, box=(x0, y0, x0 + cw, y0 + ch))
        if index > 0 and local < 6:
            prev = self.scenes[index - 1]
            prev_img = self.render_scene(index - 1, prev["end_frame"] - prev["start_frame"] - 7 + local)
            img = Image.blend(prev_img, img, (local + 1) / 7)
        self._decorate(img, scene, frame)
        if frame < 8:
            img = Image.blend(img, Image.new("RGBA", img.size, (12, 12, 18, 255)),
                              1 - (frame + 1) / 8)
        if frame > self.total - 14:
            img = Image.blend(img, Image.new("RGBA", img.size, (12, 12, 18, 255)),
                              (frame - (self.total - 14)) / 14 * 0.92)
        return img.convert("RGB").resize((W, H), Image.LANCZOS)

    def still(self, scene_id, at, path):
        index = next(i for i, s in enumerate(self.scenes) if s["id"] == scene_id)
        scene = self.scenes[index]
        frame = scene["start_frame"] + int(at * FPS)
        img = self.render_scene(index, frame - scene["start_frame"])
        self._decorate(img, scene, frame)
        img.convert("RGB").resize((W, H), Image.LANCZOS).save(path)
        print(path)

    def render(self, path):
        ff = imageio_ffmpeg.get_ffmpeg_exe()
        cmd = [ff, "-hide_banner", "-loglevel", "error", "-y", "-f", "rawvideo",
               "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
               "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p",
               "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
               "-movflags", "+faststart", str(path)]
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        for frame in range(self.total):
            proc.stdin.write(np.asarray(self.compose(frame), dtype=np.uint8).tobytes())
            if frame % 150 == 0:
                print(f"frame {frame}/{self.total}", flush=True)
        proc.stdin.close()
        proc.wait()
        print(path, Path(path).stat().st_size)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--still")
    ap.add_argument("--at", type=float, default=1.0)
    ap.add_argument("-o", "--output", default=str(ROOT / "picture.mp4"))
    args = ap.parse_args()
    film = ScienceFilm()
    if args.still:
        film.still(args.still, args.at, Path(args.output))
    else:
        film.render(Path(args.output))


if __name__ == "__main__":
    main()
