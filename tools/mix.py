"""Audio mastering: normalize voice to reel loudness (-14 LUFS) and optionally mix music 11 dB under.

Supports:
1. Voice + music (with optional beat-drop alignment):
   .venv/Scripts/python tools/mix.py videos/<slug>/out/render.mp4 music/hype/track.mp3 videos/<slug>/out/final.mp4 --drop 32.4 --land 5.1
2. Voice-only (when adding Instagram/TikTok in-app audio later):
   .venv/Scripts/python tools/mix.py videos/<slug>/out/render.mp4 --voice-only videos/<slug>/out/final.mp4
"""
import argparse
import pathlib
import subprocess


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

    voice_lufs = -14.0

    if args.voice_only:
        out_path = pathlib.Path(args.out or args.music_or_out)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        graph = f"[0:a]loudnorm=I={voice_lufs}:TP=-1.5:LRA=11,alimiter=limit=0.95[a]"
        subprocess.run([
            "ffmpeg", "-v", "error", "-y", "-i", args.video,
            "-filter_complex", graph,
            "-map", "0:v", "-map", "[a]",
            "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
            str(out_path),
        ], check=True)
        print(f"voice normalized to {voice_lufs} LUFS (no music) -> {out_path}")
        return

    if not args.out:
        raise SystemExit("Provide both <music> and <out>, or pass --voice-only.")

    music_path = args.music_or_out
    out_path = pathlib.Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    music_lufs = voice_lufs - args.under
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
        f"[0:a]loudnorm=I={voice_lufs}:TP=-1.5:LRA=11[v];"
        f"[1:a]{delay}loudnorm=I={music_lufs}:TP=-1.5:LRA=11,afade=t=in:d=0.3,"
        f"afade=t=out:st={fade_out:.2f}:d=1.2[m];"
        f"[v][m]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[a]"
    )
    subprocess.run([
        "ffmpeg", "-v", "error", "-y", "-i", args.video, *music_in, "-i", music_path,
        "-filter_complex", graph,
        "-map", "0:v", "-map", "[a]",
        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
        "-t", f"{dur:.3f}", str(out_path),
    ], check=True)
    print(f"music {args.under} dB under voice, shift {shift:+.2f}s -> {out_path}")


if __name__ == "__main__":
    main()
