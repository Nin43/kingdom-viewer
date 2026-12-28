"""Build voice/<clip>.wav from tts/<clip>_p*.mp3 parts (0.28s silence between parts).
Usage: python concat.py <project>"""
import json, os, subprocess, sys, glob
import imageio_ffmpeg

FF = imageio_ffmpeg.get_ffmpeg_exe()
BASE = os.path.dirname(os.path.abspath(__file__))

def main(proj):
    phr = json.load(open(os.path.join(proj, "phrases.json")))["phrases"]
    vdir = os.path.join(proj, "voice")
    os.makedirs(vdir, exist_ok=True)
    sil = os.path.join(proj, "tts", "_sil.mp3")
    if not os.path.exists(sil):
        subprocess.run([FF, "-y", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono",
                        "-t", "0.28", sil], check=True, capture_output=True)
    missing = []
    for ph in phr:
        files = sorted(glob.glob(os.path.join(proj, "tts", f"{ph['id']}_p*.mp3")))
        out = os.path.join(vdir, f"{ph['id']}.wav")
        if not files:
            missing.append(ph["id"])
            continue
        lst = []
        for i, f in enumerate(files):
            if i:
                lst.append(sil)
            lst.append(f)
        txt = os.path.join(proj, "tts", f"_{ph['id']}.txt")
        with open(txt, "w") as fh:
            for f in lst:
                fh.write(f"file '{os.path.abspath(f)}'\n")
        subprocess.run([FF, "-y", "-f", "concat", "-safe", "0", "-i", txt,
                        "-ac", "1", "-ar", "44100", out], check=True, capture_output=True)
    print("built", len(phr) - len(missing), "clips; missing:", missing or "none")

if __name__ == "__main__":
    main(os.path.join(BASE, sys.argv[1]))
