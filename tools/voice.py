# -*- coding: utf-8 -*-
"""Озвучка 2-й серии: раскладываем голос по блокам и собираем финальный ролик."""
import json
import os
import subprocess
import tempfile

import imageio_ffmpeg

FF = imageio_ffmpeg.get_ffmpeg_exe()
FPS = 30


def dur(path):
    r = subprocess.run([FF, "-i", path], capture_output=True, text=True)
    for l in r.stderr.split("\n"):
        if "Duration" in l:
            d = l.split("Duration:")[1].split(",")[0].strip()
            h, m, s = d.split(":")
            return int(h) * 3600 + int(m) * 60 + float(s)
    return 0.0


def pad_slides(manifest, dst, lead=1.2, tail=0.8):
    """слайды: первый держим дольше под голос"""
    m = json.load(open(manifest, encoding="utf-8"))
    pages = [dict(p) for p in m["pages"]]
    pages[0]["dur"] = max(pages[0]["dur"], lead)
    pages[-1]["dur"] = max(pages[-1]["dur"], tail)
    with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False,
                                     encoding="utf-8") as fh:
        for p in pages:
            fh.write(f"file '{os.path.abspath(p['file'])}'\n")
            fh.write(f"duration {p['dur']}\n")
        fh.write(f"file '{os.path.abspath(pages[-1]['file'])}'\n")
        listing = fh.name
    subprocess.run([FF, "-y", "-hide_banner", "-loglevel", "error",
                    "-f", "concat", "-safe", "0", "-i", listing,
                    "-vf", f"fps={FPS},format=yuv420p", "-an",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "21",
                    dst], check=True)
    os.unlink(listing)
    return dst


def build_audio(paths, dst, atimes, total):
    """кладём голосовые фрагменты на пустую дорожку"""
    inputs = []
    filt = []
    labels = []
    for i, (p, t) in enumerate(zip(paths, atimes)):
        inputs += ["-i", p]
        ms = int(t * 1000)
        filt.append(f"[{i}:a]adelay={ms}|{ms},volume=1.15[a{i}]")
        labels.append(f"[a{i}]")
    filt.append("".join(labels) +
                f"amix=inputs={len(labels)}:normalize=0:dropout_transition=0[mix]")
    filt.append(f"[mix]apad=whole_dur={total}[out]")
    cmd = [FF, "-y", "-hide_banner", "-loglevel", "error"] + inputs + [
        "-filter_complex", ";".join(filt), "-map", "[out]",
        "-c:a", "aac", "-b:a", "160k", "-ar", "48000", dst]
    subprocess.run(cmd, check=True)
    return dst


def mux(video, audio, dst):
    subprocess.run([FF, "-y", "-hide_banner", "-loglevel", "error",
                    "-i", video, "-i", audio,
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "160k",
                    "-shortest", "-movflags", "+faststart", dst], check=True)
    print("готово:", dst, round(os.path.getsize(dst) / 1048576, 1), "МБ")
    return dst
