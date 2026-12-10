"""Build hf/index.html for {{SLUG}} in the splitcard format.

Spec: formats/splitcard/README.md
Run from the studio root:
  .venv/Scripts/python videos/{{SLUG}}/build_hf.py
"""
import pathlib
import shutil
import sys

VIDEO_DIR = pathlib.Path(__file__).resolve().parent
STUDIO_ROOT = VIDEO_DIR.parent.parent
sys.path.insert(0, str(STUDIO_ROOT / "tools"))
sys.path.insert(0, str(STUDIO_ROOT / "formats" / "splitcard"))

from render_helpers import load_cut_words, probe_duration, render_hf_html, word_time  # noqa: E402
from splitcard import (  # noqa: E402
    TEMPLATE, card, checklist, counter, cursor, hl, mark, modes_js, split_captions, t3_compose, t3_thread, zone,
)

CUT_MP4 = VIDEO_DIR / "work" / "cut.mp4"
WORDS_CUT = VIDEO_DIR / "work" / "words.cut.json"
HF_DIR = VIDEO_DIR / "hf"

shutil.copy2(CUT_MP4, HF_DIR / "assets" / "cut.mp4")

DUR = probe_duration(CUT_MP4)
WORDS = load_cut_words(WORDS_CUT, extra_fixes={})
t = lambda idx, edge="s": word_time(WORDS, idx, edge)

# Words that get the highlight chip (one per caption at most, the word that carries the point).
HIGHLIGHT = {
    # 3, 9,
}
cap_html, cap_js, n_caps = split_captions(WORDS, DUR, highlight=HIGHLIGHT)

# Face placement inside the window for this shoot: tune once, check a snapshot.
FACE_Y, FACE_S = 777, 0.86
# Skins: FRAME "brackets" | "handles", HL "pixel" | "pill". Keep one pair for the whole reel.
FRAME, HL = "brackets", "pixel"

# Layout timeline, hard cuts: (start_s, mode, theme).
# mode: "split" | "card" (no face, tall card) | "full" | "cta". theme: "light" | "dark" | "blue" | "paper".
# Switch theme to mark a new section or list item; match it to the topic.
MODES = [
    (0, "split", "light"),
    # (t(40), "full"),
    # (t(55), "split", "dark"),
    # (t(70), "card", "blue"),
    # (t(90), "cta"),
]

# ---------- Top-zone cards: (id, start_s, end_s, "", inner_html) ----------
# Every split/card second needs a card. Change something on it every 1 to 1.5 s. See README "Components".
#   zone(title, card(...))                       card bottom at y=915; zone(..., tall=True) for card mode
#   title, rows = checklist("5 GitHub repos", ["GStack", "Graphify"], [t(10), t(14)]); zone(title, card(rows))
#   counter(["$1,626", "$1,999", "$2,000+"], [t(80), t(82)])
#   mark("Ship agent-written code you can trust", t(20), t(23))
#   card(t3_compose("Reels Studio", "Build the whole house in Blender", (t(30), t(34)),
#                   file=("assets/img/plan.jpg", "floor_plan.jpg", t(29))), height=820)
#   card(t3_thread("Reels Studio", "3D house", [(t(36), "user", "..."), (t(38), "tool", ("Bash ", "blender ...")),
#                                               (t(41), "img", "assets/img/render.png")]), height=820)
#   cursor([(t(28), 760, 980), (t(29), 260, 560), (t(34), 905, 790)])   frame px, put next to the zone
#   <div class="pop sc-sticker" data-at="12.3" data-rot="-4" style="right:60px;top:700px">Same job</div>
#   CTA: <div class="pop sc-cta" data-at="..."><em>comment</em><span class="sc-hl">WORD</span></div>
SCENES = [
    # ("hook", t(0), t(12, "e"), "", zone(card('<div class="sc-pad"><div class="sc-big">Title</div></div>'))),
]

out = render_hf_html(
    out_path=HF_DIR / "index.html",
    duration=DUR,
    scenes=SCENES,
    labels=[],
    cap_html=cap_html,
    cap_js=cap_js,
    extra_js=modes_js(MODES, face_y=FACE_Y, face_s=FACE_S, frame=FRAME, hl=HL),
    template_path=TEMPLATE,
)
print(f"{n_caps} captions, {len(SCENES)} cards, {len(MODES)} layout cuts ({DUR}s) -> {out}")
