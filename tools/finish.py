"""Take a reel from its cut to out/final.mp4, stopping at the first step that fails.

Checks the cut (silence, missed speech, stutters), builds the page, takes snapshots, renders, mixes and
checks the final audio. Look at the snapshots before you render:

  .venv/Scripts/python tools/finish.py <slug> --preview   # stops after work/snaps
  .venv/Scripts/python tools/finish.py <slug>             # everything
  .venv/Scripts/python tools/finish.py <slug> --reviewed 14.85,22.33 --music music/hype/track.mp3 --drop 32.4 --land 5.1
"""
import argparse
import pathlib
import shutil
import subprocess
import sys

TOOLS = pathlib.Path(__file__).resolve().parent
VIDEOS_DIR = TOOLS.parent / "videos"
HYPERFRAMES = "hyperframes@0.10.15"
SNAPSHOTS = 9


def find_video(name):
    matches = [p for p in sorted(VIDEOS_DIR.iterdir()) if p.is_dir() and (p.name == name or p.name[4:] == name)] \
        if VIDEOS_DIR.is_dir() else []
    if len(matches) != 1:
        found = ", ".join(p.name for p in matches) or "none"
        sys.exit(f"'{name}' must match one folder in {VIDEOS_DIR} (found: {found})")
    return matches[0]


def snapshot_times(duration):
    return ",".join(f"{duration * (k + 0.5) / SNAPSHOTS:.2f}" for k in range(SNAPSHOTS))


def probe_duration(path):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                          "-of", "csv=p=0", str(path)]).decode().strip())


def plan(video, args, duration):
    """[(label, command, working folder)] in the order they run."""
    def tool(name, *rest):
        return [sys.executable, str(TOOLS / f"{name}.py"), *map(str, rest)]

    root, hf = TOOLS.parent, video / "hf"
    cut, words = video / "work" / "cut.mp4", video / "work" / "words.cut.json"
    render, final = video / "out" / "render.mp4", video / "out" / "final.mp4"
    npm, npx = shutil.which("npm") or "npm", shutil.which("npx") or "npx"
    reviewed = [f"--reviewed={args.reviewed}"] if args.reviewed else []
    steps = [
        ("Check the cut for dead air", tool("check_silence", cut, "--words", words), root),
        ("Check the cut for missed speech", tool("check_gaps", cut, words), root),
        ("Check the cut for stutters", tool("check_stutters", cut, words, *reviewed), root),
        ("Build the page", [sys.executable, str(video / "build_hf.py")], root),
        ("Check the page", [npm, "run", "check"], hf),
        ("Take snapshots", [npx, "--yes", HYPERFRAMES, "snapshot", "--at", snapshot_times(duration),
                            "--out", str(video / "work" / "snaps")], hf),
    ]
    if args.preview:
        return steps
    if args.music:
        mix = [render, args.music, final, "--land", args.land]
        mix += ["--drop", args.drop] if args.drop is not None else []
    else:
        mix = [render, "--voice-only", final]
    return steps + [
        ("Render", [npm, "run", "render"], hf),
        ("Mix the audio", tool("mix", *mix), root),
        ("Check the final video for dead air", tool("check_silence", final, "--words", words), root),
    ]


def main():
    ap = argparse.ArgumentParser(description="Check, build, render and mix a reel in one go.")
    ap.add_argument("video", help="Folder in videos/, with or without its number")
    ap.add_argument("--preview", action="store_true", help="Stop after the snapshots")
    ap.add_argument("--reviewed", default="", help="Times of stutter flags you listened to, e.g. 14.85,22.33")
    ap.add_argument("--music", type=lambda p: pathlib.Path(p).resolve(), help="Track to mix under the voice")
    ap.add_argument("--drop", type=float, help="Seconds into the track where the beat drops")
    ap.add_argument("--land", type=float, default=0.0, help="Seconds into the video where the drop should land")
    args = ap.parse_args()

    video = find_video(args.video)
    for needed in ("work/cut.mp4", "work/words.cut.json"):
        if not (video / needed).exists():
            sys.exit(f"Missing {video / needed}: run tools/cut.py first")
    if args.music and not args.music.exists():
        sys.exit(f"Music track not found: {args.music}")

    steps = plan(video, args, probe_duration(video / "work" / "cut.mp4"))
    for n, (label, command, cwd) in enumerate(steps, 1):
        print(f"\n[{n}/{len(steps)}] {label}", flush=True)
        code = subprocess.run(command, cwd=cwd, check=False).returncode
        if code:
            sys.exit(f"\nStopped: '{label}' failed (exit {code}). Fix it and run this again.")
    print(f"\nLook at {video / 'work' / 'snaps'}, then run without --preview." if args.preview
          else f"\nDone: {video / 'out' / 'final.mp4'}")


if __name__ == "__main__":
    main()
