"""Audit any cut or rendered video for dead air using ffmpeg silencedetect.

Run after tools/cut.py AND after final render so no >0.4s dead pauses slip through.
Exits 1 on dead air, 2 when ffmpeg could not read the audio.

Usage:
  .venv/Scripts/python tools/check_silence.py videos/002-slug/work/cut.mp4
  .venv/Scripts/python tools/check_silence.py videos/002-slug/out/final.mp4 --words videos/002-slug/work/words.cut.json
"""
import argparse
import json
import pathlib
import re
import subprocess
import sys


def context_around(words, t):
    if not words:
        return ""
    before = [w["w"] for w in words if w["e"] <= t + 0.05][-3:]
    after = [w["w"] for w in words if w["s"] >= t - 0.05][:3]
    return f" | \"{' '.join(before)} ... {' '.join(after)}\""


def main():
    ap = argparse.ArgumentParser(description="Check a video for lingering dead air.")
    ap.add_argument("video", help="Path to MP4 video")
    ap.add_argument("--words", help="Optional path to work/words.cut.json for word context")
    ap.add_argument("--noise", default="-30dB", help="Silence threshold (default -30dB)")
    ap.add_argument("--min-dur", type=float, default=0.40, help="Report silences >= this duration (default 0.40s)")
    ap.add_argument("--fail-over", type=float, default=0.60, help="Exit 1 if any silence exceeds this (default 0.60s)")
    args = ap.parse_args()

    words = json.loads(pathlib.Path(args.words).read_text(encoding="utf-8")) if args.words else []
    proc = subprocess.run(
        ["ffmpeg", "-i", args.video, "-af", f"silencedetect=noise={args.noise}:d={args.min_dur}", "-vn", "-f", "null", "-"],
        capture_output=True, text=True, check=False,
    )
    if proc.returncode != 0:
        reason = "\n".join(proc.stderr.strip().splitlines()[-3:])
        print(f"Could not check the audio of {args.video}:\n{reason}", file=sys.stderr)
        sys.exit(2)

    silences = []
    cur_start = None
    for line in proc.stderr.splitlines():
        m_start = re.search(r"silence_start:\s*([\d.]+)", line)
        m_end = re.search(r"silence_end:\s*([\d.]+)\s*\|\s*silence_duration:\s*([\d.]+)", line)
        if m_start:
            cur_start = float(m_start.group(1))
        elif m_end:
            end = float(m_end.group(1))
            dur = float(m_end.group(2))
            silences.append((cur_start if cur_start is not None else end - dur, end, dur))
            cur_start = None

    if not silences:
        print(f"OK: no silence >= {args.min_dur:.2f}s found in {args.video}")
        return

    worst = max(d for _, _, d in silences)
    print(f"Found {len(silences)} silence(s) >= {args.min_dur:.2f}s in {args.video} (max {worst:.2f}s):")
    for s, e, d in silences:
        flag = "  [FAIL]" if d > args.fail_over else ""
        print(f"  {s:6.2f}s -> {e:6.2f}s ({d:.2f}s){context_around(words, s)}{flag}")

    if worst > args.fail_over:
        sys.exit(1)


if __name__ == "__main__":
    main()
