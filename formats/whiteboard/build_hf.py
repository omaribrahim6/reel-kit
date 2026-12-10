"""Build hf/index.html for {{SLUG}}: A-roll + captions + B-roll scenes anchored to words.cut.json.

Run from the studio root:
  .venv/Scripts/python videos/{{SLUG}}/build_hf.py
"""
import pathlib
import shutil
import sys

VIDEO_DIR = pathlib.Path(__file__).resolve().parent
STUDIO_ROOT = VIDEO_DIR.parent.parent
sys.path.insert(0, str(STUDIO_ROOT / "tools"))

from render_helpers import (  # noqa: E402
    build_captions,
    load_cut_words,
    probe_duration,
    render_hf_html,
    word_time,
)

CUT_MP4 = VIDEO_DIR / "work" / "cut.mp4"
WORDS_CUT = VIDEO_DIR / "work" / "words.cut.json"
HF_DIR = VIDEO_DIR / "hf"

# Ensure cut.mp4 is inside hf/assets/
shutil.copy2(CUT_MP4, HF_DIR / "assets" / "cut.mp4")

DUR = probe_duration(CUT_MP4)
WORDS = load_cut_words(
    WORDS_CUT,
    extra_fixes={
        # Add reel-specific WhisperX spelling fixes here, e.g. "proper": "purple"
    },
)
cap_html, cap_js, n_caps = build_captions(WORDS, DUR)

# Helper: t(word_index, 's'|'e') looks up exact word edge on cut.mp4
t = lambda idx, edge="s": word_time(WORDS, idx, edge)

# ---------- B-roll scenes: (id, start_s, end_s, class, inner_html) ----------
# Classes: 'ov' (overlay on talking head), 'wb' (beige whiteboard #F8F8F1),
#          'dark' (#121114 dark card), 'ghbg' (#0d1117 GitHub card)
# Keep stamps/badges above y=1220px so nothing overlaps captions at y=1360px.
# Gaps < 0.60s between consecutive scenes are closed automatically (no face flashes).
SCENES = [
    # ("hook", 0.10, 4.50, "ov", '<div class="pop bignum" data-at="0.50" style="top:1100px">BIG STAT</div>'),
]

# ---------- Section top labels: (id, start_s, end_s, html_text) ----------
LABELS = [
    # ("l1", 10.0, 30.0, "<b>1</b> Step One"),
]

# Optional custom GSAP animations (e.g. screenshot zoom/scroll)
EXTRA_JS = ""

out = render_hf_html(
    out_path=HF_DIR / "index.html",
    duration=DUR,
    scenes=SCENES,
    labels=LABELS,
    cap_html=cap_html,
    cap_js=cap_js,
    extra_js=EXTRA_JS,
)
print(f"{n_caps} caption groups, {len(SCENES)} scenes ({DUR}s) -> {out}")
