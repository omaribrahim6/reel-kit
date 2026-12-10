"""Build an initial work/keep.json from work/words.json by splitting on every pause > max_gap.

Enforces NOTES.md rule: no dead air longer than 0.30s survives into cut.mp4.
When the raw take has retakes or stutters, review work/words.script.txt and edit the
resulting keep.json (dropping bad takes) before running tools/cut.py.

Usage:
  .venv/Scripts/python tools/auto_keep.py videos/002-slug/work/words.json videos/002-slug/work/keep.json
  .venv/Scripts/python tools/auto_keep.py work/words.json work/keep.json --max-gap 0.30
"""
import argparse
import json
import pathlib


def main():
    ap = argparse.ArgumentParser(description="Split words.json into keep.json ranges on pauses > max-gap.")
    ap.add_argument("words", help="Path to work/words.json")
    ap.add_argument("out", help="Path to work/keep.json")
    ap.add_argument("--max-gap", type=float, default=0.30, help="Split into a new shot whenever silence exceeds this (default 0.30s)")
    args = ap.parse_args()

    words = json.loads(pathlib.Path(args.words).read_text(encoding="utf-8"))
    if not words:
        raise SystemExit("words.json is empty.")

    ranges = []
    start = 0
    cuts = []
    for i in range(1, len(words)):
        gap = round(words[i]["s"] - words[i - 1]["e"], 3)
        if gap > args.max_gap:
            ranges.append([start, i - 1])
            cuts.append((i - 1, words[i - 1]["w"], i, words[i]["w"], gap))
            start = i
    ranges.append([start, len(words) - 1])

    out = pathlib.Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(ranges, indent=2) + "\n", encoding="utf-8")

    print(f"{len(words)} words -> {len(ranges)} shot(s) (split on pauses > {args.max_gap:.2f}s) -> {out}")
    for prev_i, prev_w, next_i, next_w, gap in cuts:
        print(f"  cut {gap:5.2f}s between #{prev_i} ({prev_w}) and #{next_i} ({next_w})")


if __name__ == "__main__":
    main()
