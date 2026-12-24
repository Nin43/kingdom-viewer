"""Minimal stickman-animation engine: canvas, fonts, silhouette shapes.
720x1280 @ SS=2 supersampling. Style: white bg, ink outlines, orange accent."""
import math
from PIL import Image, ImageDraw, ImageFont, ImageFilter

SS = 2
W, H = 720, 1280
DW, DH = W * SS, H * SS
FPS = 24

INK    = (26, 26, 32)
GRAY   = (150, 150, 160)
PROP   = (243, 243, 246)
PROP_EDGE = (178, 178, 188)
ORANGE = (255, 110, 30)
NAVY   = (30, 42, 74)
VIOLET = (150, 96, 216)
WHITE  = (255, 255, 255)
GREEN  = (70, 200, 110)
# pastel prop palette (ref5-style detailed rooms)
SAGE    = (184, 207, 198)   # cabinets / sofa
SAGE_D  = (150, 178, 166)   # darker sage edges
SKYBLUE = (214, 232, 238)   # window panes
BLDG    = (165, 188, 203)   # city buildings in window
CREAM   = (247, 239, 227)   # counters / shelves / floor band
FLOORB  = (250, 242, 230)   # floor band
KETTLEY = (242, 185, 59)    # yellow kettle
YELLOW  = (240, 195, 60)    # yellow signs / banners
SALMON  = (232, 106, 94)    # red boxes / calendar top / roofs
LEAF    = (126, 166, 158)   # plant leaves
LEAF_D  = (105, 148, 139)
BEAK    = (242, 153, 42)    # goose beak / feet
HEART   = (232, 106, 94)
BOOKS   = [(232, 106, 94), (240, 195, 60), (126, 166, 158),
           (165, 188, 203), (255, 255, 255), (184, 207, 198)]

FDIR = "/usr/share/fonts/truetype/dejavu/"
_fc = {}

def F(sz, bold=True):
    key = (sz, bold)
    if key not in _fc:
        _fc[key] = ImageFont.truetype(FDIR + ("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"), sz)
    return _fc[key]

def S(v):
    return int(round(v * SS))

def ctext(d, cx, cy, text, font, fill=INK, anchor="mm"):
    d.text((cx, cy), text, font=font, fill=fill, anchor=anchor)

def text_w(d, text, font):
    b = d.textbbox((0, 0), text, font=font)
    return b[2] - b[0]

def capsule_pts(p0, p1, w):
    (x0, y0), (x1, y1) = p0, p1
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy) or 1.0
    r = w / 2.0
    a0 = math.atan2(dy, dx)
    pts = []
    for i in range(10):
        a = a0 - math.pi / 2 + i * math.pi / 9
        pts.append((x1 + r * math.cos(a), y1 + r * math.sin(a)))
    a1 = a0 + math.pi
    for i in range(10):
        a = a1 - math.pi / 2 + i * math.pi / 9
        pts.append((x0 + r * math.cos(a), y0 + r * math.sin(a)))
    return pts

def silhouette(shapes, outline=9):
    """shapes: list of ('poly',pts) / ('ellipse',box) / ('rrect',(box,r)).
    Returns (RGBA image, x0, y0): white union fill with INK outline of ~outline px."""
    xs, ys = [], []
    for kind, v in shapes:
        if kind == "poly":
            for x, y in v:
                xs.append(x); ys.append(y)
        elif kind == "ellipse":
            xs += [v[0], v[2]]; ys += [v[1], v[3]]
        else:
            (bx0, by0, bx1, by1), _r = v
            xs += [bx0, bx1]; ys += [by0, by1]
    pad = outline + 8
    x0, y0 = int(min(xs)) - pad, int(min(ys)) - pad
    x1, y1 = int(max(xs)) + pad, int(max(ys)) + pad
    w, h = max(1, x1 - x0), max(1, y1 - y0)
    fill = Image.new("L", (w, h), 0)
    fd = ImageDraw.Draw(fill)
    for kind, v in shapes:
        if kind == "poly":
            fd.polygon([(x - x0, y - y0) for x, y in v], fill=255)
        elif kind == "ellipse":
            fd.ellipse([v[0] - x0, v[1] - y0, v[2] - x0, v[3] - y0], fill=255)
        else:
            (bx0, by0, bx1, by1), r = v
            fd.rounded_rectangle([bx0 - x0, by0 - y0, bx1 - x0, by1 - y0], radius=r, fill=255)
    border = fill.filter(ImageFilter.MaxFilter(outline * 2 + 1))
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    out.paste(Image.new("RGBA", (w, h), INK + (255,)), (0, 0), border)
    out.paste(Image.new("RGBA", (w, h), WHITE + (255,)), (0, 0), fill)
    return out, x0, y0

def fit_font(d, text, maxw, size, floor=16, bold=True):
    """Largest F() size <= size so text fits maxw."""
    while size > floor and text_w(d, text, F(S(size), bold)) > maxw:
        size -= 1
    return F(S(size), bold)

def wrapn(d, text, font, maxw):
    """Greedy wrap to N lines fitting maxw."""
    words = text.split()
    lines, cur = [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if cur and text_w(d, t, font) > maxw:
            lines.append(cur); cur = w
        else:
            cur = t
    if cur:
        lines.append(cur)
    return lines

def wrap2(d, text, font, maxw):
    """Wrap text to at most 2 lines; returns list of lines."""
    words = text.split()
    if text_w(d, text, font) <= maxw:
        return [text]
    best = None
    for i in range(1, len(words)):
        l1 = " ".join(words[:i]); l2 = " ".join(words[i:])
        w1, w2 = text_w(d, l1, font), text_w(d, l2, font)
        if w1 <= maxw and w2 <= maxw:
            score = abs(w1 - w2)
            if best is None or score < best[0]:
                best = (score, [l1, l2])
    if best:
        return best[1]
    # fallback: hard split in the middle
    mid = len(words) // 2
    return [" ".join(words[:mid]), " ".join(words[mid:])]
