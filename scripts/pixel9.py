# -*- coding: utf-8 -*-
"""pixel9.py — pixel-art game assets for the "Ферма деда" reel (v9).
Logical canvas units; assets saved at LOG*PX pixels (PX=3 -> chunky pixels).
Heroes: NIN (yellow jacket, black spiky hair) + Серебряная (silver twin-tails).
"""
import os, json
from PIL import Image, ImageDraw

PX = 3
OUT = "work/assets9"
os.makedirs(OUT, exist_ok=True)

# ---------------- palette ----------------
C = dict(
    sky=(124,196,255), sky2=(158,214,255), cloud=(255,255,255),
    hill=(98,182,110), hill_d=(76,152,92),
    grass=(112,202,112), grass_d=(86,168,94), grass_dead=(150,150,96), grass_dead_d=(122,122,80),
    soil=(166,118,82), soil_d=(134,92,64),
    weed=(136,142,84), weed_d=(108,114,66),
    wood=(172,120,78), wood_d=(128,88,58), wood_dark=(96,66,44),
    roof=(196,86,76), roof_d=(150,64,58), roof_broken=(126,78,72),
    wall=(238,214,176), wall_d=(210,186,150),
    skin=(255,217,178), skin_d=(232,188,150),
    hair=(38,32,50), hair_d=(24,20,34),
    jacket=(255,205,62), jacket_d=(228,178,48), stripe=(38,32,50),
    navy=(52,62,116), navy_d=(40,48,92),
    red=(232,84,72), red_d=(196,64,56),
    white=(250,250,250), black=(24,18,32),
    eye_b=(56,38,28), glint=(255,255,255),
    silver_h=(236,240,248), silver_h_d=(198,206,222),
    violet=(158,112,226), violet_d=(120,82,186),
    window=(255,224,130), window_d=(255,190,90),
    night=(26,30,64), night2=(40,46,92), star=(255,255,220), moon=(250,244,200),
    glow=(196,150,255), glow2=(150,110,230),
    sepia_bg=(214,188,150), sepia_d=(168,140,104),
    hud=(28,24,44), hud2=(48,42,72), gold=(255,214,80), pink=(255,110,150),
)

def R(d, x, y, w, h, c):
    d.rectangle([x, y, x+w-1, y+h-1], fill=c)

def save(img, name):
    img = img.resize((img.width*PX, img.height*PX), Image.NEAREST)
    img.save(f"{OUT}/{name}.png")
    return name

# ---------------- NIN (pixel hero) ----------------
def draw_nin(d, x, y, pose="idle", f=0):
    """32x48 grid character at (x,y) top-left."""
    # legs / shoes (per-pose)
    if pose == "walk":
        leg_spread = [0, 2, 0, -2][f % 4]
    else:
        leg_spread = 0
    R(d, x+11+leg_spread, y+33, 4, 6, C["skin"])
    R(d, x+17-leg_spread, y+33, 4, 6, C["skin"])
    R(d, x+9+leg_spread, y+39, 7, 3, C["red"])
    R(d, x+16-leg_spread, y+39, 7, 3, C["red"])
    # shorts
    R(d, x+10, y+28, 12, 5, C["navy"])
    R(d, x+15, y+28, 2, 5, C["navy_d"])
    # torso / jacket
    R(d, x+9, y+18, 14, 10, C["jacket"])
    R(d, x+9, y+18, 14, 2, C["jacket_d"])
    R(d, x+13, y+18, 2, 10, C["stripe"])   # zipper stripe
    R(d, x+18, y+18, 2, 10, C["stripe"])
    R(d, x+9, y+24, 14, 1, C["jacket_d"])
    # arms (pose)
    if pose == "dig":
        R(d, x+5, y+18, 4, 9, C["jacket"]); R(d, x+5, y+27, 4, 3, C["skin"])
        R(d, x+23, y+20, 4, 6, C["jacket"]); R(d, x+23, y+26, 4, 3, C["skin"])
        # shovel
        R(d, x+27, y+14, 2, 18, C["wood_d"])
        R(d, x+25, y+31, 6, 6, C["silver_h_d"])
    elif pose == "lantern":
        R(d, x+5, y+18, 4, 8, C["jacket"]); R(d, x+5, y+26, 4, 3, C["skin"])
        R(d, x+23, y+12, 4, 8, C["jacket"]); R(d, x+23, y+10, 4, 3, C["skin"])
        R(d, x+26, y+8, 4, 5, C["gold"]); R(d, x+25, y+7, 6, 2, C["wood_dark"])
    elif pose == "happy":
        R(d, x+3, y+12, 4, 8, C["jacket"]); R(d, x+3, y+10, 4, 3, C["skin"])
        R(d, x+25, y+12, 4, 8, C["jacket"]); R(d, x+25, y+10, 4, 3, C["skin"])
    else:  # idle
        bob = 1 if f % 2 else 0
        R(d, x+5, y+18+bob, 4, 9, C["jacket"]); R(d, x+5, y+27+bob, 4, 3, C["skin"])
        R(d, x+23, y+18+bob, 4, 9, C["jacket"]); R(d, x+23, y+27+bob, 4, 3, C["skin"])
    # head
    R(d, x+9, y+8, 14, 10, C["skin"])
    R(d, x+9, y+16, 14, 2, C["skin_d"])
    # hair: cap + spikes
    R(d, x+8, y+3, 16, 6, C["hair"])
    R(d, x+8, y+7, 3, 4, C["hair"]); R(d, x+21, y+7, 3, 4, C["hair"])
    for i, (sx, sw, sh) in enumerate([(8,3,3),(11,3,5),(14,3,6),(17,3,5),(20,3,3)]):
        R(d, x+sx, y+3-sh+3, sw, sh, C["hair"])
    R(d, x+12, y+2, 2, 3, C["hair"]); R(d, x+18, y+2, 2, 3, C["hair"])
    # eyes: big game eyes
    R(d, x+11, y+11, 3, 3, C["eye_b"])
    R(d, x+18, y+11, 3, 3, C["eye_b"])
    R(d, x+11, y+11, 1, 1, C["glint"]); R(d, x+18, y+11, 1, 1, C["glint"])
    # brows / mouth
    R(d, x+11, y+9, 3, 1, C["hair"]); R(d, x+18, y+9, 3, 1, C["hair"])
    R(d, x+15, y+15, 2, 1, C["hair_d"])

def draw_silver(d, x, y, pose="float", f=0):
    """30x44 pixel Серебряная at (x,y)."""
    bob = f % 2
    # glow aura
    R(d, x+4, y+16+bob, 22, 16, C["glow"])
    # legs
    R(d, x+11, y+31+bob, 3, 7, C["black"]); R(d, x+16, y+31+bob, 3, 7, C["black"])
    # dress
    R(d, x+8, y+18+bob, 14, 13, C["white"])
    R(d, x+8, y+22+bob, 14, 2, C["black"])
    R(d, x+13, y+18+bob, 4, 3, C["silver_h_d"])
    # arms
    R(d, x+5, y+19+bob, 3, 7, C["white"]); R(d, x+22, y+19+bob, 3, 7, C["white"])
    # head
    R(d, x+9, y+8+bob, 12, 10, C["skin"])
    # hair bob + tails
    R(d, x+8, y+3+bob, 14, 6, C["silver_h"])
    R(d, x+8, y+7+bob, 3, 5, C["silver_h"]); R(d, x+19, y+7+bob, 3, 5, C["silver_h"])
    R(d, x+6, y+9+bob, 3, 8, C["silver_h_d"]); R(d, x+21, y+9+bob, 3, 8, C["silver_h_d"])
    R(d, x+6, y+9+bob, 3, 2, C["black"]); R(d, x+21, y+9+bob, 3, 2, C["black"])
    # eyes violet
    R(d, x+11, y+11+bob, 3, 3, C["violet"])
    R(d, x+16, y+11+bob, 3, 3, C["violet"])
    R(d, x+11, y+11+bob, 1, 1, C["glint"]); R(d, x+16, y+11+bob, 1, 1, C["glint"])
    R(d, x+13, y+15+bob, 4, 1, C["hair_d"])  # smile

# ---------------- scenes ----------------
def base_sky(d, w, h, state):
    if state == "night":
        R(d, 0, 0, w, h, C["night"])
        R(d, 0, 0, w, 60, C["night2"])
        import random
        rnd = random.Random(7)
        for _ in range(40):
            R(d, rnd.randrange(0, w), rnd.randrange(0, 160), 1, 1, C["star"])
        R(d, w-140, 40, 24, 24, C["moon"])
        R(d, w-134, 34, 14, 12, C["moon"])
    else:
        R(d, 0, 0, w, h, C["sky"])
        R(d, 0, 120, w, 60, C["sky2"])
        for cx, cy, cw in [(60,50,70),(300,80,56),(520,40,64),(420,130,48)]:
            R(d, cx, cy, cw, 16, C["cloud"]); R(d, cx+12, cy-10, cw-24, 12, C["cloud"])

def draw_tree(d, x, y, s=1, bare=False, night=False):
    trunk = C["wood_dark"] if night else C["wood"]
    R(d, x+12*s, y+30*s, 8*s, 26*s, trunk)
    if bare:
        R(d, x+6*s, y+18*s, 4*s, 14*s, trunk); R(d, x+22*s, y+16*s, 4*s, 16*s, trunk)
    else:
        leaf = (60,120,90) if night else C["hill_d"]
        leaf2 = (78,150,102) if night else C["hill"]
        R(d, x+2*s, y+6*s, 28*s, 26*s, leaf)
        R(d, x+8*s, y, 16*s, 12*s, leaf2)
        R(d, x+2*s, y+12*s, 8*s, 10*s, leaf2)

def draw_house(d, x, y, state):
    night = state == "night"
    wall = (150,132,116) if night else C["wall"]
    roof = (110,64,80) if night else C["roof"]
    # walls
    R(d, x, y+26, 130, 84, wall)
    R(d, x, y+26, 130, 4, C["wall_d"] if not night else (120,104,92))
    # roof
    for i in range(8):
        R(d, x-10+ i*3, y+18-i*2, 150- i*6, 4, roof if i%2==0 else (roof[0]-30, roof[1]-20, roof[2]-16))
    R(d, x-6, y+24, 142, 4, (roof[0]-40, roof[1]-26, roof[2]-22))
    # chimney
    R(d, x+96, y-2, 14, 24, (140,90,80) if not night else (90,60,70))
    # door + windows
    R(d, x+54, y+70, 22, 40, C["wood_dark"])
    R(d, x+58, y+76, 14, 28, (60,42,34) if not night else (36,28,30))
    win = C["window"] if night else (170,214,238)
    R(d, x+18, y+48, 22, 18, win)
    R(d, x+90, y+48, 22, 18, win)
    R(d, x+18, y+48, 22, 2, C["white"]); R(d, x+90, y+48, 22, 2, C["white"])
    R(d, x+28, y+48, 2, 18, C["wall_d"]); R(d, x+100, y+48, 2, 18, C["wall_d"])

def draw_barn(d, x, y, state):
    night = state == "night"
    fixed = state in ("restored",)
    wall = (120,80,90) if night else ((226,150,120) if fixed else (170,128,110))
    roof = (100,60,72) if night else ((210,92,80) if fixed else C["roof_broken"])
    R(d, x, y+30, 180, 100, wall)
    # roof (triangular steps)
    for i in range(10):
        R(d, x-8+i*3, y+22-i*2, 196-i*6, 4, roof)
    if not fixed:
        R(d, x+40, y+10, 30, 12, C["wood_dark"])   # hole in roof
        R(d, x+120, y+24, 24, 8, C["wood_dark"])
    # big door
    R(d, x+62, y+62, 56, 68, C["wood_dark"] if not night else (50,36,40))
    R(d, x+66, y+66, 20, 60, (120,84,58) if fixed else (84,60,44))
    R(d, x+92, y+66, 20, 60, (120,84,58) if fixed else (84,60,44))
    # window
    R(d, x+16, y+50, 20, 16, (255,232,160) if night else (150,120,110))

def draw_tractor(d, x, y, night=False):
    body = (150,60,56) if night else C["red"]
    R(d, x, y+12, 44, 18, body)
    R(d, x+26, y, 16, 14, body)
    R(d, x+28, y+2, 12, 8, (150,200,230) if not night else (90,110,150))
    R(d, x+6, y+26, 14, 14, C["black"]); R(d, x+6+3, y+26+3, 8, 8, C["wood"])
    R(d, x+30, y+30, 12, 12, C["black"]); R(d, x+30+3, y+30+3, 6, 6, C["wood"])
    R(d, x-8, y+18, 10, 4, C["wood_dark"])

def draw_chicken(d, x, y, f=0):
    b = f % 2
    R(d, x, y+b, 8, 6, C["white"])
    R(d, x+6, y-3+b, 4, 4, C["white"])
    R(d, x+8, y-2+b, 2, 1, C["gold"])
    R(d, x+1, y+6+b, 2, 2, C["red"])

def draw_sign(d, x, y, text_px=True):
    R(d, x+18, y+18, 4, 26, C["wood_dark"])
    R(d, x, y, 40, 22, C["wood"])
    R(d, x, y, 40, 2, C["wood_d"])
    R(d, x, y+20, 40, 2, C["wood_d"])

def draw_door_basement(d, x, y, glow=True):
    R(d, x-8, y-8, 84, 96, C["wood_dark"])
    R(d, x, y, 68, 88, (44,32,52))
    R(d, x+4, y+4, 60, 80, (30,22,42))
    if glow:
        R(d, x+4, y+72, 60, 12, C["glow"])
        R(d, x+10, y+66, 48, 8, C["glow2"])
    R(d, x+52, y+42, 6, 8, C["gold"])  # knob

def build_panorama(state, w=640, h=1138):
    img = Image.new("RGB", (w, h), C["grass"])
    d = ImageDraw.Draw(img)
    night = state == "night"
    base_sky(d, w, h, state)
    # hills
    R(d, 0, 200, w, 60, (64,110,96) if night else C["hill"])
    R(d, 0, 240, w, 40, (48,88,76) if night else C["hill_d"])
    # ground
    g1 = (44,72,64) if night else (C["grass"] if state == "restored" else C["grass_dead"])
    g2 = (34,58,52) if night else (C["grass_d"] if state == "restored" else C["grass_dead_d"])
    R(d, 0, 280, w, h-280, g1)
    R(d, 0, 280, w, 12, g2)
    for gy in range(300, h, 26):
        R(d, 0, gy, w, 3, g2)
    # dirt path
    R(d, 250, 280, 90, h-280, (150,112,80) if not night else (90,72,60))
    R(d, 250, 280, 90, 4, (128,92,66) if not night else (72,58,50))
    # field soil rows
    for i in range(5):
        fy = 560 + i*74
        R(d, 60, fy, 200, 44, C["soil"] if not night else (92,70,58))
        R(d, 60, fy, 200, 4, C["soil_d"] if not night else (72,56,48))
        if state == "restored":
            for cx in range(70, 250, 24):
                R(d, cx, fy-8, 8, 8, (66,168,86) if not night else (46,110,64))
                R(d, cx+2, fy-14, 4, 8, (86,196,102) if not night else (56,130,76))
        elif state == "overgrown":
            for cx in range(70, 250, 18):
                R(d, cx, fy-10, 4, 12, C["weed"])
                R(d, cx+4, fy-14, 3, 16, C["weed_d"])
    if state == "restored":
        for i in range(4):
            fy = 560 + i*74
            R(d, 380, fy, 210, 40, C["soil"] if not night else (92,70,58))
            for cx in range(390, 580, 22):
                R(d, cx, fy-7, 7, 7, (240,180,60) if not night else (160,110,50))
    # buildings
    draw_house(d, 60, 150, state)
    draw_barn(d, 400, 130, state)
    # trees
    draw_tree(d, 560, 180, s=2, bare=(state=="overgrown"), night=night)
    draw_tree(d, 330, 210, s=1, bare=(state=="overgrown"), night=night)
    draw_tree(d, 10, 190, s=1, bare=(state=="overgrown"), night=night)
    # fence
    for fx in range(0, w, 26):
        R(d, fx, 300, 4, 22, C["wood"] if not night else (86,66,52))
    R(d, 0, 306, w, 3, C["wood_d"] if not night else (66,50,42))
    # extras
    if state == "overgrown":
        draw_sign(d, 320, 330)
        for i in range(10):
            R(d, 120+i*22, 470, 5, 18, C["weed"]); R(d, 122+i*22, 462, 3, 12, C["weed_d"])
    if state == "restored":
        draw_tractor(d, 350, 420)
        draw_chicken(d, 470, 350, 0); draw_chicken(d, 510, 360, 1); draw_chicken(d, 545, 345, 0)
        for cx in range(360, 620, 20):
            R(d, cx, 480, 4, 14, (200,120,140)); R(d, cx-2, 474, 8, 8, (240,160,180))
    if state == "night":
        draw_door_basement(d, 430, 210, glow=True)
        R(d, 70, 190, 18, 14, C["window"])  # house window lit (extra glow)
        R(d, 68, 188, 22, 2, C["window_d"])
    return img

def build_title_card(w=640, h=1138):
    """Sepia 'old photo' of the overgrown farm."""
    img = build_panorama("overgrown", w, h)
    d = ImageDraw.Draw(img)
    px = img.load()
    for yy in range(0, h, 2):
        for xx in range(0, w, 2):
            r, g, b = px[xx, yy]
            sr = min(255, int(r*0.42 + g*0.42 + b*0.12) + 84)
            sg = min(255, int(r*0.36 + g*0.38 + b*0.10) + 56)
            sb = min(255, int(r*0.28 + g*0.30 + b*0.12) + 30)
            for dy in (0, 1):
                for dx in (0, 1):
                    if xx+dx < w and yy+dy < h:
                        px[xx+dx, yy+dy] = (sr, sg, sb)
    R(d, 12, 12, w-24, 8, C["sepia_d"]); R(d, 12, h-22, w-24, 8, C["sepia_d"])
    R(d, 12, 12, 8, h-24, C["sepia_d"]); R(d, w-22, 12, 8, h-24, C["sepia_d"])
    return img

def draw_lika(d, x, y, pose="idle", f=0):
    """30x46 pixel Лика: black bob, blush, pink dress."""
    bob = 1 if (pose == "idle" and f % 2) else 0
    # legs/shoes
    R(d, x+11, y+32, 3, 7, C["skin"]); R(d, x+16, y+32, 3, 7, C["skin"])
    R(d, x+9, y+39, 6, 3, C["red"]); R(d, x+15, y+39, 6, 3, C["red"])
    # dress
    R(d, x+8, y+19+bob, 14, 13, C["pink"])
    R(d, x+6, y+28+bob, 18, 4, C["pink"])
    R(d, x+8, y+19+bob, 14, 2, (220,86,122))
    # crossbody strap
    R(d, x+9, y+19+bob, 2, 12, (220,86,122))
    R(d, x+17, y+26+bob, 5, 4, (240,120,150))
    # arms
    if pose == "wave":
        R(d, x+22, y+10, 3, 8, C["pink"]); R(d, x+22, y+7, 3, 4, C["skin"])
        R(d, x+5, y+20+bob, 3, 8, C["pink"]); R(d, x+5, y+28+bob, 3, 3, C["skin"])
    else:
        R(d, x+5, y+19+bob, 3, 8, C["pink"]); R(d, x+5, y+27+bob, 3, 3, C["skin"])
        R(d, x+22, y+19+bob, 3, 8, C["pink"]); R(d, x+22, y+27+bob, 3, 3, C["skin"])
    # head
    R(d, x+9, y+8+bob, 12, 10, C["skin"])
    # bob hair
    R(d, x+8, y+3+bob, 14, 6, C["hair"])
    R(d, x+8, y+7+bob, 3, 9, C["hair"]); R(d, x+19, y+7+bob, 3, 9, C["hair"])
    R(d, x+8, y+3+bob, 14, 2, C["hair_d"])
    # eyes
    R(d, x+11, y+11+bob, 3, 3, C["eye_b"]); R(d, x+16, y+11+bob, 3, 3, C["eye_b"])
    R(d, x+11, y+11+bob, 1, 1, C["glint"]); R(d, x+16, y+11+bob, 1, 1, C["glint"])
    # blush + smile
    R(d, x+9, y+14+bob, 2, 1, (255,150,160)); R(d, x+19, y+14+bob, 2, 1, (255,150,160))
    R(d, x+13, y+15+bob, 4, 1, C["hair_d"])

def draw_crop(d, x, y, stage=0):
    """Crops growth: 0 sprout, 1 mid, 2 golden."""
    if stage == 0:
        R(d, x, y+8, 3, 4, (66,168,86)); R(d, x+2, y+3, 2, 6, (86,196,102))
    elif stage == 1:
        R(d, x-1, y+4, 4, 8, (66,168,86)); R(d, x+2, y, 2, 8, (86,196,102))
        R(d, x+4, y+3, 3, 9, (76,182,94))
    else:
        R(d, x-1, y, 4, 12, (236,186,62)); R(d, x+3, y+2, 3, 10, (248,204,82))
        R(d, x-1, y, 4, 3, (255,226,120))

def build_portraits():
    # Nin face portrait (closeup crop of head)
    img = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    draw_nin(d, 16, 8, pose="happy", f=0)
    save(img.crop((16, 4, 48, 40)).resize((96, 108), Image.NEAREST), "face_nin")
    img2 = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    d2 = ImageDraw.Draw(img2)
    draw_silver(d2, 17, 10, f=0)
    save(img2.crop((17, 5, 47, 41)).resize((90, 108), Image.NEAREST), "face_silver")

def build_sprites():
    for pose in ("idle", "dig", "walk", "lantern", "happy"):
        for f in range(2 if pose in ("walk", "idle") else 1):
            img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
            d = ImageDraw.Draw(img)
            draw_nin(d, 0, 0, pose=pose, f=f)
            save(img, f"nin_{pose}{f}")
    for f in range(2):
        img = Image.new("RGBA", (30, 48), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        draw_silver(d, 0, 0, f=f)
        save(img, f"silver_float{f}")
    for pose in ("idle", "wave"):
        for f in range(2 if pose == "idle" else 1):
            img = Image.new("RGBA", (30, 46), (0, 0, 0, 0))
            d = ImageDraw.Draw(img)
            draw_lika(d, 0, 0, pose=pose, f=f)
            save(img, f"lika_{pose}{f}")
    for st in range(3):
        img = Image.new("RGBA", (12, 14), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        draw_crop(d, 4, 1, stage=st)
        save(img, f"crop{st}")

if __name__ == "__main__":
    build_sprites()
    save(build_panorama("overgrown"), "pan_overgrown")
    save(build_panorama("restored"), "pan_restored")
    save(build_panorama("night"), "pan_night")
    save(build_title_card(), "card_title")
    build_portraits()
    meta = {"px": PX, "sprites": [f[:-4] for f in sorted(os.listdir(OUT)) if f.endswith(".png")]}
    json.dump(meta, open(f"{OUT}/meta.json", "w"))
    print("assets:", len(meta["sprites"]))
