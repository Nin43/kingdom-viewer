"""Per-part TTS jobs incl. narrator (spk 'none' -> role 'nar' = voice-12).
File convention: <proj>/tts/<clip>_p<part_idx>.mp3
Usage: python tts.py <project> [--next N]  (--next prints next N missing jobs)"""
import json, os, re, sys

ATTR = re.compile(r"\s*[—–-]\s*(сказал|сказала|ответил|ответила|спросил|спросила|"
                  r"добавил|добавила|объяснил|объяснила|шипит|подумал|согласились|"
                  r"записал|пишет|поднял бокал)[^.,!?]*[.,!?]?")

def clean(t):
    t = ATTR.sub("", t)
    t = re.sub(r"\s{2,}", " ", t).strip(" ,.–—")
    return t

def build_jobs(proj):
    phr = json.load(open(os.path.join(proj, "phrases.json")))["phrases"]
    jobs = []
    for ph in phr:
        say, parts = ph["say"], ph["parts"]
        sents = [s.strip() for s in re.split(r"(?<=[.!?…])\s+", say.strip()) if s.strip()]
        ok = len(sents) == sum(p["nsent"] for p in parts)
        idx = 0
        for pi, p in enumerate(parts):
            if ok:
                text = " ".join(sents[idx: idx + p["nsent"]])
                idx += p["nsent"]
            else:
                text = say if pi == 0 else ""
            role = p.get("spk", "none")
            if role == "none":
                role = "nar"
            text = clean(text)
            if not text:
                continue
            jobs.append({"clip": ph["id"], "p": pi, "role": role, "text": text,
                         "file": f"tts/{ph['id']}_p{pi}.mp3"})
    return jobs

def main(proj, next_n=0):
    jobs = build_jobs(proj)
    json.dump(jobs, open(os.path.join(proj, "tts_jobs.json"), "w"),
              ensure_ascii=False, indent=1)
    done = [j for j in jobs if os.path.exists(os.path.join(proj, j["file"]))]
    todo = [j for j in jobs if not os.path.exists(os.path.join(proj, j["file"]))]
    print(f"{os.path.basename(proj)}: {len(done)}/{len(jobs)} done")
    if next_n:
        for j in todo[:next_n]:
            print(f'{j["role"]:5s} | {j["file"]} | {j["text"]}')

if __name__ == "__main__":
    proj = sys.argv[1]
    n = 0
    if "--next" in sys.argv:
        n = int(sys.argv[sys.argv.index("--next") + 1])
    main(proj, n)
