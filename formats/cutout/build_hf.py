"""Build hf/index.html for {{SLUG}} in the cutout format.

Spec: formats/cutout/README.md (study formats/cutout/reference/ first)
Run from the studio root, after cutting:
  npx --yes hyperframes@0.10.15 remove-background videos/{{SLUG}}/work/cut.mp4 -o videos/{{SLUG}}/hf/assets/cutout.webm
  .venv/Scripts/python videos/{{SLUG}}/build_hf.py
"""
import pathlib
import shutil
import sys

VIDEO_DIR = pathlib.Path(__file__).resolve().parent
STUDIO_ROOT = VIDEO_DIR.parent.parent
sys.path.insert(0, str(STUDIO_ROOT / "tools"))
sys.path.insert(0, str(STUDIO_ROOT / "formats" / "cutout"))

from render_helpers import load_cut_words, probe_duration, render_hf_html, word_time  # noqa: E402
from cutout import (  # noqa: E402
    TEMPLATE, bg_cls, captions, count, faces, head, label, moves_js, overlays_js, shot, spot, stack, sweep, title,
)

CUT_MP4 = VIDEO_DIR / "work" / "cut.mp4"
WORDS_CUT = VIDEO_DIR / "work" / "words.cut.json"
HF_DIR = VIDEO_DIR / "hf"
CUTOUT = HF_DIR / "assets" / "cutout.webm"

if not CUTOUT.exists():
    sys.exit(f"Missing {CUTOUT}. Make it first (local, free, ~1.4 fps on CPU):\n"
             f"  npx --yes hyperframes@0.10.15 remove-background {CUT_MP4} -o {CUTOUT}")
shutil.copy2(CUT_MP4, HF_DIR / "assets" / "cut.mp4")

DUR = probe_duration(CUT_MP4)
WORDS = load_cut_words(WORDS_CUT, extra_fixes={})
t = lambda idx, edge="s": word_time(WORDS, idx, edge)

# Words that go in the black caption box (repo names, the CTA keyword). One word per caption.
HIGHLIGHT = {
    # 12, 40,
}
cap_html, cap_js, n_caps = captions(WORDS, DUR, highlight=HIGHLIGHT)

# Cutout placement, hard cuts: (start_s, "full" | "big" | "right" | "left" | "low").
# "full" over no scene = plain talking head (the plate shows through). Shrink to a corner over dense pages.
MOVES = [
    (0, "big"),
    # (t(20), "full"),
    # (t(30), "right"),
]

# ---------- Content BEHIND presenter: (id, start_s, end_s, bg_cls(dim?), inner_html) ----------
# Leave gaps for plain talking-head beats. Change something every 1.5 to 3 s. See README "Components".
#   faces("assets/img/a.jpg", "assets/img/b.jpg", ...)          hook grid of the people behind the tools
#   shot("assets/img/repo.png", [(t(30), 0, 1.15), (t(34), -600, 1)],
#        sweep(40, 780, 640, 60, t(35), t(37)))                 GitHub page at phone width, pans + highlighter
#   stack([("assets/img/x.png", t(50)), ("assets/img/y.png", t(52))])
SCENES = [
    # ("hook", t(0), t(15, "e"), bg_cls(dim=True), faces(...)),
]

# ---------- Overlays ABOVE presenter: (id, start_s, end_s, inner_html), never overlapping each other ----------
#   title(["Make your Claude Code build", "like a 100X engineer"], t(0))
#   head("THE FOUR HORSEMEN", t(40))   label("GARRY TAN", 80, 520, t(44))   spot(24, 300, 1032, 170, t(35), t(38))
#   count(["0.2M", "1.0M"], [t(62)], "STARS")
OVERLAYS = [
    # ("o-hook", t(0), t(15, "e"), title(["Line one", "line two"], t(0))),
]

out = render_hf_html(
    out_path=HF_DIR / "index.html",
    duration=DUR,
    scenes=SCENES,
    labels=OVERLAYS,
    cap_html=cap_html,
    cap_js=cap_js,
    extra_js=moves_js(MOVES) + "\n" + overlays_js(OVERLAYS),
    template_path=TEMPLATE,
)
print(f"{n_caps} captions, {len(SCENES)} scenes, {len(OVERLAYS)} overlays, {len(MOVES)} moves ({DUR}s) -> {out}")
