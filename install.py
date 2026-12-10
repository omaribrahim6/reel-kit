#!/usr/bin/env python3
"""Cross-platform drop-in installer for Reel Kit (macOS, Linux, Windows).

Installs the `reels-studio` universal skill into detected agent harnesses
(Claude Code, Codex, Gemini/Antigravity, Cursor, OpenCode, ~/.agents) or a
project-local directory, and optionally runs `tools/setup.py --check`.
"""
import argparse
import pathlib
import shutil
import subprocess
import sys

REPO_ROOT = pathlib.Path(__file__).resolve().parent
SKILLS_SRC = REPO_ROOT / "skills"
MARK = ".reel-kit-source"


def harness_skill_dirs(home):
    return {
        "claude": home / ".claude" / "skills",
        "codex": home / ".codex" / "skills",
        "gemini": home / ".gemini" / "skills",
        "cursor": home / ".cursor" / "skills",
        "opencode": home / ".config" / "opencode" / "skills",
        "agents": home / ".agents" / "skills",
    }


def resolve_destinations(home, target_arg, local_dir):
    if local_dir:
        base = pathlib.Path(local_dir).expanduser().resolve()
        return [base / ".agents" / "skills", base / ".claude" / "skills"]
    mapping = harness_skill_dirs(home)
    if target_arg == "detected":
        found = [p for p in mapping.values() if p.parent.exists()]
        return found or [mapping["agents"]]
    if target_arg == "all":
        return list(mapping.values())
    out = []
    for raw in target_arg.split(","):
        key = raw.strip().lower()
        if key not in mapping:
            raise SystemExit(f"Unknown target '{key}'. Options: detected, all, {', '.join(mapping)}")
        out.append(mapping[key])
    return out


def main():
    ap = argparse.ArgumentParser(description="Install Reel Kit skill into detected AI agent harnesses.")
    ap.add_argument(
        "--target", default="detected",
        help="Global harness targets: detected (default), all, or comma-separated claude,codex,gemini,cursor,opencode,agents",
    )
    ap.add_argument("--local", default=None, help="Install skill into a specific project directory")
    ap.add_argument("--home", default=None, help="Override home directory (useful for testing)")
    ap.add_argument("--skip-check", action="store_true", help="Skip running tools/setup.py --check")
    ap.add_argument("--force", action="store_true", help="Overwrite existing skill with the same name")
    args = ap.parse_args()

    home = pathlib.Path(args.home).expanduser().resolve() if args.home else pathlib.Path.home()
    destinations = resolve_destinations(home, args.target, args.local)

    skill_dirs = sorted(p for p in SKILLS_SRC.iterdir() if p.is_dir() and (p / "SKILL.md").is_file())
    print("Installing Reel Kit skill:")
    for dest_root in destinations:
        dest_root.mkdir(parents=True, exist_ok=True)
        for src in skill_dirs:
            dst = dest_root / src.name
            if dst.exists() and not (dst / MARK).exists() and not args.force:
                print(f"  [SKIP] {dst} (exists and was not installed by reel-kit; pass --force to overwrite)")
                continue
            if dst.exists():
                shutil.rmtree(dst)
            shutil.copytree(src, dst)
            (dst / MARK).write_text(f"reel-kit:skills/{src.name}\n", encoding="utf-8")
            print(f"  [OK]   {dst}")

    if not args.skip_check:
        print("\nChecking Reel Kit toolchain:")
        subprocess.run([sys.executable, str(REPO_ROOT / "tools" / "setup.py"), "--check"], check=False)

    print("\nNext step: scaffold your first reel with:")
    print("  python3 tools/new_video.py my-first-reel --format whiteboard")
    return 0


if __name__ == "__main__":
    sys.exit(main())
