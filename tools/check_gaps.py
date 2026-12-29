"""Find speech the transcript missed: sound inside the gaps between transcribed words.

WhisperX sometimes merges a retake into one sentence and squeezes words together, leaving real
speech in a "gap" that word-edge cuts then throw away. Run it on the take BEFORE picking keep ranges.
Exits 1 when a gap holds speech, 2 when ffmpeg could not read the audio.

Usage:
  .venv/Scripts/python tools/check_gaps.py videos/<slug>/work/take.mp4 videos/<slug>/work/words.json
  # also move squeezed word edges to where the sound really starts and stops:
  .venv/Scripts/python tools/check_gaps.py <take.mp4> <words.json> --fix <words.json>
"""
import argparse
import json
import pathlib
import re
import subprocess
import sys


def find_silences(media, noise):
    proc = subprocess.run(["ffmpeg", "-i", media, "-vn", "-af", f"silencedetect=n={noise}:d=0.12", "-f", "null", "-"],
                          capture_output=True, text=True, check=False)
    if proc.returncode != 0:
        reason = "\n".join(proc.stderr.strip().splitlines()[-3:])
        print(f"Could not check the audio of {media}:\n{reason}", file=sys.stderr)
        sys.exit(2)
    starts = [float(x) for x in re.findall(r"silence_start: (-?[\d.]+)", proc.stderr)]
    ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", proc.stderr)]
    return list(zip(starts, ends + [float("inf")] * (len(starts) - len(ends))))


def snap_edges(words, silences, max_snap):
    """Move an edge that sits inside sound to where that sound stops or starts, never past a neighbour."""
    def quiet(t):
        return any(s <= t <= e for s, e in silences)

    for k, w in enumerate(words):
        next_s = words[k + 1]["s"] if k + 1 < len(words) else float("inf")
        prev_e = words[k - 1]["e"] if k else 0.0
        stop = next((s for s, _ in silences if s >= w["e"]), None)
        if stop is not None and not quiet(w["e"]) and 0.12 < stop - w["e"] <= max_snap and stop < next_s - 0.05:
            w["e"] = round(stop, 3)
        onset = max((e for _, e in silences if e <= w["s"]), default=None)
        if onset is not None and not quiet(w["s"]) and 0.12 < w["s"] - onset <= max_snap and onset > prev_e + 0.05:
            w["s"] = round(onset, 3)


def main():
    ap = argparse.ArgumentParser(description="Find speech missing from a transcript.")
    ap.add_argument("media")
    ap.add_argument("words")
    ap.add_argument("--noise", default="-35dB", help="Anything louder counts as sound (default -35dB)")
    ap.add_argument("--min-gap", type=float, default=0.30, help="Shortest gap to look inside (default 0.30s)")
    ap.add_argument("--min-voiced", type=float, default=0.25, help="Sound needed to flag a gap (default 0.25s)")
    ap.add_argument("--fix", metavar="OUT", help="Write words.json here with squeezed edges snapped to the audio")
    ap.add_argument("--max-snap", type=float, default=0.60, help="Longest edge move --fix makes (default 0.60s)")
    args = ap.parse_args()

    words = json.loads(pathlib.Path(args.words).read_text(encoding="utf-8"))
    silences = find_silences(args.media, args.noise)
    if args.fix:
        snap_edges(words, silences, args.max_snap)
        pathlib.Path(args.fix).write_text(json.dumps(words, indent=0), encoding="utf-8")
        print(f"snapped word edges -> {args.fix}")

    flagged = 0
    for prev, nxt in zip(words, words[1:]):
        a, b = prev["e"] + 0.08, nxt["s"] - 0.08
        if b - a < args.min_gap:
            continue
        voiced = (b - a) - sum(max(0.0, min(b, e) - max(a, s)) for s, e in silences)
        if voiced >= args.min_voiced:
            flagged += 1
            print(f"#{prev['i']}->#{nxt['i']}  {a:7.2f}s -> {b:7.2f}s  {voiced:.2f}s of sound  "
                  f"after '{prev['w']}' before '{nxt['w']}'")
    if flagged:
        print(f"{flagged} gap(s) may hold speech the transcript missed: listen, then fix {args.words}")
        sys.exit(1)
    print("OK: no untranscribed speech in gaps")


if __name__ == "__main__":
    main()
