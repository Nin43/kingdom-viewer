# -*- coding: utf-8 -*-
"""Сборка полной 2-й серии из готовых блоков."""
import json
import os
import subprocess
import sys
import tempfile

import imageio_ffmpeg

FF = imageio_ffmpeg.get_ffmpeg_exe()
W, H, FPS = 720, 1280, 30


def norm(src, dst):
    cmd = [FF, "-y", "-hide_banner", "-loglevel", "error", "-i", src,
           "-vf", f"scale={W}:{H},fps={FPS},format=yuv420p",
           "-c:v", "libx264", "-preset", "medium", "-crf", "21",
           "-an", dst]
    subprocess.run(cmd, check=True)
    return dst


def slides_to_video(manifest, dst, key="pages"):
    m = json.load(open(manifest, encoding="utf-8"))
    pages = m[key]
    with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False,
                                     encoding="utf-8") as fh:
        for p in pages:
            fh.write(f"file '{os.path.abspath(p['file'])}'\n")
            fh.write(f"duration {p['dur']}\n")
        fh.write(f"file '{os.path.abspath(pages[-1]['file'])}'\n")
        listing = fh.name
    cmd = [FF, "-y", "-hide_banner", "-loglevel", "error",
           "-f", "concat", "-safe", "0", "-i", listing,
           "-vf", f"fps={FPS},format=yuv420p",
           "-c:v", "libx264", "-preset", "medium", "-crf", "21", "-an", dst]
    subprocess.run(cmd, check=True)
    os.unlink(listing)
    return dst


def speed(parts, dst, factor=3.0, fps=30):
    """склейка всех блоков и ускорение в factor раз"""
    tmp = dst.replace(".mp4", "_raw.mp4")
    with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False,
                                     encoding="utf-8") as fh:
        for p in parts:
            fh.write(f"file '{os.path.abspath(p)}'\n")
        listing = fh.name
    vf = f"setpts=PTS/{factor},fps={fps},format=yuv420p"
    cmd = [FF, "-y", "-hide_banner", "-loglevel", "error",
           "-f", "concat", "-safe", "0", "-i", listing,
           "-vf", vf, "-c:v", "libx264", "-preset", "medium", "-crf", "21",
           "-movflags", "+faststart", dst]
    subprocess.run(cmd, check=True)
    os.unlink(listing)
    print("готово:", dst, os.path.getsize(dst) // 1024 // 1024, "МБ")
    return dst


def concat(parts, dst):
    with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False,
                                     encoding="utf-8") as fh:
        for p in parts:
            fh.write(f"file '{os.path.abspath(p)}'\n")
        listing = fh.name
    cmd = [FF, "-y", "-hide_banner", "-loglevel", "error",
           "-f", "concat", "-safe", "0", "-i", listing,
           "-c:v", "libx264", "-preset", "medium", "-crf", "21",
           "-pix_fmt", "yuv420p", "-movflags", "+faststart", dst]
    subprocess.run(cmd, check=True)
    os.unlink(listing)
    print("готово:", dst, os.path.getsize(dst) // 1024 // 1024, "МБ")
    return dst


def probe(src):
    r = subprocess.run([FF, "-i", src], capture_output=True, text=True)
    for line in r.stderr.split("\n"):
        if "Duration" in line:
            return line.split("Duration:")[1].split(",")[0].strip()
    return "?"


def main():
    os.makedirs("out/build", exist_ok=True)
    seg = []
    if not os.path.exists("out/build/rollcall.mp4"):
        norm("out/rollcall.mp4", "out/build/rollcall.mp4")
    seg.append("out/build/rollcall.mp4")
    seg.append(norm("out/battle.mp4", "out/build/battle.mp4"))
    seg.append(norm("out/retreat.mp4", "out/build/retreat.mp4"))
    seg.append(slides_to_video("out/callout.json", "out/build/callout.mp4"))
    seg.append(slides_to_video("out/lists.json", "out/build/lists.mp4"))
    seg.append(slides_to_video("out/outro.json", "out/build/outro.mp4"))
    for s in seg:
        print(os.path.basename(s), probe(s))
    speed(seg, "out/series2.mp4", factor=3.0)


if __name__ == "__main__":
    main()
