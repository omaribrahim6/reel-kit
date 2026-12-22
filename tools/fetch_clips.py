"""Download social clips / reference reels via yt-dlp (Instagram, TikTok, YouTube, X)
and optionally normalize them into lightweight 3x3 wall tiles for HyperFrames.

Works identically on Windows and Linux using the `yt_dlp` Python package inside `.venv`
(installed by `tools/setup.py`), with fallback to a `yt-dlp` binary on PATH.

Usage:
  # Download one or more reels into a folder
  python tools/fetch_clips.py -o videos/002-slug/broll/reels URL1 URL2 ...

  # Download 8 reels from a text file (one URL per line) and render 360x640 muted wall tiles
  python tools/fetch_clips.py --from-file urls.txt -o videos/002-slug/hf/assets/wall --wall-grid
"""
import argparse
import json
import pathlib
import re
import shutil
import subprocess
import sys


def load_urls(cli_urls, from_file):
    urls = list(cli_urls or [])
    if from_file:
        for line in pathlib.Path(from_file).read_text(encoding="utf-8-sig").splitlines():
            s = line.strip()
            if s and not s.startswith("#"):
                urls.append(s)
    # Deduplicate preserving order
    seen, out = set(), []
    for u in urls:
        if u not in seen:
            seen.add(u)
            out.append(u)
    return out


def slug_from_url(url, idx):
    m = re.search(r"/(?:reel|p|shorts|video)/([A-Za-z0-9_-]+)", url)
    if m:
        return m.group(1)
    m = re.search(r"[?&]v=([A-Za-z0-9_-]+)", url)
    if m:
        return m.group(1)
    return f"clip-{idx:02d}"


def download_one(url, out_dir, stem, write_info=False):
    out_tmpl = str(out_dir / f"{stem}.%(ext)s")
    try:
        import yt_dlp  # noqa: PLC0415

        opts = {
            "outtmpl": out_tmpl,
            "format": "bv*[ext=mp4]+ba[ext=m4a]/b[ext=mp4]/bv*+ba/b",
            "merge_output_format": "mp4",
            "writeinfojson": write_info,
            "quiet": True,
            "no_warnings": True,
        }
        with yt_dlp.YoutubeDL(opts) as ydl:
            info = ydl.extract_info(url, download=True)
            path = pathlib.Path(ydl.prepare_filename(info)).with_suffix(".mp4")
            if not path.exists():
                matches = sorted(out_dir.glob(f"{stem}.*"))
                path = next((p for p in matches if p.suffix.lower() in {".mp4", ".mkv", ".webm", ".mov"}), path)
            return path, info
    except ImportError:
        exe = shutil.which("yt-dlp") or shutil.which("yt-dlp.exe")
        if not exe:
            raise SystemExit(
                "yt-dlp is not installed. Run:\n"
                f"  {sys.executable} tools/setup.py"
            )
        cmd = [
            exe,
            "-f", "bv*[ext=mp4]+ba[ext=m4a]/b[ext=mp4]/bv*+ba/b",
            "--merge-output-format", "mp4",
            "-o", out_tmpl,
        ]
        if write_info:
            cmd.append("--write-info-json")
        cmd += ["--", url]
        subprocess.run(cmd, check=True)
        matches = [p for p in sorted(out_dir.glob(f"{stem}.*")) if p.suffix.lower() in {".mp4", ".mkv", ".webm", ".mov"}]
        if not matches:
            raise RuntimeError(f"Download succeeded but no video file found for {stem}")
        return matches[0], {"webpage_url": url}


def make_wall_tile(src_path, dst_path, width=360, height=640, fps=30, max_duration=5.0):
    """Center-crop and transcode a clip into a lightweight muted VP9 WebM tile for HyperFrames.

    VP9 WebM decodes natively in Chromium / HyperFrames without authoring-proxy errors.
    """
    vf = (
        f"scale={width}:{height}:force_original_aspect_ratio=increase,"
        f"crop={width}:{height},fps={fps},format=yuv420p"
    )
    cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-i", str(src_path),
        "-t", f"{max_duration:.2f}",
        "-vf", vf,
        "-an",
        "-c:v", "libvpx-vp9", "-crf", "32", "-b:v", "0", "-deadline", "realtime", "-cpu-used", "6",
        str(dst_path),
    ]
    subprocess.run(cmd, check=True)


def main():
    ap = argparse.ArgumentParser(description="Download clips/reels via yt-dlp and optionally prepare 3x3 wall tiles.")
    ap.add_argument("urls", nargs="*", help="One or more reel/video URLs")
    ap.add_argument("--from-file", help="Text file containing one URL per line")
    ap.add_argument("-o", "--out", required=True, help="Output directory")
    ap.add_argument("--info", action="store_true", help="Also write yt-dlp .info.json metadata")
    ap.add_argument("--wall-grid", action="store_true", help="Also transcode lightweight 360x640 muted tiles + manifest.json")
    ap.add_argument("--tile-width", type=int, default=360, help="Tile width for --wall-grid (default 360)")
    ap.add_argument("--tile-height", type=int, default=640, help="Tile height for --wall-grid (default 640)")
    ap.add_argument("--max-duration", type=float, default=5.0, help="Max tile duration in seconds (default 5.0)")
    ap.add_argument("--keep-raw", action="store_true", help="Keep full-res downloads when --wall-grid is used")
    args = ap.parse_args()

    urls = load_urls(args.urls, args.from_file)
    if not urls:
        ap.error("Provide at least one URL or --from-file")

    out_dir = pathlib.Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    raw_dir = (out_dir / "_raw") if args.wall_grid else out_dir
    raw_dir.mkdir(parents=True, exist_ok=True)

    manifest = []
    try:
        for idx, url in enumerate(urls, start=1):
            stem = slug_from_url(url, idx)
            print(f"[{idx}/{len(urls)}] Downloading {stem} ({url})...")
            raw_path, info = download_one(url, raw_dir, stem, write_info=args.info)

            entry = {
                "id": stem,
                "url": url,
                "uploader": (info or {}).get("uploader") or (info or {}).get("channel"),
                "file": raw_path.name,
            }
            if args.wall_grid:
                tile_path = out_dir / f"tile-{idx:02d}-{stem}.webm"
                make_wall_tile(
                    raw_path, tile_path,
                    width=args.tile_width, height=args.tile_height,
                    max_duration=args.max_duration,
                )
                entry["tile"] = tile_path.name
                print(f"  -> tile: {tile_path}")
            else:
                print(f"  -> saved: {raw_path}")
            manifest.append(entry)
    finally:
        if args.wall_grid:
            if not args.keep_raw:
                shutil.rmtree(raw_dir, ignore_errors=True)
            if manifest:
                manifest_path = out_dir / "manifest.json"
                manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
                print(f"Wrote {len(manifest)} tiles + manifest -> {manifest_path}")


if __name__ == "__main__":
    main()
