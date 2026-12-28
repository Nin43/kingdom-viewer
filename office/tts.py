"""Split phrases.json into per-clip TTS jobs (one mp3 per role-run).
Usage: python tts.py <project> -> prints jobs JSON to <project>/tts_jobs.json
Each job: {proj, seq, role, text, clip_ids}. Clips are concatenated in order
by concat.py into voice/sNN.wav."""
import json, os, re, sys

ROLES = {"none", "nin", "shef", "kli", "tren", "dir", "masha"}

def main(proj):
    phr = json.load(open(os.path.join(proj, "phrases.json")))["phrases"]
    jobs = []
    seq = 0
    for ph in phr:
        say = ph["say"]
        # split into role-runs: parts with same spk merge; 'none' flushes
        runs = []
        sent_counts = [p["nsent"] for p in ph["parts"]]
        sents = [s.strip() for s in re.split(r"(?<=[.!?…])\s+", say.strip()) if s.strip()]
        if len(sents) != sum(sent_counts):
            sents = [say]
            sent_counts = [len(ph["parts"])]
        idx = 0
        for p, n in zip(ph["parts"], sent_counts):
            text = " ".join(sents[idx: idx + n])
            idx += n
            role = p.get("spk", "none")
            if runs and runs[-1][0] == role:
                runs[-1][1].append((ph["id"], text))
            else:
                runs.append((role, [(ph["id"], text)]))
        for role, items in runs:
            if role == "none":
                continue
            seq += 1
            text = " ".join(t for _id, t in items)
            clip_ids = [ph["id"]] if len(items) == 1 and items[0][1] == say else [ph["id"]]
            jobs.append({"proj": os.path.basename(proj), "seq": seq, "role": role,
                         "text": text, "clip": ph["id"]})
    out = os.path.join(proj, "tts_jobs.json")
    json.dump(jobs, open(out, "w"), ensure_ascii=False, indent=1)
    print(f"{len(jobs)} jobs -> {out}")
    for j in jobs:
        print(f'  {j["seq"]:02d} {j["role"]:5s} {j["clip"]}: {j["text"][:60]}')

if __name__ == "__main__":
    main(sys.argv[1])
