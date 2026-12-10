"""Build hf/index.html for {{SLUG}} (editorial format — formats/editorial/README.md).

Run after Stage 3 (work/cut.mp4 + work/words.cut.json) and an approved Storyboard table in SCRIPT.md:
  .venv/bin/python videos/{{SLUG}}/build_hf.py

Optional prep steps depending on your storyboard:
  - Behind-head text / magazine cover:
      python tools/cutout_matte.py videos/{{SLUG}}/work/cut.mp4 videos/{{SLUG}}/hf/assets/matte_hook.webm --start 0 --end 6
  - Opt-in FFmpeg colour grade + slider reveal (only if explicitly requested in storyboard):
      python tools/grade.py videos/{{SLUG}}/work/cut.mp4 videos/{{SLUG}}/hf/assets/warm.webm --preset warm --no-audio
  - 3x3 wall of reels:
      python tools/fetch_clips.py --from-file urls.txt -o videos/{{SLUG}}/hf/assets/wall --wall-grid
"""
import pathlib
import shutil
import sys

VIDEO_DIR = pathlib.Path(__file__).resolve().parent
STUDIO_ROOT = VIDEO_DIR.parent.parent
sys.path.insert(0, str(STUDIO_ROOT))

from formats.editorial.editorial import render_editorial_html  # noqa: E402
from tools import fx  # noqa: E402
from tools.render_helpers import load_cut_words, probe_duration, word_time  # noqa: E402

WORK = VIDEO_DIR / "work"
HF = VIDEO_DIR / "hf"
ASSETS = HF / "assets"
ASSETS.mkdir(parents=True, exist_ok=True)

cut_mp4 = WORK / "cut.mp4"
if not (ASSETS / "cut.mp4").exists():
    shutil.copy2(cut_mp4, ASSETS / "cut.mp4")

DUR = probe_duration(cut_mp4)
WORDS = load_cut_words(WORK / "words.cut.json", extra_fixes={})


def t(idx, edge="s"):
    return word_time(WORDS, idx, edge)


# 1. Windowed person-segmentation mattes for behind-head beats: (src, start, dur)
MATTES = [
    # ("assets/matte_hook.webm", 0.0, 6.0),
]

# 2. Elements tucked BEHIND the speaker's head (z=1, active during a matte window)
BEHIND = [
    # fx.behind_head_text(["Text behind", "your head"], t(0), t(10), style="serif", top=220),
    # fx.magazine_cover_behind("CLAUDE", t(20), t(28)),
]

# 3. Opt-in colour-grade slider reveals (z=3) — never auto-applied per NOTES.md
GRADES = [
    # fx.slider_reveal("assets/warm.webm", t(12), t(13.5), t(18), media_start=t(12)),
]

# 4. Foreground editorial overlays (z=4)
FG = [
    # fx.prompt_bar("make it more aesthetic", t(6), t(8), t(10)),
    # fx.tool_badge("FFmpeg", t(11), t(14), icon="ffmpeg"),
    # fx.github_repo_card("openai", "whisper", "Robust Speech Recognition", "111k", "13.7k", t(15), t(19)),
]

# 5. Transitions (whip pans, etc.)
EXTRA_JS = "\n".join([
    # fx.whip_pan_js("#stage", t(19), direction="left"),
])

out_html, n_caps = render_editorial_html(
    HF / "index.html",
    DUR,
    WORDS,
    mattes=MATTES,
    behind=BEHIND,
    grades=GRADES,
    fg=FG,
    extra_js=EXTRA_JS,
    caption_style="clean",
)
print(f"Built {out_html} ({DUR:.2f}s, {n_caps} captions)")
