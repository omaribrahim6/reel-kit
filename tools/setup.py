"""Cross-platform setup and environment doctor for Reels Studio (Windows + Linux).

Installs missing lightweight Python toolkit dependencies (yt-dlp) into the active
environment without disturbing PyTorch/WhisperX, and verifies every binary and OFL font
needed by all formats and editing capabilities.

Usage:
  .venv/bin/python tools/setup.py          # Linux / macOS: install missing deps + verify
  .venv\\Scripts\\python.exe tools\\setup.py # Windows: install missing deps + verify
  .venv/bin/python tools/setup.py --check  # Read-only audit (no installs)
"""
import argparse
import importlib.util
import pathlib
import platform
import shutil
import subprocess
import sys

STUDIO_ROOT = pathlib.Path(__file__).resolve().parent.parent
FONTS_DIR = STUDIO_ROOT / "templates" / "hf" / "assets" / "fonts"

REQUIRED_FONTS = [
    "Montserrat.ttf",
    "Virgil.woff2",
    "Inter.ttf",
    "GeistPixel-Square.ttf",
    "Silkscreen-Bold.ttf",
    "GeistMono.ttf",
    "Oswald.ttf",
    "InstrumentSerif.ttf",
]


def find_bin(*names):
    for name in names:
        hit = shutil.which(name)
        if hit:
            return hit
    return None


def install_python_pkg(pkg):
    uv = find_bin("uv", "uv.exe")
    if uv:
        cmd = [uv, "pip", "install", "--python", sys.executable, pkg]
    else:
        cmd = [sys.executable, "-m", "pip", "install", "-U", pkg]
    print(f"Installing {pkg}: {' '.join(cmd)}")
    subprocess.run(cmd, check=True)


def node_version_ok(version):
    """HyperFrames 0.10.15 refuses to start on anything older than Node 22.19."""
    parts = version.strip().lstrip("v").split(".")
    return len(parts) >= 2 and all(p.isdigit() for p in parts[:2]) and (int(parts[0]), int(parts[1])) >= (22, 19)


def python_version_ok(version):
    """WhisperX supports Python 3.10 to 3.13."""
    return (3, 10) <= tuple(version[:2]) < (3, 14)


def has_module(name):
    return importlib.util.find_spec(name) is not None


def main():
    ap = argparse.ArgumentParser(description="Verify and install Reels Studio toolkit dependencies.")
    ap.add_argument("--check", action="store_true", help="Check only; do not install missing packages.")
    args = ap.parse_args()

    is_win = platform.system() == "Windows"
    failures = []
    warnings = []

    print(f"Reels Studio setup ({platform.system()} / Python {sys.version.split()[0]})")
    print(f"Interpreter: {sys.executable}")
    if not python_version_ok(sys.version_info):
        failures.append("Python 3.10 to 3.13 is required (WhisperX does not support this version)")

    # 1. yt-dlp (prefer Python module inside .venv so Windows & Linux never hit PATH issues)
    if not has_module("yt_dlp"):
        if args.check:
            if find_bin("yt-dlp", "yt-dlp.exe"):
                warnings.append("yt_dlp Python module missing in venv (CLI binary found on PATH; run setup.py to install into venv)")
            else:
                failures.append("yt-dlp missing (run tools/setup.py without --check)")
        else:
            try:
                install_python_pkg("yt-dlp")
            except Exception as exc:
                failures.append(f"Failed to install yt-dlp: {exc}")

    if has_module("yt_dlp"):
        import yt_dlp  # noqa: PLC0415
        print(f"  [OK] yt_dlp (Python module {yt_dlp.version.__version__})")
    elif find_bin("yt-dlp", "yt-dlp.exe"):
        print(f"  [OK] yt-dlp (CLI: {find_bin('yt-dlp', 'yt-dlp.exe')})")

    # 2. Core binaries
    checks = [
        ("ffmpeg", ("ffmpeg", "ffmpeg.exe"), "Install FFmpeg and add to PATH (winget install Gyan.FFmpeg on Windows)"),
        ("ffprobe", ("ffprobe", "ffprobe.exe"), "Install FFmpeg/ffprobe and add to PATH"),
        ("node", ("node", "node.exe"), "Install Node.js LTS (winget install OpenJS.NodeJS.LTS on Windows)"),
        ("npm", ("npm", "npm.cmd"), "Installed with Node.js"),
        ("npx", ("npx", "npx.cmd"), "Installed with Node.js / npm"),
    ]
    for label, names, hint in checks:
        hit = find_bin(*names)
        if hit:
            print(f"  [OK] {label}: {hit}")
        else:
            failures.append(f"{label} not found on PATH. {hint}")

    node = find_bin("node", "node.exe")
    if node:
        version = subprocess.run([node, "--version"], capture_output=True, text=True, check=False).stdout.strip()
        if not node_version_ok(version):
            failures.append(f"Node.js 22.19 or newer is required, found {version or 'an unknown version'}")

    # 3. Python media libraries (in .venv)
    for mod, required in (("PIL", True), ("whisperx", False)):
        if has_module(mod):
            print(f"  [OK] Python module: {mod}")
        elif required:
            if args.check:
                failures.append(f"Python module '{mod}' (Pillow) missing in {sys.executable}")
            else:
                try:
                    install_python_pkg("pillow")
                    print(f"  [OK] Python module: {mod} (installed)")
                except Exception as exc:
                    failures.append(f"Failed to install pillow: {exc}")
        else:
            warnings.append(f"Python module '{mod}' not in {sys.executable} (expected when not using .venv)")

    # 4. Bundled OFL fonts
    missing_fonts = [f for f in REQUIRED_FONTS if not (FONTS_DIR / f).exists()]
    if missing_fonts:
        failures.append(f"Missing fonts in {FONTS_DIR}: {', '.join(missing_fonts)} (run git pull)")
    else:
        print(f"  [OK] All {len(REQUIRED_FONTS)} OFL fonts present in templates/hf/assets/fonts/")

    # 5. Summary
    if warnings:
        print("\nWarnings:")
        for w in warnings:
            print(f"  [WARN] {w}")

    if failures:
        print("\nMissing requirements:")
        for f in failures:
            print(f"  [FAIL] {f}")
        if is_win:
            print("\nTip (Windows): run with .venv\\Scripts\\python.exe tools\\setup.py")
        raise SystemExit(1)

    print("\nAll Reels Studio capabilities are ready on this machine.")


if __name__ == "__main__":
    main()
