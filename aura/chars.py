#!/usr/bin/env python3
"""aura/chars.py — chibi character rigs (Sergey=Nin, King, crowd kids).
Style: big head (~50% height), flat fills + shade pass + dark outlines,
blush, huge anime eyes. All drawing at device px (SS=2 canvas)."""
import math
from PIL import Image, ImageDraw, ImageFilter
from art import (SS, layer, Part, shade_pass, ellipse_shaded, gradient_shape,
                 radial_img, vgrad_img, clamp, lerp, rot_point, font)

OUT = (24, 20, 28, 255)          # outline color


def _rr(d, box, r, fill, ow=6):
    d.rounded_rectangle(box, radius=r, fill=fill, outline=OUT, width=ow)


def _c4(c):
    return tuple(c) + (255,) if len(c) == 3 else tuple(c)


# ============================================================ generic chibi
KID_PAL = {
    "skin": (255, 214, 178), "hair": (58, 40, 32), "top": (68, 120, 200),
    "pants": (52, 56, 78), "shoes": (240, 240, 244), "accent": (235, 120, 60),
    "eye": (90, 60, 40),
}

HEAD_W, HEAD_H = 300, 260      # at scale 1
BODY_H = 270                   # neck..hip
LEG_H = 120
TOT_H = HEAD_H + BODY_H + LEG_H - 30


def chibi_parts(pal, hair_style="spiky", extra=None):
    """Build parts: head (with face variants), torso, armL/R, legL/R.
    Returns dict of Parts. Face variants drawn by face_layer overlay."""
    P = {}

    # ---- head sprite (pivot = bottom center / neck)
    hw, hh = HEAD_W * SS, HEAD_H * SS
    img = layer(hw + 40, hh + 120)
    d = ImageDraw.Draw(img)
    cx = (hw + 40) // 2
    # ears
    d.ellipse([cx - hw // 2 - 16, hh * 0.42, cx - hw // 2 + 22, hh * 0.42 + 52],
              fill=pal["skin"], outline=OUT, width=5)
    d.ellipse([cx + hw // 2 - 22, hh * 0.42, cx + hw // 2 + 16, hh * 0.42 + 52],
              fill=pal["skin"], outline=OUT, width=5)
    # face
    ellipse_shaded(img, [cx - hw // 2, 30, cx + hw // 2, 30 + hh],
                   _c4(pal["skin"]), _c4(tuple(int(c * 0.88) for c in pal["skin"])),
                   outline=OUT, ow=7)
    # hair
    if hair_style == "spiky":
        pts = [(cx - hw // 2 + 6, 30 + hh * 0.42)]
        n = 7
        for i in range(n + 1):
            x = cx - hw // 2 + 6 + (hw - 12) * i / n
            y = 30 - (108 if i % 2 == 0 else -26)
            pts.append((x, y))
        pts += [(cx + hw // 2 - 6, 30 + hh * 0.42), (cx + hw // 2 - 20, 30 + hh * 0.30),
                (cx - hw // 2 + 20, 30 + hh * 0.30)]
        d.polygon(pts, fill=pal["hair"])
        d.line(pts + [pts[0]], fill=OUT, width=6)
    elif hair_style == "cap":  # king: black beanie
        d.pieslice([cx - hw // 2 - 6, 30 - 26, cx + hw // 2 + 6, 30 + hh * 0.55],
                   180, 360, fill=pal["hair"], outline=OUT, width=6)
    img = shade_pass(img, bottom=40, top=20, edge=40, edge_w=9)
    P["head"] = Part(img, (img.size[0] // 2, 30 + hh + 40))

    # ---- torso (pivot top center)
    tw, th = 200 * SS, BODY_H * SS
    img = layer(tw + 30, th + 30)
    d = ImageDraw.Draw(img)
    _rr(d, [15, 15, 15 + tw, 15 + th], 60, pal["top"], ow=7)
    if extra == "vest":  # sergey: orange reflective vest
        vw = tw * 0.25
        d.rounded_rectangle([15 + tw * 0.5 - vw - 14, 25, 15 + tw * 0.5 - 14, 15 + th - 20],
                            radius=30, fill=pal["accent"], outline=OUT, width=5)
        d.rounded_rectangle([15 + tw * 0.5 + 14, 25, 15 + tw * 0.5 + vw + 14, 15 + th - 20],
                            radius=30, fill=pal["accent"], outline=OUT, width=5)
        # reflective stripes
        d.line([15 + tw * 0.5 - vw + 2, 15 + th * 0.45, 15 + tw * 0.5 - 26, 15 + th * 0.45],
               fill=(240, 240, 240, 255), width=12)
        d.line([15 + tw * 0.5 + 26, 15 + th * 0.45, 15 + tw * 0.5 + vw - 2, 15 + th * 0.45],
               fill=(240, 240, 240, 255), width=12)
        # Nin "N" emblem on the chest
        exx, eyy = 15 + tw * 0.5 + vw * 0.5 + 7, 15 + th * 0.24
        d.ellipse([exx - 34, eyy - 34, exx + 34, eyy + 34], fill=(250, 250, 252, 255),
                  outline=OUT, width=5)
        d.text((exx, eyy - 2), "N", font=font(46, 900), fill=(30, 40, 70, 255), anchor="mm")
    img = shade_pass(img, bottom=50, top=22, edge=45, edge_w=9)
    P["torso"] = Part(img, (img.size[0] // 2, 15))

    # ---- arm (pivot top = shoulder), ends in mitten hand
    aw, ah = 62 * SS, 190 * SS
    img = layer(aw + 70, ah + 90)
    d = ImageDraw.Draw(img)
    _rr(d, [35, 10, 35 + aw, 10 + ah], 28, pal["top"], ow=6)
    d.ellipse([35 + aw * 0.5 - 34, 10 + ah - 44, 35 + aw * 0.5 + 34, 10 + ah + 40],
              fill=pal["skin"], outline=OUT, width=6)
    img = shade_pass(img, bottom=45, top=18, edge=40, edge_w=7)
    P["arm"] = Part(img, (35 + aw // 2, 10))

    # ---- leg (pivot top = hip), shoe at bottom
    lw_, lh_ = 66 * SS, LEG_H * SS
    img = layer(lw_ + 70, lh_ + 100)
    d = ImageDraw.Draw(img)
    _rr(d, [35, 10, 35 + lw_, 10 + lh_], 24, pal["pants"], ow=6)
    d.rounded_rectangle([35 - 16, 10 + lh_ - 20, 35 + lw_ + 42, 10 + lh_ + 52],
                        radius=24, fill=pal["shoes"], outline=OUT, width=6)
    img = shade_pass(img, bottom=40, top=16, edge=38, edge_w=7)
    P["leg"] = Part(img, (35 + lw_ // 2, 10))
    return P


FACE_W, FACE_H = HEAD_W, HEAD_H


def face_layer(pal, mood="smile", rage=0.0):
    """Transparent overlay sized like head sprite; pasted at head pos."""
    w, h = HEAD_W * SS + 40, HEAD_H * SS + 120
    img = layer(w, h)
    d = ImageDraw.Draw(img)
    cx = w // 2
    ey = 30 + FACE_H * SS * 0.48
    ex = HEAD_W * SS * 0.21
    if rage > 0:
        tint = Image.new("RGBA", (w, h), (230, 40, 40, int(110 * rage)))
        mask = Image.new("L", (w, h), 0)
        md = ImageDraw.Draw(mask)
        md.ellipse([cx - HEAD_W * SS // 2, 30, cx + HEAD_W * SS // 2, 30 + HEAD_H * SS],
                   fill=255)
        img.paste(tint, (0, 0), mask)
        d = ImageDraw.Draw(img)
    # eyes
    for sx in (-1, 1):
        exx = cx + sx * ex
        if mood in ("happy", "laugh"):
            d.arc([exx - 40, ey - 30, exx + 40, ey + 36], 185, 355, fill=OUT, width=10)
        elif mood == "closed":
            d.line([exx - 34, ey, exx + 34, ey], fill=OUT, width=10)
        else:
            d.ellipse([exx - 52, ey - 54, exx + 52, ey + 54], fill=(255, 255, 255, 255),
                      outline=OUT, width=6)
            er = 32
            d.ellipse([exx - er, ey - er + 8, exx + er, ey + er + 8], fill=_c4(pal["eye"]))
            d.ellipse([exx - 15, ey - 6, exx + 17, ey + 24], fill=OUT)
            d.ellipse([exx - 22, ey - 26, exx - 2, ey - 6], fill=(255, 255, 255, 255))
            d.ellipse([exx + 8, ey + 18, exx + 20, ey + 30], fill=(255, 255, 255, 200))
    # brows
    by = ey - 84
    for sx in (-1, 1):
        bx = cx + sx * ex
        if mood in ("angry", "rage"):
            d.line([bx - 44 * sx, by + (0 if sx < 0 else 26), bx + 20 * sx, by + (26 if sx < 0 else 0)],
                   fill=OUT, width=12)
        elif mood in ("worried", "sad"):
            d.line([bx - 40 * sx, by + (10 if sx < 0 else -14), bx + 16 * sx, by + (-14 if sx < 0 else 10)],
                   fill=OUT, width=11)
        else:
            d.line([bx - 38, by + 4, bx + 38, by - 4], fill=OUT, width=10)
    # mouth
    my = ey + 92
    if mood == "grin" or mood == "laugh":
        d.pieslice([cx - 70, my - 44, cx + 70, my + 60], 5, 175, fill=(255, 255, 255, 255),
                   outline=OUT, width=7)
        for i in range(1, 5):
            tx = cx - 70 + 140 * i / 5
            d.line([tx, my - 30, tx, my + 46], fill=OUT, width=4)
        if mood == "laugh":
            d.pieslice([cx - 44, my + 6, cx + 44, my + 58], 10, 170, fill=(200, 80, 90, 255))
    elif mood == "smile":
        d.arc([cx - 50, my - 34, cx + 50, my + 40], 15, 165, fill=OUT, width=10)
    elif mood == "smug":
        d.arc([cx - 50, my - 30, cx + 44, my + 36], 20, 160, fill=OUT, width=10)
    elif mood in ("worried", "sad"):
        d.arc([cx - 42, my - 6, cx + 42, my + 56], 195, 345, fill=OUT, width=10)
        if mood == "sad":
            d.line([cx - 60, my + 8, cx - 40, my + 22], fill=OUT, width=8)
            d.line([cx + 60, my + 8, cx + 40, my + 22], fill=OUT, width=8)
    elif mood == "shout":
        d.ellipse([cx - 46, my - 30, cx + 46, my + 42], fill=(120, 40, 46, 255),
                  outline=OUT, width=7)
    # blush
    if mood in ("smile", "happy", "grin", "smug"):
        for sx in (-1, 1):
            bx = cx + sx * HEAD_W * SS * 0.32
            d.ellipse([bx - 26, ey + 42, bx + 26, ey + 70], fill=(255, 150, 150, 90))
    return img


def draw_chibi(canvas, P, pal, feet, scale=1.0, pose=None, flip=False, mood="smile",
               rage=0.0):
    """pose: armL/armR deg (0=down, -=outward/up for L, +=outward/up for R),
    legL/legR, head tilt, lean."""
    pose = pose or {}
    s = scale
    fx, fy = feet
    leg_h = (LEG_H - 10) * s
    hip_y = fy - leg_h
    body_h = BODY_H * s
    torso_top = hip_y - body_h + 26 * s
    lL = pose.get("legL", 4); lR = pose.get("legR", -4)
    P["leg"].draw(canvas, (fx - 44 * s, hip_y), lL, s, flip)
    P["leg"].draw(canvas, (fx + 44 * s, hip_y), lR, s, flip)
    lean = pose.get("lean", 0)
    P["torso"].draw(canvas, (fx, torso_top), -lean * 0.4, s, flip)
    shL = (fx - 78 * s, torso_top + 40 * s)
    shR = (fx + 78 * s, torso_top + 40 * s)
    neck = (fx, torso_top + 6 * s)
    P["head"].draw(canvas, neck, pose.get("head", 0) - lean * 0.3, s, flip)
    fl = face_layer(pal, mood, rage)
    fw = int(fl.size[0] * s); fh = int(fl.size[1] * s)
    fl2 = fl.resize((fw, fh), Image.LANCZOS)
    if flip:
        fl2 = fl2.transpose(Image.FLIP_LEFT_RIGHT)
    # head top-left = neck - pivot
    hx = neck[0] - P["head"].px * s
    hy = neck[1] - P["head"].py * s
    canvas.alpha_composite(fl2, (int(hx), int(hy)))
    # arms LAST so raised arms read beside the big head
    aL = pose.get("armL", 8); aR = pose.get("armR", -8)
    P["arm"].draw(canvas, shL, aL - lean * 0.2, s, flip)
    P["arm"].draw(canvas, shR, aR - lean * 0.2, s, flip)
    return {"neck": neck, "shL": shL, "shR": shR,
            "handL": (shL[0] + math.sin(math.radians(aL)) * 200 * s,
                      shL[1] + math.cos(math.radians(aL)) * 200 * s),
            "handR": (shR[0] + math.sin(math.radians(aR)) * 200 * s,
                      shR[1] + math.cos(math.radians(aR)) * 200 * s)}


# ============================================================ characters
SERGEY_PAL = dict(KID_PAL, skin=(255, 216, 180), hair=(52, 36, 28),
                  top=(38, 52, 92), pants=(44, 48, 66), shoes=(240, 240, 244),
                  accent=(238, 124, 44), eye=(96, 64, 42))
KING_PAL = dict(KID_PAL, skin=(255, 210, 170), hair=(40, 26, 52),
                top=(150, 96, 216), pants=(150, 96, 216), shoes=(255, 255, 255),
                accent=(200, 60, 60), eye=(70, 40, 90))


def sergey_parts():
    return chibi_parts(SERGEY_PAL, "spiky", "vest")


def king_parts():
    return chibi_parts(KING_PAL, "cap")


def draw_sergey(canvas, P, feet, scale=1.0, pose=None, flip=False, mood="smile"):
    a = draw_chibi(canvas, P, SERGEY_PAL, feet, scale, pose, flip, mood)
    # cheek bandage (signature) on the viewer-left cheek, under the eye
    s = scale
    neck = a["neck"]
    py = P["head"].py
    head_top = neck[1] - py * s
    ey_c = head_top + (30 + HEAD_H * SS * 0.48) * s
    d = ImageDraw.Draw(canvas)
    sgn = -1 if not flip else 1
    bx = neck[0] + sgn * HEAD_W * SS * 0.30 * s
    by = ey_c + 44 * s
    d.rounded_rectangle([bx - 27 * s, by - 12 * s, bx + 27 * s, by + 12 * s], radius=8 * s,
                        fill=(240, 220, 190, 255), outline=OUT, width=max(2, int(4 * s)))
    return a


def draw_king(canvas, P, feet, scale=1.0, pose=None, flip=False, mood="smug", rage=0.0):
    a = draw_chibi(canvas, P, KING_PAL, feet, scale, pose, flip, mood, rage)
    s = scale
    neck = a["neck"]
    py = P["head"].py
    hy = neck[1] - py * s + 30 * s   # head ellipse top in canvas
    cx = neck[0]
    # crown
    cw, ch = 230 * s, 110 * s
    cy = hy - 6 * s
    d = ImageDraw.Draw(canvas)
    pts = [(cx - cw / 2, cy), (cx - cw / 2, cy - ch * 0.55), (cx - cw * 0.25, cy - ch * 0.25),
           (cx, cy - ch), (cx + cw * 0.25, cy - ch * 0.25), (cx + cw / 2, cy - ch * 0.55),
           (cx + cw / 2, cy)]
    d.polygon(pts, fill=(255, 205, 60, 255), outline=OUT, width=max(3, int(6 * s)))
    for i, cc in enumerate(((235, 70, 70), (70, 130, 235), (90, 210, 90))):
        jx = cx + (i - 1) * cw * 0.28
        d.ellipse([jx - 9 * s, cy - ch * 0.42, jx + 9 * s, cy - ch * 0.42 + 18 * s], fill=cc,
                  outline=OUT, width=max(2, int(3 * s)))
    # sunglasses
    ey = hy + (HEAD_H * SS * 0.48) * s
    for sx in (-1, 1):
        exx = cx + sx * HEAD_W * SS * 0.21 * s
        d.rounded_rectangle([exx - 72 * s, ey - 46 * s, exx + 72 * s, ey + 42 * s],
                            radius=22 * s, fill=(18, 18, 24, 255), outline=OUT,
                            width=max(2, int(6 * s)))
        d.line([exx - 44 * s, ey - 26 * s, exx - 12 * s, ey + 10 * s],
               fill=(255, 255, 255, 90), width=max(2, int(10 * s)))
    d.line([cx - HEAD_W * SS * 0.21 * s + 70 * s, ey - 10 * s,
            cx + HEAD_W * SS * 0.21 * s - 70 * s, ey - 10 * s],
           fill=OUT, width=max(3, int(10 * s)))
    return a


# ============================================================ aura effect
def aura_layer(w, h, color, seed=0, spikes=22, jitter=0.35, inner=0.62):
    """Jagged flame-ish aura blob, alpha gradient center->edge."""
    import random
    img = layer(w, h)
    d = ImageDraw.Draw(img)
    cx, cy = w // 2, int(h * 0.55)
    rng = random.Random(seed)
    pts = []
    for i in range(spikes):
        a = i / spikes * math.pi * 2
        base = min(w, h) * 0.46
        rr = base * (inner + rng.uniform(0, jitter) + (0.12 if i % 2 == 0 else 0))
        pts.append((cx + math.cos(a) * rr * (w / min(w, h)),
                    cy + math.sin(a) * rr * (h / min(w, h)) * 1.05))
    d.polygon(pts, fill=color + (150,))
    img = img.filter(ImageFilter.GaussianBlur(14))
    # soft halo behind
    halo = radial_img(w, h, color + (70,), color + (0,), cx=0.5, cy=0.55, rx=0.5, ry=0.52)
    out = layer(w, h)
    out.alpha_composite(halo)
    out.alpha_composite(img)
    return out


def confetti(world, t, cx, cy, spread=500, n=26, seed=3, dur=1.2):
    import random
    rng = random.Random(seed)
    d = ImageDraw.Draw(world)
    cols = [(255, 90, 90), (90, 200, 255), (255, 220, 90), (150, 255, 140), (230, 130, 255)]
    for i in range(n):
        p = clamp(t / dur)
        a = rng.uniform(0, math.pi * 2)
        sp = rng.uniform(0.3, 1.0) * spread
        x = cx + math.cos(a) * sp * p
        y = cy + math.sin(a) * sp * p * 0.7 + 320 * p * p
        s = rng.randint(8, 16) * max(0.2, 1 - p * 0.5)
        c = cols[i % len(cols)]
        d.rectangle([x - s, y - s * 0.5, x + s, y + s * 0.5], fill=c + (int(230 * (1 - p * 0.6)),))


def sparkles(world, t, cx, cy, r=200, n=8, seed=5):
    import random
    d = ImageDraw.Draw(world)
    for i in range(n):
        rng = random.Random(seed * 100 + i + int(t * 3))
        a = rng.uniform(0, math.pi * 2)
        rr = rng.uniform(0.4, 1.0) * r
        x, y = cx + math.cos(a) * rr, cy + math.sin(a) * rr
        s = rng.uniform(6, 14)
        al = int(180 * (0.5 + 0.5 * math.sin(t * 6 + i)))
        d.polygon([(x, y - s), (x + s * 0.4, y - s * 0.4), (x + s, y), (x + s * 0.4, y + s * 0.4),
                   (x, y + s), (x - s * 0.4, y + s * 0.4), (x - s, y), (x - s * 0.4, y - s * 0.4)],
                  fill=(255, 255, 220, al))
