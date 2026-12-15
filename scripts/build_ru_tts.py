#!/usr/bin/env python3
"""Prepare ru piper voices (denis/irina/ruslan) for sherpa-onnx:
- tokens.txt from phoneme_id_map ("SYM ID", lone numeric = SPACE)
- patch onnx metadata (sample_rate/n_speakers mandatory for sherpa)
Usage: python3 scripts/build_ru_tts.py [name ...]"""
import json
import sys

import onnx

NAMES = sys.argv[1:] or ["ru_denis", "ru_irina", "ru_ruslan"]


def build_tokens(cfg, path):
    id_map = cfg["phoneme_id_map"]
    lines = []
    for sym, ids in id_map.items():
        i = ids[0]
        if sym == " ":
            lines.append(f"{i}")
        else:
            lines.append(f"{sym} {i}")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")


def patch_meta(name, cfg):
    fn = f"work/tts/{name}.onnx"
    m = onnx.load(fn)
    want = {
        "model_type": "vits",
        "comment": "piper",
        "language": "Russian",
        "voice": cfg["espeak"]["voice"],
        "has_espeak": "1",
        "n_speakers": str(cfg.get("num_speakers", 1)),
        "sample_rate": str(cfg["audio"]["sample_rate"]),
    }
    have = {p.key: p.value for p in m.metadata_props}
    for k, v in want.items():
        if k not in have:
            p = m.metadata_props.add()
            p.key = k
            p.value = v
    onnx.save(m, fn)
    print(f"{name}: metadata patched, keys={len(want)}")


for name in NAMES:
    cfg = json.load(open(f"work/tts/{name}.json"))
    build_tokens(cfg, f"work/tts/{name}_tokens.txt")
    patch_meta(name, cfg)
    print(f"{name}: tokens -> work/tts/{name}_tokens.txt")
