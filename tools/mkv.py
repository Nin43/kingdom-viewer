# -*- coding: utf-8 -*-
"""Сборка эпизода из папки кадров в mp4."""
import json
import os
import subprocess
import imageio_ffmpeg

FF = imageio_ffmpeg.get_ffmpeg_exe()


def from_frames(manifest, out, fps=30, crf=20, pattern=None):
    m = json.load(open(manifest, encoding="utf-8"))
    frames = m["frames"]
    fps = m.get("fps", fps)
    ext = os.path.splitext(frames[0])[1]
    body = os.path.join(os.path.dirname(frames[0]), "b%05d" + ext)
    rbody = os.path.join(os.path.dirname(frames[0]), "r%05d" + ext)
    src = pattern or (rbody if frames[0].split("/")[-1].startswith("r")
                      else body)
    cmd = [FF, "-y", "-hide_banner", "-loglevel", "error",
           "-framerate", str(fps), "-i", src,
           "-vf", "format=yuv420p", "-c:v", "libx264", "-preset", "medium",
           "-crf", str(crf), "-movflags", "+faststart", out]
    subprocess.run(cmd, check=True)
    print(out, os.path.getsize(out) // 1024, "КБ")
    return out
