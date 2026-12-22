"""Cut a take down to the kept words, on word edges, with alternating punch-in zooms.

usage: .venv/Scripts/python tools/cut.py raw/take.mp4 work/words.json work/keep.json work/cut.mp4 [--no-punch]

keep.json is a list of word-index ranges (inclusive) to keep, in output order:
    [[0, 14], [31, 58], [60, 92]]
Each range becomes one shot. Consecutive shots alternate between the wide frame and a
punch-in (Aiden's jump-cut style). Also writes work/words.cut.json: the kept words
re-timed onto the cut video, which the captions and B-roll in hf/ are keyed to.
"""
import argparse
import json
import pathlib
import subprocess
import sys

PAD_IN, PAD_OUT = 0.04, 0.10  # seconds kept before the first / after the last word of a shot
PUNCH = 1.14                  # punch-in zoom factor on alternate shots
FACE_Y = 0.30                 # where the face sits vertically (0 top .. 1 bottom), for the punch-in crop

ap = argparse.ArgumentParser()
ap.add_argument("video")
ap.add_argument("words")
ap.add_argument("keep")
ap.add_argument("out")
ap.add_argument("--no-punch", action="store_true")
args = ap.parse_args()

words = json.loads(pathlib.Path(args.words).read_text(encoding="utf-8"))
keep = json.loads(pathlib.Path(args.keep).read_text(encoding="utf-8"))
if not isinstance(keep, list) or not keep:
    sys.exit("keep.json must list at least one [first, last] range to keep")
for r in keep:
    if not (isinstance(r, list) and len(r) == 2 and all(type(i) is int for i in r) and 0 <= r[0] <= r[1] < len(words)):
        sys.exit(f"keep.json: {r} is not a [first, last] range of word indexes from 0 to {len(words) - 1}")
dur = float(subprocess.check_output(
    ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", args.video]).decode().strip())

shots = []
for a, b in keep:
    s = max(0.0, words[a]["s"] - PAD_IN)
    e = min(dur, words[b]["e"] + PAD_OUT)
    if shots and a > shots[-1]["b"] and s < shots[-1]["e"]:  # never overlap the previous shot's tail
        s = shots[-1]["e"]
    if e <= s:
        sys.exit(f"{args.video} ends before words {a} to {b} finish; were {args.words} and the video made from the same take?")
    shots.append({"s": s, "e": e, "a": a, "b": b})

parts, labels = [], []
for k, sh in enumerate(shots):
    zoom = 1.0 if (args.no_punch or k % 2 == 0) else PUNCH
    crop = (f"crop=iw/{zoom}:ih/{zoom}:(iw-iw/{zoom})/2:(ih-ih/{zoom})*{FACE_Y}," if zoom != 1.0 else "")
    d = sh["e"] - sh["s"]
    parts.append(
        f"[0:v]trim={sh['s']:.3f}:{sh['e']:.3f},setpts=PTS-STARTPTS,{crop}"
        f"scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30,setsar=1[v{k}];"
        f"[0:a]atrim={sh['s']:.3f}:{sh['e']:.3f},asetpts=PTS-STARTPTS,"
        f"afade=t=in:d=0.01,afade=t=out:st={max(0, d - 0.015):.3f}:d=0.015[a{k}];")
    labels.append(f"[v{k}][a{k}]")
graph = "".join(parts) + "".join(labels) + f"concat=n={len(shots)}:v=1:a=1[v][a]"

out = pathlib.Path(args.out)
out.parent.mkdir(parents=True, exist_ok=True)
script = out.with_suffix(".filter.txt")
script.write_text(graph, encoding="utf-8")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", args.video, "-filter_complex_script", str(script),
                "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-crf", "17", "-preset", "medium",
                "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", str(out)], check=True)

# Re-time kept words onto the cut timeline.
cut_words, offset = [], 0.0
for k, sh in enumerate(shots):
    d = sh["e"] - sh["s"]
    for w in words[sh["a"]: sh["b"] + 1]:
        cut_words.append({"i": len(cut_words), "src": w["i"], "w": w["w"], "shot": k,
                          "s": round(offset + min(d, max(0.0, w["s"] - sh["s"])), 3),
                          "e": round(offset + min(d, max(0.0, w["e"] - sh["s"])), 3)})
    offset += d
cw = out.with_name("words.cut.json")
cw.write_text(json.dumps(cut_words, indent=0), encoding="utf-8")
print(f"{len(shots)} shots, {offset:.1f}s -> {out}; words -> {cw}")
