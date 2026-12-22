"""Scaffold a new video folder under videos/<NNN>-<slug>/ ready for scripting and editing.

Usage:
  .venv/Scripts/python tools/new_video.py my-first-reel
  .venv/Scripts/python tools/new_video.py 002-my-first-reel
  .venv/Scripts/python tools/new_video.py fastsh-review --format splitcard
"""
import argparse
import pathlib
import re
import shutil

STUDIO_ROOT = pathlib.Path(__file__).resolve().parent.parent
VIDEOS_DIR = STUDIO_ROOT / "videos"
TEMPLATES_DIR = STUDIO_ROOT / "templates"
FORMATS_DIR = STUDIO_ROOT / "formats"
FORMATS = sorted(p.parent.name for p in FORMATS_DIR.glob("*/build_hf.py"))


def next_number():
    nums = []
    if VIDEOS_DIR.exists():
        for p in VIDEOS_DIR.iterdir():
            if p.is_dir():
                m = re.match(r"^(\d+)-", p.name)
                if m:
                    nums.append(int(m.group(1)))
    return (max(nums) + 1) if nums else 1


def slugify(text):
    text = text.strip().lower()
    text = re.sub(r"[^a-z0-9]+", "-", text).strip("-")
    return text or "untitled"


def main():
    ap = argparse.ArgumentParser(description="Create a new video workspace under videos/.")
    ap.add_argument("name", help="Video slug (e.g. 'my-first-reel' or '002-my-first-reel')")
    ap.add_argument("--format", choices=FORMATS, default="whiteboard",
                    help="Edit format, one folder under formats/ (see formats/README.md)")
    args = ap.parse_args()

    if re.match(r"^\d{3}-", args.name):
        folder_name = slugify(args.name)
    else:
        folder_name = f"{next_number():03d}-{slugify(args.name)}"

    target = VIDEOS_DIR / folder_name
    if target.exists():
        raise SystemExit(f"Already exists: {target}")

    for sub in ("raw", "work", "broll", "out", "hf/assets/img"):
        (target / sub).mkdir(parents=True, exist_ok=True)

    # Copy reusable HyperFrames starter (package.json, hyperframes.json, fonts)
    shutil.copytree(TEMPLATES_DIR / "hf", target / "hf", dirs_exist_ok=True)

    # Copy SCRIPT.md and build_hf.py starters
    script_tpl = (TEMPLATES_DIR / "SCRIPT.template.md").read_text(encoding="utf-8")
    (target / "SCRIPT.md").write_text(script_tpl.replace("{{TITLE}}", folder_name).replace("{{FORMAT}}", args.format), encoding="utf-8")

    build_tpl = (FORMATS_DIR / args.format / "build_hf.py").read_text(encoding="utf-8")
    (target / "build_hf.py").write_text(build_tpl.replace("{{SLUG}}", folder_name), encoding="utf-8")

    print(f"Created video workspace: {target}")
    print(f"  1. Write script in:   {target / 'SCRIPT.md'}")
    print(f"  2. Drop raw clips in: {target / 'raw'}")
    print(f"  3. Build edit with:   {target / 'build_hf.py'}")


if __name__ == "__main__":
    main()
