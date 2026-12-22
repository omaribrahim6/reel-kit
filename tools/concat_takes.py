"""Join multiple raw phone clips into a single work/take.mp4 WITHOUT flipping or colour-grading.

Follows NOTES.md hard rule: never hflip/unmirror and never tonemap/grade lighting.
Scales to 1440x2560 @ 30fps so 1.14x punch-ins stay sharper than 1080p.

Usage:
  .venv/Scripts/python tools/concat_takes.py videos/002-slug/raw -o videos/002-slug/work/take.mp4
  .venv/Scripts/python tools/concat_takes.py clip1.MOV clip2.MOV clip3.MOV -o videos/002-slug/work/take.mp4
"""
import argparse
import pathlib
import subprocess

VIDEO_EXTS = {".mov", ".mp4", ".m4v", ".mkv", ".webm"}


def collect_clips(inputs):
    clips = []
    for raw in inputs:
        p = pathlib.Path(raw)
        if p.is_dir():
            found = sorted(
                (f for f in p.iterdir() if f.is_file() and f.suffix.lower() in VIDEO_EXTS),
                key=lambda f: f.name.lower(),
            )
            clips.extend(found)
        elif p.is_file():
            clips.append(p)
        else:
            raise FileNotFoundError(f"Input not found: {p}")
    if not clips:
        raise SystemExit("No video clips found.")
    return clips


def main():
    ap = argparse.ArgumentParser(description="Concatenate phone clips with untouched orientation and colours.")
    ap.add_argument("inputs", nargs="+", help="Directory of clips or explicit ordered list of clip paths")
    ap.add_argument("-o", "--out", required=True, help="Output path (e.g. videos/002-slug/work/take.mp4)")
    ap.add_argument("--width", type=int, default=1440)
    ap.add_argument("--height", type=int, default=2560)
    ap.add_argument("--fps", type=int, default=30)
    args = ap.parse_args()

    clips = collect_clips(args.inputs)
    out = pathlib.Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)

    # Record exact clip order for reproducibility.
    order_file = out.with_suffix(".order.txt")
    order_file.write_text("\n".join(c.name for c in clips) + "\n", encoding="utf-8")

    # Never hflip, never tonemap or alter lighting/colour.
    parts, labels = [], []
    cmd = ["ffmpeg", "-v", "error", "-y"]
    for i, clip in enumerate(clips):
        cmd.extend(["-i", str(clip)])
        parts.append(
            f"[{i}:v]fps={args.fps},"
            f"scale={args.width}:{args.height}:force_original_aspect_ratio=increase,"
            f"crop={args.width}:{args.height},format=yuv420p,setsar=1[v{i}];"
            f"[{i}:a]aresample=48000[a{i}];"
        )
        labels.append(f"[v{i}][a{i}]")

    graph = "\n".join(parts) + "\n" + "".join(labels) + f"concat=n={len(clips)}:v=1:a=1[v][a]\n"
    filter_file = out.with_name("concat.filter.txt")
    filter_file.write_text(graph, encoding="utf-8")

    cmd.extend([
        "-filter_complex_script", str(filter_file),
        "-map", "[v]", "-map", "[a]",
        "-c:v", "libx264", "-crf", "17", "-preset", "medium",
        "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
        str(out),
    ])
    subprocess.run(cmd, check=True)
    print(f"Joined {len(clips)} clip(s) -> {out} (order saved to {order_file.name})")


if __name__ == "__main__":
    main()
