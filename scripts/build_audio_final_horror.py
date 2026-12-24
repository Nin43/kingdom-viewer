# -*- coding: utf-8 -*-
"""build_audio_final_horror.py — VO (voice-16) + музыка/SFX -> финальный микс 90с.
Реплики ставятся в начала окон субтитров, музыка приседает под голос."""
import wave, subprocess
import numpy as np
from imageio_ffmpeg import get_ffmpeg_exe

FF = get_ffmpeg_exe()
SR = 44100
DUR = 90.0
N = int(SR * DUR)
STARTS = [0, 7, 15, 23, 32, 42, 51, 61, 71, 80, 86]  # начала окон субтитров (сек)

def decode(path, out):
    subprocess.run([FF, "-y", "-loglevel", "error", "-i", path, "-ar", str(SR), "-ac", "1", out], check=True)
    w = wave.open(out); n = w.getnframes()
    x = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float32) / 32768.0
    w.close(); return x

vo = np.zeros(N, dtype=np.float32)
for i, st in enumerate(STARTS):
    try:
        x = decode(f"work/horror/vo/h{i+1:02d}.mp3", f"work/horror/vo/h{i+1:02d}.wav")
    except Exception as e:
        print("skip", i + 1, e); continue
    r = np.sqrt((x ** 2).mean())
    x = x * (0.13 / max(r, 1e-6))
    # микро-фейды клипа
    f = int(0.02 * SR)
    x[:f] *= np.linspace(0, 1, f); x[-f:] *= np.linspace(1, 0, f)
    i0 = int((st + 0.35) * SR)
    n = min(len(x), N - i0)
    vo[i0:i0 + n] += x[:n]
    print("vo", i + 1, "at", st + 0.35, "dur", round(len(x) / SR, 2))

# музыка+SFX
w = wave.open("work/horror/audio/horror_sfx.wav")
mus = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
w.close()
mus = mus[:N]

# ducking: музыка приседает под голос (огибающая VO)
env = np.abs(vo)
k = int(0.25 * SR)
env = np.convolve(env, np.ones(k) / k, mode="same")
env = np.clip(env / 0.05, 0, 1)
mus *= (1 - 0.38 * env)

mix = vo * 1.0 + mus * 1.0
peak = np.abs(mix).max()
mix *= 0.95 / max(peak, 1e-6)
w = wave.open("work/horror/audio/final_horror.wav", "wb")
w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((mix * 32767).astype(np.int16).tobytes())
w.close()
print("final_horror.wav RMS", round(float(np.sqrt((mix ** 2).mean())), 4), "peak", round(float(peak), 3))
