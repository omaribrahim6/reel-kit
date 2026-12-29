"""Audio mastering: bring a reel to -14 LUFS and optionally mix music 11 dB under the voice.

ffmpeg's one-pass loudnorm usually lands around 1 LU quiet, so the finished audio is measured and corrected.

Supports:
1. Voice + music (with optional beat-drop alignment):
   .venv/Scripts/python tools/mix.py videos/<slug>/out/render.mp4 music/hype/track.mp3 videos/<slug>/out/final.mp4 --drop 32.4 --land 5.1
2. Voice-only (when adding Instagram/TikTok in-app audio later):
   .venv/Scripts/python tools/mix.py videos/<slug>/out/render.mp4 --voice-only videos/<slug>/out/final.mp4
"""
import argparse
import math
import pathlib
import re
import subprocess
import sys
import tempfile

TARGET_LUFS = -14.0
TOLERANCE = 0.3     # LU either side of the target
PEAK_LIMIT = 0.80   # about -1.9 dB, which leaves room for AAC to overshoot and stay under -1 dBTP
MAX_PASSES = 8      # speech needs one or two; the limiter eats part of each step on very uneven audio


def measure_lufs(path):
    log = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-vn", "-af", "ebur128=framelog=quiet",
                          "-f", "null", "-"], capture_output=True, text=True, check=True).stderr
    return float(re.findall(r"I:\s+(-?[\d.]+|-?inf|nan) LUFS", log)[-1])


def master(video, inputs, graph, out_path, duration=None):
    """Mix `graph` down once, then set its gain until the finished file measures TARGET_LUFS."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    trim = ["-t", f"{duration:.3f}"] if duration else []
    with tempfile.TemporaryDirectory() as tmp:
        premix = pathlib.Path(tmp) / "premix.wav"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", video, *inputs, "-filter_complex", graph,
                        "-map", "[a]", "-ar", "48000", "-c:a", "pcm_f32le", *trim, str(premix)], check=True)
        level = measure_lufs(premix)
        if not math.isfinite(level) or level <= -69:
            sys.exit(f"{video} has no audible voice to master")
        gain = TARGET_LUFS - level
        for _ in range(MAX_PASSES):
            limiter = (f"volume={gain:.3f}dB,aresample=192000,"
                       f"alimiter=limit={PEAK_LIMIT}:attack=3:release=60:level=disabled,aresample=48000")
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", video, "-i", str(premix), "-map", "0:v", "-map", "1:a",
                            "-c:v", "copy", "-af", limiter, "-c:a", "aac", "-b:a", "192k", *trim,
                            "-movflags", "+faststart", str(out_path)], check=True)
            level = measure_lufs(out_path)
            if abs(TARGET_LUFS - level) <= TOLERANCE:
                break
            gain += TARGET_LUFS - level
    if abs(TARGET_LUFS - level) > TOLERANCE:
        print(f"WARNING: wanted {TARGET_LUFS} LUFS but reached {level:.1f} after {MAX_PASSES} passes", file=sys.stderr)
    return level


def main():
    ap = argparse.ArgumentParser(description="Normalize voice and optionally mix background music.")
    ap.add_argument("video", help="Input rendered MP4 (e.g. videos/<slug>/out/render.mp4)")
    ap.add_argument("music_or_out", help="Music track path, OR output path when --voice-only is set")
    ap.add_argument("out", nargs="?", default=None, help="Output MP4 path (when music track is given)")
    ap.add_argument("--voice-only", action="store_true", help="Normalize voice to -14 LUFS without adding music")
    ap.add_argument("--drop", type=float, default=None, help="Seconds into music track where beat drop happens")
    ap.add_argument("--land", type=float, default=0.0, help="Seconds into video where beat drop should land")
    ap.add_argument("--under", type=float, default=11.0, help="dB the music sits under the voice (default 11)")
    args = ap.parse_args()

    if args.voice_only:
        out_path = pathlib.Path(args.out or args.music_or_out)
        level = master(args.video, [], f"[0:a]loudnorm=I={TARGET_LUFS}:TP=-1.5:LRA=11[a]", out_path)
        print(f"voice at {level:.1f} LUFS (no music) -> {out_path}")
        return

    if not args.out:
        raise SystemExit("Provide both <music> and <out>, or pass --voice-only.")

    music_path = args.music_or_out
    out_path = pathlib.Path(args.out)

    music_lufs = TARGET_LUFS - args.under
    dur = float(subprocess.check_output([
        "ffprobe", "-v", "error",
        "-show_entries", "format=duration",
        "-of", "csv=p=0",
        args.video,
    ]).decode().strip())

    shift = 0.0 if args.drop is None else args.drop - args.land
    music_in = ["-ss", f"{shift:.3f}"] if shift > 0 else []
    delay = f"adelay={int(-shift * 1000)}:all=1," if shift < 0 else ""
    fade_out = max(0.0, dur - 1.2)

    graph = (
        f"[0:a]loudnorm=I={TARGET_LUFS}:TP=-1.5:LRA=11[v];"
        f"[1:a]{delay}loudnorm=I={music_lufs}:TP=-1.5:LRA=11,afade=t=in:d=0.3,"
        f"afade=t=out:st={fade_out:.2f}:d=1.2[m];"
        f"[v][m]amix=inputs=2:duration=first:normalize=0[a]"
    )
    level = master(args.video, [*music_in, "-i", music_path], graph, out_path, dur)
    print(f"{level:.1f} LUFS, music {args.under} dB under voice, shift {shift:+.2f}s -> {out_path}")


if __name__ == "__main__":
    main()
