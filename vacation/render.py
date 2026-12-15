"""Render: frames -> ffmpeg pipe (video_only.mp4) -> mux with mix.wav -> salary_nin.mp4
Modes:
  (no args)          full render + mux
  --preview t,...    render single frames at given seconds to prev_<t>.jpg
  --shots            one QA frame per part (2s per part, synthetic timing) to qa/shots/*.jpg
"""
import json, math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw
import imageio_ffmpeg

from art import *
import scenes

BASE = os.path.dirname(os.path.abspath(__file__))
FF = imageio_ffmpeg.get_ffmpeg_exe()

def load_timing():
    return json.load(open(os.path.join(BASE, "timing.json")))

class AnimState:
    def __init__(s):
        s.arms = {}
        s.prev_part = None

    def update(s, part, dt):
        gest = part.get("gest", {})
        targets = {}
        for k in ("nin_l", "nin_r", "boss_l", "boss_r"):
            v = gest.get(k)
            targets[k] = 10.0 if (v is None or v == "phone") else float(v)
        if s.prev_part is not part:
            s.prev_part = id(part)
        for k, tv in targets.items():
            cur = s.arms.get(k, 10.0)
            s.arms[k] = cur + (tv - cur) * min(1.0, dt * 7.0)
        return s.arms

def mouth_states(phrase, lt, part):
    spk = part["spk"]
    res = {"nin": 0, "boss": 0, "land": 0}
    if spk in res:
        env = phrase["env"]
        i = min(len(env) - 1, max(0, int(lt * FPS)))
        e = env[i]
        if e < 0.05:
            st = 0
        else:
            lvl = 2 if e < 0.16 else (3 if e < 0.40 else 4)
            # pulse at ~6Hz so the mouth visibly flaps even in steady-volume speech
            st = lvl if (i // 2) % 2 == 0 else max(1, lvl - 1)
        res[spk] = st
    return res

def find_phrase(phrases, t):
    for ph in phrases:
        if ph["t0"] <= t < ph["t0"] + ph["dur"]:
            return ph, t - ph["t0"]
    return None, 0.0

def find_part(phrase, lt):
    for p in phrase["parts"]:
        if p["t0"] - phrase["t0"] - 0.0001 <= lt < p["t0"] - phrase["t0"] + p["dur"]:
            return p, lt - (p["t0"] - phrase["t0"])
    return phrase["parts"][-1], lt

def draw_banner(d, part):
    banner = part.get("banner")
    if not banner:
        return
    style = part.get("bstyle", "black")
    if style == "red":
        d.rounded_rectangle([S(30), S(84), S(690), S(158)], radius=S(20), fill=ORANGE, outline=INK, width=S(4))
        fnt = fit_font(d, banner, S(600), 34, floor=20)
        ctext(d, S(360), S(122), banner, fnt, WHITE)
    else:
        fnt = fit_font(d, banner, S(688), 44, floor=24)
        ctext(d, S(360), S(122), banner, fnt, INK)

def draw_bubble(d, part):
    bub = part.get("bubble")
    if not bub:
        return
    fnt = fit_font(d, bub, S(560), 34, floor=20)
    tw = text_w(d, bub, fnt)
    w = tw + S(80)
    cx = S(360)
    d.rounded_rectangle([cx - w // 2, S(420), cx + w // 2, S(516)], radius=S(24),
                        fill=WHITE, outline=INK, width=S(4))
    ctext(d, cx, S(468), bub, fnt, INK)

def draw_subtitle(d, part, phrase_prog):
    text = part["text"]
    size = 32
    fnt = F(S(size))
    lines = wrapn(d, text, fnt, S(660))
    while len(lines) > 2 and size > 18:
        size -= 2
        fnt = F(S(size))
        lines = wrapn(d, text, fnt, S(660))
    if len(lines) > 2:  # extremely long: keep last resort 2-line
        lines = wrap2(d, text, fnt, S(660))
    lh = S(size + 18)
    y0 = S(1150) - lh * len(lines) + lh // 2
    for i, ln in enumerate(lines):
        ctext(d, S(360), y0 + lh * i, ln, fnt, INK)
    # progress underline
    wmax = 240
    d.rectangle([S(40), S(1230), S(40 + int(wmax * phrase_prog)), S(1237)], fill=ORANGE)

def draw_watermark(d):
    ctext(d, S(360), S(64), "NIN", F(S(24)), GRAY)

def hold_part(phrases, t):
    """Scene to show in gaps: previous phrase's last part (first part before start,
    last part after the end => end hold)."""
    prev = None
    for q in phrases:
        if q["t0"] + q["dur"] <= t + 1e-6:
            prev = q
        elif q["t0"] > t:
            break
    if prev is None:
        return phrases[0]["parts"][0]
    return prev["parts"][-1]

END_HOLD = 2.2   # silent hold on last frame (no CTA)

def render_frame(t, timing, state):
    img = Image.new("RGBA", (DW, DH), WHITE + (255,))
    d = ImageDraw.Draw(img)
    phrases = timing["phrases"]
    ph, lt = find_phrase(phrases, t)
    tick = int(t * FPS)
    if ph is not None:
        part, plt = find_part(ph, lt)
        arms = state.update(part, 1.0 / FPS)
        mouths = mouth_states(ph, lt, part)
        scenes.draw(img, d, part, mouths, arms, tick=tick)
        draw_banner(d, part)
        draw_bubble(d, part)
        draw_subtitle(d, part, min(1.0, lt / max(0.01, ph["dur"])))
    elif phrases:
        part = hold_part(phrases, t)
        arms = state.update(part, 1.0 / FPS)
        scenes.draw(img, d, part, {"nin": 0, "boss": 0, "land": 0}, arms, tick=tick)
        draw_banner(d, part)
        draw_subtitle(d, part, 1.0)
    draw_watermark(d)
    return img

def main_full():
    timing = load_timing()
    total = timing["duration"]
    n = int(round((total + END_HOLD) * FPS))
    state = AnimState()
    vpath = os.path.join(BASE, "video_only.mp4")
    cmd = [FF, "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
           "-r", str(FPS), "-i", "-",
           "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p",
           "-movflags", "+faststart", vpath]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(n):
        t = i / FPS
        img = render_frame(t, timing, state).resize((W, H), Image.LANCZOS).convert("RGB")
        proc.stdin.write(img.tobytes())
        if i % (FPS * 5) == 0:
            print(f"frame {i}/{n} ({100*i//n}%)", flush=True)
    proc.stdin.close()
    proc.wait()
    # mux + bt709
    out = os.path.join(BASE, "vacation_nin.mp4")
    subprocess.run([FF, "-y", "-i", vpath, "-i", os.path.join(BASE, "mix.wav"),
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "160k",
                    "-bsf:v", "h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1",
                    out], check=True, capture_output=True)
    print("done:", out)

def main_preview(times):
    timing = load_timing()
    state = AnimState()
    # fast-forward arm state
    for t in times:
        img = render_frame(t, timing, state).resize((W, H), Image.LANCZOS).convert("RGB")
        name = os.path.join(BASE, f"prev_{t}.jpg")
        img.save(name, quality=88)
        print("saved", name)

def main_shots():
    """QA: render 2nd frame of every part using phrases.json with synthetic 2s parts."""
    os.makedirs(os.path.join(BASE, "qa", "shots"), exist_ok=True)
    phr = json.load(open(os.path.join(BASE, "phrases.json")))["phrases"]
    timing = {"phrases": []}
    t = 0.0
    for ph in phr:
        dur = len(ph["parts"]) * 2.0
        parts = []
        for i, p in enumerate(ph["parts"]):
            q = dict(p); q["t0"] = t + i * 2.0; q["dur"] = 2.0
            parts.append(q)
        timing["phrases"].append({"id": ph["id"], "t0": t, "dur": dur,
                                  "env": [0.7] * int(dur * FPS), "parts": parts})
        t += dur + 0.5
    state = AnimState()
    for ph in timing["phrases"]:
        for pi, p in enumerate(ph["parts"]):
            tt = p["t0"] + 0.8
            img = render_frame(tt, timing, state).resize((W, H), Image.LANCZOS).convert("RGB")
            shot = p["shot"]
            name = os.path.join(BASE, "qa", "shots", f"{ph['id']}_{pi}_{shot}.jpg")
            img.save(name, quality=85)
    print("shots rendered")

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--preview":
        main_preview([float(x) for x in sys.argv[2].split(",")])
    elif len(sys.argv) > 1 and sys.argv[1] == "--shots":
        main_shots()
    else:
        main_full()
