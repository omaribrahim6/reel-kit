"""Opt-in FFmpeg colour grading tool for explicit grade presets and before/after slider reveals.

IMPORTANT (NOTES.md): Default talking-head footage MUST remain untouched. Never call this
automatically in the standard cut pipeline. Only use when the creator or an approved storyboard
explicitly asks for a colour look (e.g. a warm look with a slider reveal, or a moody grade).

Presets (from @chandlerintelligence De8SPjEAuV0):
  warm   - Golden warm shift + gentle contrast & saturation lift
  moody  - Pull highlights down, lift blacks, saturation -15%, soft vignette
  custom - Explicit --highlights / --blacks / --saturation / --warmth / --vignette

Usage:
  python tools/grade.py videos/002-slug/work/cut.mp4 videos/002-slug/hf/assets/warm.mp4 --preset warm --no-audio
  python tools/grade.py cut.mp4 moody.mp4 --preset moody --start 20 --end 32 --no-audio
  python tools/grade.py cut.mp4 custom.mp4 --preset custom --highlights -35 --blacks 12 --saturation -15 --vignette 40
"""
import argparse
import pathlib
import subprocess


def clamp(val, lo, hi):
    return max(lo, min(hi, val))


def build_filter(preset, highlights=0.0, blacks=0.0, saturation=0.0, warmth=0.0, vignette=0.0):
    if preset == "warm":
        # Warm golden midtones + subtle amber highlight roll-off + gentle saturation/contrast
        return (
            "curves="
            "r='0/0 0.25/0.27 0.5/0.55 0.75/0.79 1/1':"
            "g='0/0 0.25/0.25 0.5/0.51 0.75/0.75 1/0.98':"
            "b='0/0 0.25/0.21 0.5/0.43 0.75/0.66 1/0.89',"
            "eq=contrast=1.04:saturation=1.08:brightness=0.01,"
            "format=yuv420p"
        )
    if preset == "moody":
        # Exact reel recipe: pull highlights down, lift blacks, saturation -15%, soft vignette
        return (
            "curves=all='0/0.06 0.25/0.24 0.5/0.48 0.75/0.68 1/0.86',"
            "eq=saturation=0.85,"
            "vignette=angle=PI/5,"
            "format=yuv420p"
        )

    # Custom numeric sliders (matching Lightroom/Resolve scale: -100..+100, vignette 0..100)
    hi_top = clamp(1.0 + (highlights / 100.0) * 0.35, 0.55, 1.0)
    hi_mid = clamp(0.75 + (highlights / 100.0) * 0.20, 0.45, 0.95)
    blk_bot = clamp((blacks / 100.0) * 0.25, 0.0, 0.25)
    blk_low = clamp(0.25 + (blacks / 100.0) * 0.08, 0.10, 0.40)

    filters = [
        f"curves=all='0/{blk_bot:.3f} 0.25/{blk_low:.3f} 0.5/0.500 0.75/{hi_mid:.3f} 1/{hi_top:.3f}'"
    ]

    if abs(warmth) > 0.1:
        w = clamp(warmth / 100.0, -1.0, 1.0)
        r_mid = clamp(0.5 + w * 0.08, 0.35, 0.65)
        b_mid = clamp(0.5 - w * 0.09, 0.35, 0.65)
        filters.append(f"curves=r='0/0 0.5/{r_mid:.3f} 1/1':b='0/0 0.5/{b_mid:.3f} 1/1'")

    sat = clamp(1.0 + saturation / 100.0, 0.0, 2.0)
    if abs(sat - 1.0) > 0.001:
        filters.append(f"eq=saturation={sat:.3f}")

    if vignette > 0.5:
        # Map 1..100 -> gentle PI/8..PI/3.2
        angle = clamp(0.25 + (vignette / 100.0) * 0.70, 0.25, 1.05)
        filters.append(f"vignette=angle={angle:.3f}")

    filters.append("format=yuv420p")
    return ",".join(filters)


def main():
    ap = argparse.ArgumentParser(description="Opt-in FFmpeg colour grading (warm / moody / custom).")
    ap.add_argument("input", help="Input video path (e.g. work/cut.mp4)")
    ap.add_argument("output", help="Output graded MP4 path")
    ap.add_argument("--preset", choices=("warm", "moody", "custom"), default="moody")
    ap.add_argument("--highlights", type=float, default=-35.0, help="Custom highlights (-100..100)")
    ap.add_argument("--blacks", type=float, default=12.0, help="Custom blacks lift (-100..100)")
    ap.add_argument("--saturation", type=float, default=-15.0, help="Custom saturation delta %% (-100..100)")
    ap.add_argument("--warmth", type=float, default=0.0, help="Custom warmth shift (-100..100)")
    ap.add_argument("--vignette", type=float, default=40.0, help="Custom vignette strength (0..100)")
    ap.add_argument("--start", type=float, default=None, help="Optional trim start (seconds)")
    ap.add_argument("--end", type=float, default=None, help="Optional trim end (seconds)")
    ap.add_argument("--no-audio", action="store_true", help="Drop audio (recommended for slider overlay clips)")
    ap.add_argument("--crf", type=int, default=18, help="H.264 CRF quality (default 18)")
    args = ap.parse_args()

    src = pathlib.Path(args.input)
    dst = pathlib.Path(args.output)
    dst.parent.mkdir(parents=True, exist_ok=True)

    vf = build_filter(
        args.preset,
        highlights=args.highlights,
        blacks=args.blacks,
        saturation=args.saturation,
        warmth=args.warmth,
        vignette=args.vignette,
    )

    cmd = ["ffmpeg", "-y", "-v", "error"]
    if args.start is not None:
        cmd += ["-ss", f"{args.start:.3f}"]
    cmd += ["-i", str(src)]
    if args.end is not None:
        dur = args.end - (args.start or 0.0)
        if dur <= 0:
            raise SystemExit("--end must be greater than --start")
        cmd += ["-t", f"{dur:.3f}"]

    if dst.suffix.lower() == ".webm":
        cmd += ["-vf", vf, "-c:v", "libvpx-vp9", "-crf", "28", "-b:v", "0", "-deadline", "realtime", "-cpu-used", "6"]
        cmd += ["-an"] if args.no_audio else ["-c:a", "libopus", "-b:a", "128k"]
    else:
        cmd += [
            "-vf", vf,
            "-c:v", "libx264", "-preset", "medium", "-crf", str(args.crf),
            "-movflags", "+faststart",
        ]
        cmd += ["-an"] if args.no_audio else ["-c:a", "aac", "-b:a", "192k"]
    cmd.append(str(dst))

    print(f"Grading ({args.preset}) -> {dst}")
    print(f"  vf: {vf}")
    subprocess.run(cmd, check=True)
    print(f"Done: {dst}")


if __name__ == "__main__":
    main()
