"""Word-level transcript of a take, using WhisperX (forced alignment = tight word edges).

usage: .venv/Scripts/python tools/transcribe.py raw/take.mp4 work/words.json [--model small.en]

Writes a JSON list of {"i": index, "s": start_sec, "e": end_sec, "w": "word"}
and a readable work/<name>.script.txt with word indices, so an agent can pick keep-ranges.
"""
import argparse
import json
import pathlib

import whisperx

ap = argparse.ArgumentParser()
ap.add_argument("video")
ap.add_argument("out")
ap.add_argument("--model", default="small.en")
args = ap.parse_args()

device = "cpu"
audio = whisperx.load_audio(args.video)
model = whisperx.load_model(args.model, device, compute_type="int8", language="en")
result = model.transcribe(audio, batch_size=8)
align_model, meta = whisperx.load_align_model(language_code="en", device=device)
result = whisperx.align(result["segments"], align_model, meta, audio, device, return_char_alignments=False)

words = []
for seg in result["segments"]:
    for w in seg.get("words", []):
        words.append({"s": w.get("start"), "e": w.get("end"), "w": w["word"].strip()})

# Numbers and symbols sometimes come back unaligned: borrow the neighbours' edges.
for k, w in enumerate(words):
    if w["s"] is None:
        prev_e = next((words[j]["e"] for j in range(k - 1, -1, -1) if words[j]["e"] is not None), 0.0)
        next_s = next((words[j]["s"] for j in range(k + 1, len(words)) if words[j]["s"] is not None), prev_e + 0.3)
        w["s"], w["e"] = prev_e, next_s
for k, w in enumerate(words):
    w["i"] = k
    w["s"], w["e"] = round(w["s"], 3), round(w["e"], 3)

out = pathlib.Path(args.out)
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps([{"i": w["i"], "s": w["s"], "e": w["e"], "w": w["w"]} for w in words], indent=0), encoding="utf-8")

# Readable script: one line per pause > 0.6 s, each word tagged with its index.
lines, cur = [], []
for k, w in enumerate(words):
    if cur and w["s"] - words[k - 1]["e"] > 0.6:
        lines.append(cur)
        cur = []
    cur.append(w)
if cur:
    lines.append(cur)
txt = "\n".join(f"[{l[0]['s']:7.2f}] " + " ".join(f"{w['w']}#{w['i']}" for w in l) for l in lines)
out.with_suffix(".script.txt").write_text(txt, encoding="utf-8")
print(f"{len(words)} words -> {out}")
