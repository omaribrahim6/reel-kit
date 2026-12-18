"""Save frames from a source reel into a format's reference/ folder, so any model can study the real edit
without the (gitignored) mp4.

Writes, for reference/<id>.mp4:
  <out>/<id>.timeline-NN.jpg   every 0.5 s, 8x4 tiles per sheet, timestamp on each tile
  <out>/<id>.cuts.jpg          the frame after each hard cut / big visual change (up to 24), 6 per row

Usage:
  python tools/ref_frames.py reference/Dgvvi5Txj8U.mp4 formats/cutout/reference
"""
import argparse
import pathlib
import re
import subprocess
import tempfile


FONTS = pathlib.Path(__file__).resolve().parents[1] / "templates" / "hf" / "assets" / "fonts"


def run(cmd):
    return subprocess.run(cmd, cwd=FONTS, check=True, capture_output=True, text=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("out_dir")
    ap.add_argument("--max-cuts", type=int, default=24)
    args = ap.parse_args()

    video = pathlib.Path(args.video).resolve()
    out = pathlib.Path(args.out_dir).resolve()
    out.mkdir(parents=True, exist_ok=True)
    vid = video.stem
    stamp = "drawtext=fontfile=GeistMono.ttf:text='%{pts\\:hms}':x=8:y=8:fontsize=20:fontcolor=white:box=1:boxcolor=black@0.6"

    for old in out.glob(f"{vid}.timeline-*.jpg"):
        old.unlink()
    run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(video),
         "-vf", f"fps=2,scale=270:-1,{stamp},tile=8x4",
         "-q:v", "6", str(out / f"{vid}.timeline-%02d.jpg")])

    # Frames after big visual changes (cuts, card swaps), stamped, tiled 6 wide
    with tempfile.TemporaryDirectory() as tmp:
        res = subprocess.run(["ffmpeg", "-i", str(video), "-vf", "select='gt(scene,0.18)',showinfo", "-f", "null", "-"],
                             capture_output=True, text=True)
        times = [float(m) for m in re.findall(r"pts_time:([0-9.]+)", res.stderr)]
        if len(times) > args.max_cuts:
            step = len(times) / args.max_cuts
            times = [times[int(i * step)] for i in range(args.max_cuts)]
        times = [0.0] + times
        for i, t in enumerate(times):
            label = f"drawtext=fontfile=GeistMono.ttf:text='{t:.1f}s':x=8:y=8:fontsize=24:fontcolor=white:box=1:boxcolor=black@0.6"
            run(["ffmpeg", "-loglevel", "error", "-y", "-ss", f"{t + 0.05:.2f}", "-i", str(video), "-frames:v", "1",
                 "-vf", f"scale=360:-1,{label}", f"{tmp}/c{i:03d}.png"])
        rows = (len(times) + 5) // 6
        run(["ffmpeg", "-loglevel", "error", "-y", "-i", f"{tmp}/c%03d.png",
             "-vf", f"tile=6x{rows}", "-frames:v", "1", "-q:v", "5", str(out / f"{vid}.cuts.jpg")])

    sheets = sorted(out.glob(f"{vid}.timeline-*.jpg"))
    print(f"{vid}: {len(sheets)} timeline sheets, {len(times)} cut frames -> {out}")


if __name__ == "__main__":
    main()
