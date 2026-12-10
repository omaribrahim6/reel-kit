"""Generate a local, free alpha-channel person segmentation matte (.webm) using
`hyperframes remove-background`.

Supports windowing (`--start` / `--end`) so behind-head text, magazine covers, or
checkerboard reveals only segment the exact 3-8 second beat you need (~1 min on CPU)
instead of matting an entire 90 s video (~30 min).

Works cross-platform on Windows (`npx.cmd`) and Linux (`npx`).

Usage:
  # Segment a 5-second window for a behind-head title beat:
  python tools/cutout_matte.py videos/002-slug/work/cut.mp4 videos/002-slug/hf/assets/matte_hook.webm --start 0 --end 5

  # Segment an entire video (e.g. for formats/cutout):
  python tools/cutout_matte.py videos/002-slug/work/cut.mp4 videos/002-slug/hf/assets/cutout.webm
"""
import argparse
import pathlib
import shutil
import subprocess
import tempfile


HYPERFRAMES_PKG = "hyperframes@0.10.15"


def find_npx():
    exe = shutil.which("npx") or shutil.which("npx.cmd")
    if not exe:
        raise SystemExit("npx not found on PATH. Install Node.js LTS and rerun tools/setup.py.")
    return exe


def main():
    ap = argparse.ArgumentParser(description="Create a local alpha WebM person cutout via HyperFrames.")
    ap.add_argument("input", help="Input video path (e.g. work/cut.mp4)")
    ap.add_argument("output", help="Output alpha WebM path (e.g. hf/assets/matte_hook.webm)")
    ap.add_argument("--start", type=float, default=None, help="Optional slice start (seconds)")
    ap.add_argument("--end", type=float, default=None, help="Optional slice end (seconds)")
    ap.add_argument("--hf-version", default=HYPERFRAMES_PKG, help=f"HyperFrames package spec (default {HYPERFRAMES_PKG})")
    args = ap.parse_args()

    src = pathlib.Path(args.input).resolve()
    dst = pathlib.Path(args.output).resolve()
    dst.parent.mkdir(parents=True, exist_ok=True)
    npx = find_npx()

    use_slice = args.start is not None or args.end is not None
    if use_slice:
        start = args.start or 0.0
        with tempfile.TemporaryDirectory(prefix="hf_matte_") as tmp:
            slice_mp4 = pathlib.Path(tmp) / "slice.mp4"
            ff = ["ffmpeg", "-y", "-v", "error", "-ss", f"{start:.3f}", "-i", str(src)]
            dur = None
            if args.end is not None:
                dur = args.end - start
                if dur <= 0:
                    raise SystemExit("--end must be greater than --start")
                ff += ["-t", f"{dur:.3f}"]
            ff += ["-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-pix_fmt", "yuv420p", "-an", str(slice_mp4)]
            print(f"Extracting matte window [{start:.2f}s -> {args.end if args.end is not None else 'end'}s]...")
            subprocess.run(ff, check=True)

            cmd = [npx, "--yes", args.hf_version, "remove-background", str(slice_mp4), "-o", str(dst)]
            print("Running:", " ".join(cmd))
            subprocess.run(cmd, check=True)
            print(f"\nMatte saved: {dst}")
            if dur is not None:
                print(
                    "HyperFrames clip attributes:\n"
                    f'  src="assets/{dst.name}" data-start="{start:.2f}" data-media-start="0" data-duration="{dur:.2f}" muted'
                )
    else:
        cmd = [npx, "--yes", args.hf_version, "remove-background", str(src), "-o", str(dst)]
        print("Running:", " ".join(cmd))
        subprocess.run(cmd, check=True)
        print(f"\nFull matte saved: {dst}")


if __name__ == "__main__":
    main()
