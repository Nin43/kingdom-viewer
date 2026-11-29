# -*- coding: utf-8 -*-
"""Сборка видео: страницы из манифеста + мягкое перетекание между страницами."""
import json
import os
import subprocess
import sys
import tempfile

import imageio_ffmpeg

FF = imageio_ffmpeg.get_ffmpeg_exe()


def concat_video(manifest="out/rollcall.json", out="out/rollcall.mp4", fps=30, crf=20):
    m = json.load(open(manifest, encoding="utf-8"))
    pages = m["pages"]
    with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False,
                                     encoding="utf-8") as fh:
        for p in pages:
            fh.write(f"file '{os.path.abspath(p['file'])}'\n")
            fh.write(f"duration {p['dur']}\n")
        fh.write(f"file '{os.path.abspath(pages[-1]['file'])}\n")
        listing = fh.name
    cmd = [FF, "-y", "-hide_banner", "-loglevel", "error",
           "-f", "concat", "-safe", "0", "-i", listing,
           "-vf", f"fps={fps},format=yuv420p",
           "-c:v", "libx264", "-preset", "medium", "-crf", str(crf),
           "-movflags", "+faststart", out]
    subprocess.run(cmd, check=True)
    os.unlink(listing)
    return out


def xfade(manifest="out/rollcall.json", src="out/rollcall_raw.mp4",
          out="out/rollcall.mp4", fps=30, dur=0.35, crf=20):
    """плавные переходы по стыкам страниц"""
    m = json.load(open(manifest, encoding="utf-8"))
    durs = [p["dur"] for p in m["pages"]]
    # вход: длительности без перекрытий; xfade съедает по dur на каждом стыке
    total = sum(durs) - dur * (len(durs) - 1)
    inputs = ["-i", src]
    filt = []
    # режем исходник на отрезки по длительностям и склеиваем с xfade
    acc = 0.0
    segs = []
    for i, d in enumerate(durs):
        segs.append((acc, d))
        acc += d
    for i, (t0, d) in enumerate(segs):
        inputs += ["-ss", f"{t0:.3f}", "-t", f"{d:.3f}", "-i", src]
    # первый вход — 0-й сегмент
    prev = "[1:v]"
    for i in range(1, len(segs)):
        lbl = f"[v{i}]"
        off = sum(durs[:i]) - dur * i
        filt.append(f"{prev}[{i+1}:v]xfade=transition=fade:duration={dur}:offset={max(0.0, off):.3f}{lbl}")
        prev = lbl
    fc = ";".join(filt)
    cmd = [FF, "-y", "-hide_banner", "-loglevel", "error"] + inputs + [
        "-filter_complex", fc, "-map", prev,
        "-r", str(fps), "-c:v", "libx264", "-preset", "medium", "-crf", str(crf),
        "-pix_fmt", "yuv420p", "-movflags", "+faststart", out]
    subprocess.run(cmd, check=True)
    return out


if __name__ == "__main__":
    concat_video(out="out/rollcall_raw.mp4")
    xfade()
    os.unlink("out/rollcall_raw.mp4")
    print("ok")
