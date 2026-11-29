#!/usr/bin/env python3
"""Make the 57 s soundtrack using the owner's local archived voice clips.

The MP3 files are deliberately not tracked by Git.  Run after placing them in
voice_archive/ and set FFMPEG_PATH if ffmpeg is not on PATH. The soft backing
is original, synthesized here; the voice lines are not synthesized or changed.
"""
import array
import math
import os
from pathlib import Path
import subprocess
import tempfile
import wave

ROOT = Path(__file__).resolve().parent.parent
FFMPEG = os.environ.get('FFMPEG_PATH', 'ffmpeg')
OUTPUT = Path(os.environ.get('MIX_OUTPUT', ROOT / 'output' / 'nash-mir-audio.wav'))
# Seconds match the captions in video-timeline.js. Omit the old promise that
# homes appear automatically and the future-tense campfire (already unlocked).
LINES = [
    ('nm_nin_01.mp3', 0.4),
    ('nm_nin_04.mp3', 22.3),
    ('nm_nin_06.mp3', 31.3),
    ('nm_nin_07.mp3', 36.3),
    ('nm_nin_08.mp3', 41.1),
    ('nm_vlad_02.mp3', 45.3),
]


def backing(path):
    rate, duration = 22050, 57
    chords = [(220, 277.18, 329.63), (174.61, 220, 261.63),
              (196, 246.94, 293.66), (164.81, 196, 246.94)]
    samples = array.array('h')
    for i in range(rate * duration):
        t = i / rate
        within = t % 4
        fade = min(1, t / 2, (duration - t) / 3)
        envelope = (0.55 + 0.45 * math.sin(math.pi * within / 4) ** 2) * max(0, fade)
        frequencies = chords[int(t // 4) % len(chords)]
        value = sum(math.sin(2 * math.pi * f * t) for f in frequencies)
        samples.append(round(32767 * 0.007 * envelope * value))
    with wave.open(str(path), 'wb') as out:
        out.setparams((1, 2, rate, len(samples), 'NONE', 'not compressed'))
        out.writeframes(samples.tobytes())


def main():
    for name, _ in LINES:
        if not (ROOT / 'voice_archive' / name).is_file():
            raise SystemExit(f'Missing archive clip: {name}')
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        music = Path(tmp) / 'background.wav'
        backing(music)
        args = [FFMPEG, '-hide_banner', '-loglevel', 'error', '-y', '-i', str(music)]
        for name, _ in LINES:
            args += ['-i', str(ROOT / 'voice_archive' / name)]
        filters = ['[0:a]aresample=44100[bed]']
        for index, (_, delay) in enumerate(LINES, 1):
            filters.append(f'[{index}:a]aresample=44100,adelay={round(delay * 1000)}:all=1[v{index}]')
        inputs = '[bed]' + ''.join(f'[v{i}]' for i in range(1, len(LINES) + 1))
        filters.append(f'{inputs}amix=inputs={len(LINES)+1}:duration=first:normalize=0,alimiter=limit=0.95[mix]')
        args += ['-filter_complex', ';'.join(filters), '-map', '[mix]', '-t', '57', '-c:a', 'pcm_s16le', str(OUTPUT)]
        subprocess.run(args, check=True)
    print(f'Audio saved: {OUTPUT}')


if __name__ == '__main__':
    main()
