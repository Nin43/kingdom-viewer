# -*- coding: utf-8 -*-
"""Пишем кадры прямо в ffmpeg — без тысяч PNG на диске."""
import os
import subprocess
import imageio_ffmpeg

FF = imageio_ffmpeg.get_ffmpeg_exe()


class Pipe:
    """rgb24-пайп 720x1280 -> mp4"""

    def __init__(self, dst, fps=30, crf=21):
        self.dst = dst
        self.proc = subprocess.Popen(
            [FF, "-y", "-hide_banner", "-loglevel", "error",
             "-f", "rawvideo", "-pix_fmt", "rgb24",
             "-s", "720x1280", "-r", str(fps), "-i", "-",
             "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", str(crf),
             "-pix_fmt", "yuv420p", "-movflags", "+faststart", dst],
            stdin=subprocess.PIPE)

    def write(self, img):
        self.proc.stdin.write(img.convert("RGB").tobytes())

    def close(self):
        self.proc.stdin.close()
        self.proc.wait()
        return self.dst
