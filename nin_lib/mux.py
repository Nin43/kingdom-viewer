#!/usr/bin/env python3
"""Mux a rendered picture track with the narration built by nin_lib.timeline.

    python nin_lib/mux.py nin_science [-o nin_science/Nin_nose.mp4]

The audio is trimmed/padded to the picture length so A/V stay locked to the
frame-quantised phrase table in ``timeline.json``.
"""
from __future__ import annotations

import argparse
import json
import subprocess
from pathlib import Path

import imageio_ffmpeg

ROOT = Path(__file__).resolve().parents[1]


def probe(ff, path):
    out = subprocess.run([ff, "-hide_banner", "-i", str(path)], capture_output=True, text=True).stderr
    frames = None
    for line in out.splitlines():
        if "Duration:" in line:
            duration = line.split("Duration:")[1].split(",")[0].strip()
        if "Stream" in line and "Video:" in line and "fps" in line:
            frames = line
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project")
    ap.add_argument("-o", "--output")
    args = ap.parse_args()
    proj = Path(args.project).resolve()
    timeline = json.loads((proj / "timeline.json").read_text())
    total = timeline["total_frames"]
    seconds = total / timeline["fps"]
    picture = proj / "picture.mp4"
    audio = proj / "narration.wav"
    out = Path(args.output) if args.output else proj / "final.mp4"
    ff = imageio_ffmpeg.get_ffmpeg_exe()
    cmd = [ff, "-hide_banner", "-loglevel", "error", "-y",
           "-i", str(picture), "-i", str(audio),
           "-map", "0:v:0", "-map", "1:a:0",
           "-c:v", "copy",
           "-af", f"atrim=0:{seconds:.3f},asetpts=N/SR/TB",
           "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
           "-t", f"{seconds:.3f}",
           "-movflags", "+faststart", str(out)]
    subprocess.run(cmd, check=True)
    print(out, out.stat().st_size, f"{seconds:.2f}s / {total} frames")


if __name__ == "__main__":
    main()
