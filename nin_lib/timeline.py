#!/usr/bin/env python3
"""Build the shared audio timeline from one narration file per phrase.

Every clip is decoded to 48 kHz mono, silence-trimmed, loudness-matched,
quantised to whole video frames and laid end to end. The resulting timeline is
the single source of truth for picture, captions and sound.
"""
from __future__ import annotations

import json
import subprocess
import sys
import wave
from pathlib import Path

import imageio_ffmpeg
import numpy as np

FPS = 30
SR = 48000
SPF = SR // FPS
GAP_FRAMES = 1
OUTRO_FRAMES = 20


def decode(path: Path) -> np.ndarray:
    raw = subprocess.run(
        [imageio_ffmpeg.get_ffmpeg_exe(), "-hide_banner", "-loglevel", "error", "-i", str(path),
         "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
        check=True, capture_output=True).stdout
    return np.frombuffer(raw, dtype="<f4").astype(np.float64)


def trim(samples: np.ndarray) -> np.ndarray:
    if samples.size == 0:
        return samples
    peak = float(np.max(np.abs(samples)))
    if peak < 1e-4:
        return samples
    active = np.flatnonzero(np.abs(samples) > peak * 0.012)
    start = max(0, int(active[0]) - round(0.03 * SR))
    end = min(len(samples), int(active[-1]) + round(0.07 * SR))
    return samples[start:end]


def level(samples: np.ndarray, target_rms: float = 0.108) -> np.ndarray:
    if samples.size == 0:
        return samples
    rms = float(np.sqrt(np.mean(samples ** 2)))
    if rms < 1e-4:
        return samples
    gain = float(np.clip(target_rms / rms, 1.0, 8.0))
    peak = float(np.max(np.abs(samples))) * gain
    if peak > 0.94:
        gain *= 0.94 / peak
    return samples * gain


def write_wav(path: Path, mono: np.ndarray) -> None:
    data = np.int16(np.clip(mono, -1, 1) * 32767)
    stereo = np.repeat(data[:, None], 2, axis=1)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(stereo.tobytes())


def build(root: Path) -> dict:
    script = json.loads((root / "script.json").read_text())
    phrases, audio = [], []
    cursor = sample_cursor = 0
    for scene_index, scene in enumerate(script["scenes"]):
        for phrase in scene["phrases"]:
            samples = level(trim(decode(root / phrase["clip"])))
            frames = max(6, round(len(samples) / SR * FPS))
            target = frames * SPF
            samples = np.pad(samples, (0, max(0, target - len(samples))))[:target]
            phrases.append({
                "id": phrase["id"], "scene": scene["id"], "scene_index": scene_index,
                "display": phrase["display"], "tts": phrase["tts"], "audio": phrase["clip"],
                "start_frame": cursor, "end_frame": cursor + frames,
                "start_sample": sample_cursor, "end_sample": sample_cursor + target,
                "start": round(cursor / FPS, 4), "end": round((cursor + frames) / FPS, 4),
            })
            audio.append(samples)
            cursor += frames
            sample_cursor += target
            if phrase is not scene["phrases"][-1]:
                pause = np.zeros(GAP_FRAMES * SPF)
                audio.append(pause)
                cursor += GAP_FRAMES
                sample_cursor += len(pause)

    scenes = []
    for index, scene in enumerate(script["scenes"]):
        first = next(p for p in phrases if p["scene"] == scene["id"])
        if index + 1 < len(script["scenes"]):
            end_frame = next(p for p in phrases if p["scene_index"] == index + 1)["start_frame"]
        else:
            end_frame = phrases[-1]["end_frame"] + OUTRO_FRAMES
        scenes.append({"id": scene["id"], "index": index, "label": scene["label"],
                       "short": scene["short"], "start_frame": first["start_frame"],
                       "end_frame": end_frame, "start": round(first["start_frame"] / FPS, 4),
                       "end": round(end_frame / FPS, 4)})

    total_frames = scenes[-1]["end_frame"]
    total_samples = total_frames * SPF
    narration = np.concatenate(audio) if audio else np.zeros(1)
    narration = np.pad(narration, (0, max(0, total_samples - len(narration))))[:total_samples]
    write_wav(root / "narration.wav", narration)

    timeline = {"fps": FPS, "sample_rate": SR, "samples_per_frame": SPF, "width": 720, "height": 1280,
                "voice": script.get("voice", ""), "narration_frames": phrases[-1]["end_frame"],
                "outro_frames": OUTRO_FRAMES, "total_frames": total_frames,
                "duration": round(total_frames / FPS, 4), "scenes": scenes, "phrases": phrases}
    (root / "timeline.json").write_text(json.dumps(timeline, ensure_ascii=False, indent=2))
    (root / "subtitles.srt").write_text("\n".join(
        f"{i}\n{fmt(p['start'])} --> {fmt(p['end'])}\n{p['display']}\n"
        for i, p in enumerate(phrases, 1)), encoding="utf-8")
    return timeline


def fmt(t: float) -> str:
    h, rem = divmod(t, 3600)
    m, s = divmod(rem, 60)
    return f"{int(h):02d}:{int(m):02d}:{s:06.3f}".replace(".", ",")


if __name__ == "__main__":
    root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent / "nin_science"
    tl = build(root)
    print(f"total {tl['total_frames']} frames / {tl['duration']}s")
    for s in tl["scenes"]:
        print(f"{s['start']:6.2f}-{s['end']:6.2f}  {s['label']} {s['short']}")
