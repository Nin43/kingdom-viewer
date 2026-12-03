#!/usr/bin/env python3
"""Procedural cartoon character for the flat-vector explainer.

Two-bone IK for arms and legs, eased pose dictionaries, and a big expressive
head (glasses, bulb nose, goggles, hair tufts) drawn from primitives.

Pose units: ``hand_*`` are offsets from the shoulder in fractions of the body
height, ``foot_*`` are offsets from the ground anchor in fractions of the body
height. Every scene authors poses in those units, so the same rig reads at any
size.
"""
from __future__ import annotations

import math

from PIL import ImageDraw

from .draw import (INK, SKIN, SKIN_DARK, ORANGE, ORANGE_DARK, capsule, ik, lerp)

BASE = {
    "lean": 0.0,
    "head": 0.0,
    "hip_drop": 0.0,
    "hand_l": (-0.16, 0.22),
    "hand_r": (0.16, 0.22),
    "foot_l": (-0.074, 0.0),
    "foot_r": (0.074, 0.0),
    "expression": 0.0,
    "mouth": 0.0,
    "brow": 0.0,
}


def walk_pose(phase, speed=1.0, stride=0.13, lift=0.05):
    def leg(p):
        return (math.sin(p) * stride, -max(0.0, math.cos(p)) * lift)

    fl, fr = leg(phase), leg(phase + math.pi)
    bob = abs(math.sin(phase)) * 0.012 * speed
    return {
        "foot_l": (fl[0] - 0.075, fl[1]),
        "foot_r": (fr[0] + 0.075, fr[1]),
        "hip_drop": bob,
        "lean": 0.02 * speed,
        "hand_l": (-0.16 - math.sin(phase) * 0.05, 0.25),
        "hand_r": (0.16 + math.sin(phase) * 0.05, 0.25),
    }


class Toon:
    def __init__(self, height, kind="scientist", skin=SKIN, suit=ORANGE, suit_dark=ORANGE_DARK,
                 hair=(196, 190, 182), outline=INK, line=0.0105, boot=(52, 44, 42)):
        self.h = height
        self.kind = kind
        self.skin = skin
        self.suit = suit
        self.suit_dark = suit_dark
        self.hair = hair
        self.outline = outline
        self.boot = boot
        self.line = line  # outline width as a fraction of height

    # ------------------------------------------------------------------ body
    def draw(self, layer, x, y, pose, facing=1, alpha=255):
        d = ImageDraw.Draw(layer, "RGBA")
        h = self.h
        ow = h * self.line
        lm = self._landmarks(x, y, pose)
        hip, neck, head, r = lm["hip"], lm["neck"], lm["head"], lm["head_r"]

        # Legs: thigh + shin with a visible knee, chunky boots.
        for side in (-1, 1):
            foot = pose.get("foot_l" if side < 0 else "foot_r", (0.085 * side, 0.0))
            fx = x + foot[0] * h * facing
            fy = y + foot[1] * h
            hip_j = (hip[0] + side * h * 0.044, hip[1])
            knee, end = ik(hip_j[0], hip_j[1], fx, fy - h * 0.055, h * 0.208, h * 0.208,
                           flip=side)
            leg_col = self.suit_dark if side > 0 else tuple(max(0, c - 26) for c in self.suit_dark)
            capsule(d, hip_j, knee, h * 0.074, h * 0.060, leg_col, self.outline, ow)
            capsule(d, knee, end, h * 0.058, h * 0.046, leg_col, self.outline, ow)
            # Boot: heel + toe box + sole.
            ank = h * 0.040
            bx, by = end
            toe = bx + facing * h * 0.055
            d.polygon([(bx - ank * 0.95, by - ank * 1.05), (bx + ank * 0.95, by - ank * 1.05),
                       (bx + ank * 0.95, by + ank * 0.35), (toe + ank * 0.25, by + ank * 0.35),
                       (toe, by + ank * 0.95), (bx - ank * 0.95, by + ank * 0.95)],
                      fill=self.boot, outline=self.outline, width=int(max(1, ow * 1.1)))
            d.rounded_rectangle([bx - ank * 0.95, by + ank * 0.62, toe + ank * 0.05, by + ank * 1.05],
                                radius=ank * 0.22, fill=(34, 30, 30))

        # Torso: jumpsuit with a zip, collar and round chest badge.
        sh_w = h * 0.108
        hip_w = h * 0.086
        sl = (neck[0] - sh_w, neck[1] + h * 0.006)
        sr = (neck[0] + sh_w, neck[1] + h * 0.006)
        hl = (hip[0] - hip_w, hip[1] + h * 0.020)
        hr = (hip[0] + hip_w, hip[1] + h * 0.020)
        d.polygon([sl, sr, hr, hl], fill=self.suit, outline=self.outline,
                  width=int(max(1, ow)))
        # Sleeve seam shading on the far side.
        d.polygon([(neck[0] - sh_w * 0.55, neck[1] + h * 0.012),
                   (neck[0] - sh_w * 0.96, neck[1] + h * 0.012),
                   (hip[0] - hip_w * 0.92, hip[1] + h * 0.018),
                   (hip[0] - hip_w * 0.55, hip[1] + h * 0.018)], fill=self.suit_dark)
        # Zip.
        d.line([(neck[0] - facing * h * 0.004, neck[1] + h * 0.028),
                (hip[0] - facing * h * 0.004, hip[1] + h * 0.014)],
               fill=(238, 232, 224), width=int(max(1, h * 0.006)))
        # Collar.
        d.polygon([(neck[0] - sh_w * 0.42, neck[1] + h * 0.008),
                   (neck[0] + sh_w * 0.42, neck[1] + h * 0.008),
                   (neck[0] + facing * h * 0.012, neck[1] + h * 0.050)],
                  fill=self.suit_dark, outline=self.outline, width=int(max(1, ow * 0.7)))
        # Chest badge.
        bx = neck[0] + facing * h * 0.034
        by = neck[1] + h * 0.098
        br = h * 0.024
        d.ellipse([bx - br, by - br, bx + br, by + br], fill=(247, 206, 74),
                  outline=self.outline, width=int(max(1, ow * 0.6)))

        # Arms: shoulder cap, upper arm, forearm, thumb, palm.
        for side in (-1, 1):
            hand = pose.get("hand_l" if side < 0 else "hand_r", (0.17 * side, 0.24))
            sh = (neck[0] + side * sh_w * 0.80, neck[1] + h * 0.030)
            target = (sh[0] + hand[0] * h * facing, sh[1] + hand[1] * h)
            elbow, end = ik(sh[0], sh[1], target[0], target[1], h * 0.150, h * 0.138,
                            flip=-side)
            shade = self.suit if side > 0 else self.suit_dark
            d.ellipse([sh[0] - h * 0.034, sh[1] - h * 0.034, sh[0] + h * 0.034, sh[1] + h * 0.034],
                      fill=shade, outline=self.outline, width=int(max(1, ow)))
            capsule(d, sh, elbow, h * 0.052, h * 0.044, shade, self.outline, ow)
            capsule(d, elbow, end, h * 0.044, h * 0.036, shade, self.outline, ow)
            palm = h * 0.033
            d.ellipse([end[0] - palm, end[1] - palm, end[0] + palm, end[1] + palm * 1.02],
                      fill=self.skin, outline=self.outline, width=int(max(1, ow * 0.8)))

        self._head(d, head, r, pose, facing, ow)
        # A hand can be lifted in front of the face (pinching the nose, eating,
        # holding a phone), in which case it has to be painted over the head.
        if pose.get("front_hand"):
            hand = pose.get("hand_r" if pose["front_hand"] > 0 else "hand_l")
            sh = (neck[0] + (sh_w * 0.80 if pose["front_hand"] > 0 else -sh_w * 0.80),
                  neck[1] + h * 0.030)
            target = (sh[0] + hand[0] * h * facing, sh[1] + hand[1] * h)
            _, end = ik(sh[0], sh[1], target[0], target[1], h * 0.150, h * 0.138,
                        flip=-1 if pose["front_hand"] > 0 else 1)
            col = self.suit if pose["front_hand"] > 0 else self.suit_dark
            capsule(d, (end[0] - (end[0] - sh[0]) * 0.34, end[1] - (end[1] - sh[1]) * 0.34),
                    end, h * 0.044, h * 0.038, col, self.outline, ow)
            palm = h * 0.036
            # Fingers, reaching up so the gesture reads as a pinch.
            for k, (dx, dy, w_) in enumerate(((0.020, -0.048, 0.016), (0.043, -0.038, 0.015),
                                              (0.058, -0.014, 0.014))):
                d.line([(end[0] + h * (dx - 0.012), end[1] + h * (dy + 0.026)),
                        (end[0] + h * dx, end[1] + h * dy)],
                       fill=self.outline, width=int(h * (w_ + 0.008)), joint="curve")
                d.line([(end[0] + h * (dx - 0.012), end[1] + h * (dy + 0.026)),
                        (end[0] + h * dx, end[1] + h * dy)],
                       fill=self.skin, width=int(h * w_), joint="curve")
            d.ellipse([end[0] - palm, end[1] - palm, end[0] + palm, end[1] + palm * 1.02],
                      fill=self.skin, outline=self.outline, width=int(max(1, ow * 0.8)))
        return lm

    def _landmarks(self, x, y, pose):
        h = self.h
        hip_y = y - h * (0.465 - pose.get("hip_drop", 0.0))
        lean = pose.get("lean", 0.0)
        neck_x = x + math.sin(lean) * h * 0.24
        neck_y = hip_y - math.cos(lean) * h * 0.255
        r = h * 0.135
        head_x = neck_x + math.sin(lean + pose.get("head", 0.0)) * r * 0.8
        head_y = neck_y - r * 0.82
        return dict(hip=(x, hip_y), neck=(neck_x, neck_y), head=(head_x, head_y), head_r=r)

    # ------------------------------------------------------------------ head
    def _head(self, d, head, r, pose, facing, ow):
        hx, hy = head
        out = self.outline
        # Neck.
        d.polygon([(hx - r * 0.26, hy + r * 0.55), (hx + r * 0.26, hy + r * 0.55),
                   (hx + r * 0.30, hy + r * 1.10), (hx - r * 0.30, hy + r * 1.10)],
                  fill=self.skin, outline=out, width=int(max(1, ow)))
        # Ears.
        for side in (-1, 1):
            d.ellipse([hx + side * r * 0.97 - r * 0.16, hy - r * 0.16,
                       hx + side * r * 0.97 + r * 0.16, hy + r * 0.24],
                      fill=self.skin, outline=out, width=int(max(1, ow)))
        # Face.
        d.ellipse([hx - r, hy - r * 1.00, hx + r, hy + r * 1.02],
                  fill=self.skin, outline=out, width=int(max(1, ow * 1.1)))
        # Hair tufts at the temples.
        for side in (-1, 1):
            d.polygon([(hx + side * r * 0.90, hy - r * 0.62), (hx + side * r * 1.13, hy - r * 0.26),
                       (hx + side * r * 0.88, hy + r * 0.06), (hx + side * r * 0.70, hy - r * 0.30)],
                      fill=self.hair, outline=out, width=int(max(1, ow * 0.7)))
        # Goggles pushed up on the forehead.
        band_y = hy - r * 0.86
        d.line([(hx - r * 0.99, band_y + r * 0.12), (hx + r * 0.99, band_y + r * 0.12)],
               fill=(196, 92, 56), width=int(max(2, r * 0.15)))
        for side in (-1, 1):
            d.ellipse([hx + side * r * 0.55 - r * 0.25, band_y - r * 0.18,
                       hx + side * r * 0.55 + r * 0.25, band_y + r * 0.26],
                      fill=(176, 230, 242), outline=out, width=int(max(1, ow * 0.8)))
            d.ellipse([hx + side * r * 0.55 - r * 0.12, band_y - r * 0.05,
                       hx + side * r * 0.55 + r * 0.12, band_y + r * 0.15],
                      fill=(252, 253, 252))
        # Glasses.
        ey = hy + r * 0.02
        for side in (-1, 1):
            cx = hx + side * r * 0.42
            d.ellipse([cx - r * 0.31, ey - r * 0.27, cx + r * 0.31, ey + r * 0.27],
                      fill=(246, 250, 250), outline=out, width=int(max(1, ow * 0.9)))
            pupil = r * (0.085 if pose.get("expression", 0.0) < 0.45 else 0.055)
            d.ellipse([cx - pupil, ey - pupil * 1.1, cx + pupil, ey + pupil * 0.95], fill=INK)
            if pose.get("expression", 0.0) > 0.45:
                d.arc([cx - r * 0.31, ey - r * 0.27, cx + r * 0.31, ey + r * 0.27], 200, 340,
                      fill=out, width=int(max(1, ow * 0.8)))
        d.line([(hx - r * 0.13, ey), (hx + r * 0.13, ey)], fill=out, width=int(max(1, ow * 0.8)))
        # Brows above the glasses.
        for side in (-1, 1):
            bx = hx + side * r * 0.42
            by = ey - r * 0.41 + pose.get("brow", 0.0) * r * 0.05
            d.line([(bx - r * 0.24, by + r * 0.04 * side), (bx + r * 0.24, by - r * 0.03 * side)],
                   fill=out, width=int(max(2, r * 0.095)))
        # Bulb nose.
        nx = hx + facing * r * 0.02
        d.ellipse([nx - r * 0.19, ey + r * 0.13, nx + r * 0.19, ey + r * 0.58],
                  fill=SKIN_DARK, outline=out, width=int(max(1, ow * 0.8)))
        d.ellipse([nx - r * 0.065, ey + r * 0.38, nx + r * 0.065, ey + r * 0.50],
                  fill=(150, 104, 84))
        # Mouth.
        my = hy + r * 0.72
        open_amt = pose.get("mouth", 0.0) * r * 0.15
        if open_amt > 0.01:
            d.ellipse([nx - r * 0.13, my - r * 0.02, nx + r * 0.13, my + r * 0.10 + open_amt],
                      fill=(150, 60, 56), outline=(96, 52, 44),
                      width=int(max(1, ow * 0.6)))
        else:
            d.arc([nx - r * 0.24, my - r * 0.10, nx + r * 0.24, my + r * 0.14], 20, 160,
                  fill=(96, 52, 44), width=int(max(2, r * 0.075)))
