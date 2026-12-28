"""Concatenate per-phrase TTS mp3 snippets into voice/sNN.wav (44.1k mono wav).
Usage: python concat.py <project>
Reads <proj>/tts_done.json: {"s01": ["tts/001.mp3", ...], ...} or infers from
tts_jobs.json + files tts/NNN_<clip>.mp3."""
import json, os, subprocess, sys, glob
import imageio_ffmpeg

FF = imageio_ffmpeg.get_ffmpeg_exe()
BASE = os.path.dirname(os.path.abspath(__file__))

def main(proj):
    jobs = json.load(open(os.path.join(proj, "tts_jobs.json")))
    by_clip = {}
    for j in jobs:
        # file naming: tts/<seq:03d>_<clip>.mp3 (written by the caller loop)
        cand = sorted(glob.glob(os.path.join(proj, "tts", f"{j['seq']:03d}_*.mp3")))
        if cand:
            by_clip.setdefault(j["clip"], []).append((j["seq"], cand[0]))
    vdir = os.path.join(proj, "voice")
    os.makedirs(vdir, exist_ok=True)
    for clip, items in sorted(by_clip.items()):
        items.sort()
        out = os.path.join(vdir, f"{clip}.wav")
        if len(items) == 1:
            src = items[0][1]
            subprocess.run([FF, "-y", "-i", src, "-ac", "1", "-ar", "44100", out],
                           check=True, capture_output=True)
        else:
            lst = os.path.join(proj, "tts", f"_{clip}.txt")
            with open(lst, "w") as f:
                for _s, p in items:
                    f.write(f"file '{os.path.abspath(p)}'\n")
            subprocess.run([FF, "-y", "-f", "concat", "-safe", "0", "-i", lst,
                            "-ac", "1", "-ar", "44100", out], check=True, capture_output=True)
        print("clip", clip, "<-", len(items), "snippet(s)")

if __name__ == "__main__":
    main(os.path.join(BASE, sys.argv[1]))
