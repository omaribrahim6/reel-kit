"""Shared helpers for generating HyperFrames timelines (hf/index.html) across all reels.

Handles:
- Loading words.cut.json and probing cut.mp4 duration
- Fixing common WhisperX tech mishearings (Claude, Codex, T3, Base44, etc.)
- Grouping words into Aiden-style 2-3 word ALL CAPS captions with dynamic font sizing
- Automatically closing micro-gaps (< 0.6s) between B-roll scenes to prevent face flashes
- Searching your labelled photo library (broll/library/catalog.json)
"""
import html
import json
import pathlib
import re
import subprocess

STUDIO_ROOT = pathlib.Path(__file__).resolve().parent.parent
DEFAULT_TEMPLATE = STUDIO_ROOT / "formats" / "whiteboard" / "template.tpl"
LIBRARY_CATALOG = STUDIO_ROOT / "broll" / "library" / "catalog.json"

DEFAULT_TECH_FIXES = {
    "cloud": "Claude",
    "clod": "Claude",
    "codecs": "Codex",
    "codex": "Codex",
    "t3": "T3",
    "github": "GitHub",
    "hyperframes": "HyperFrames",
    "uottawa": "uOttawa",
}


def probe_duration(video_path):
    out = subprocess.check_output([
        "ffprobe", "-v", "error",
        "-show_entries", "format=duration",
        "-of", "csv=p=0",
        str(video_path),
    ])
    return round(float(out.decode().strip()), 2)


def load_cut_words(words_path, extra_fixes=None, merge_pairs=None):
    """Load work/words.cut.json and apply common WhisperX tech-word spelling fixes."""
    raw = json.loads(pathlib.Path(words_path).read_text(encoding="utf-8"))
    fixes = dict(DEFAULT_TECH_FIXES)
    if extra_fixes:
        fixes.update(extra_fixes)

    pairs = {("base", "44"): "Base44", ("t", "3"): "T3"}
    if merge_pairs:
        pairs.update(merge_pairs)

    words = []
    k = 0
    while k < len(raw):
        w = dict(raw[k])
        bare = re.sub(r"[^\w']", "", w["w"])
        low = bare.lower()
        if k + 1 < len(raw):
            nxt_bare = re.sub(r"[^\w']", "", raw[k + 1]["w"]).lower()
            if (low, nxt_bare) in pairs:
                merged = pairs[(low, nxt_bare)]
                tail_punct = re.sub(r"[\w']+", "", raw[k + 1]["w"])
                w["w"] = merged + tail_punct
                w["e"] = raw[k + 1]["e"]
                words.append(w)
                k += 2
                continue
        if bare in fixes:
            w["w"] = w["w"].replace(bare, fixes[bare])
        elif low in fixes:
            w["w"] = w["w"].replace(bare, fixes[low])
        words.append(w)
        k += 1
    return words


def word_time(words, index, edge="s"):
    """Return start ('s') or end ('e') timestamp of word `index`."""
    return round(float(words[index][edge]), 3)


def build_captions(words, duration):
    """Group words into 2-3 word ALL CAPS captions timed to exact word edges."""
    groups, cur = [], []
    for i, w in enumerate(words):
        cur.append(w)
        nxt = words[i + 1] if i + 1 < len(words) else None
        brk = (
            len(cur) >= 3
            or bool(re.search(r"[.,!?]$", w["w"]))
            or nxt is None
            or (nxt["s"] - w["e"] >= 0.15)
            or (len(cur) == 2 and len(" ".join(x["w"] for x in cur)) > 14)
        )
        if brk:
            groups.append(cur)
            cur = []

    cap_html, cap_js = [], []
    for gi, g in enumerate(groups):
        s = max(0.12, g[0]["s"])
        if gi + 1 < len(groups) and groups[gi + 1][0]["s"] - g[-1]["e"] < 0.6:
            e = groups[gi + 1][0]["s"]
        else:
            e = g[-1]["e"] + 0.15
        e = min(round(e, 2), duration)
        text = " ".join(x["w"] for x in g).upper()
        fs = 66 if len(text) <= 18 else 58 if len(text) <= 24 else 50
        cap_html.append(f'<div id="c{gi}" class="cap" style="font-size:{fs}px"><span>{html.escape(text)}</span></div>')
        cap_js.append(f'cap("#c{gi}",{s:.2f},{e:.2f});')
    return cap_html, cap_js, len(groups)


def build_clean_captions(words, duration, max_words=3):
    """Sentence-case clean white captions with soft drop shadow (no box, no heavy stroke).

    Inspired by @chandlerintelligence (De8SPjEAuV0): plain text + shadow timed to exact
    WhisperX word edges. Works with `.cap-clean` styling in `tools/fx.py` or `formats/editorial`.
    """
    groups, cur = [], []
    for i, w in enumerate(words):
        cur.append(w)
        nxt = words[i + 1] if i + 1 < len(words) else None
        brk = (
            len(cur) >= max_words
            or bool(re.search(r"[.,!?]$", w["w"]))
            or nxt is None
            or (nxt["s"] - w["e"] >= 0.16)
            or (len(cur) == 2 and len(" ".join(x["w"] for x in cur)) > 16)
        )
        if brk:
            groups.append(cur)
            cur = []

    cap_html, cap_js = [], []
    for gi, g in enumerate(groups):
        s = max(0.10, g[0]["s"])
        if gi + 1 < len(groups) and groups[gi + 1][0]["s"] - g[-1]["e"] < 0.55:
            e = groups[gi + 1][0]["s"]
        else:
            e = g[-1]["e"] + 0.14
        e = min(round(e, 2), duration)
        text = " ".join(x["w"].strip() for x in g)
        text = re.sub(r"[.,]+$", "", text)
        fs = 54 if len(text) <= 22 else 46 if len(text) <= 30 else 40
        cap_html.append(f'<div id="c{gi}" class="cap cap-clean" style="font-size:{fs}px"><span>{html.escape(text)}</span></div>')
        cap_js.append(f'cap("#c{gi}",{s:.2f},{e:.2f});')
    return cap_html, cap_js, len(groups)


def close_micro_gaps(scenes, min_gap=0.60):
    """Extend any scene whose gap to the next scene is under min_gap (prevents split-second face flashes)."""
    out = list(scenes)
    for n in range(len(out) - 1):
        sid, s0, e0, cls, inner = out[n]
        next_s = out[n + 1][1]
        if 0 < next_s - e0 < min_gap:
            out[n] = (sid, s0, next_s, cls, inner)
    return out


def render_hf_html(out_path, duration, scenes, labels, cap_html, cap_js, extra_js="", template_path=DEFAULT_TEMPLATE):
    """Render a complete hf/index.html from scenes, labels, captions, and optional custom GSAP JS."""
    scenes = close_micro_gaps(scenes)
    scene_html, scene_js = [], []
    for sid, s, e, cls, inner in scenes:
        scene_html.append(
            f'<div id="{sid}" class="clip scene" data-start="{s:.2f}" data-duration="{e - s:.2f}" data-track-index="1">'
            f'<div class="in {cls}">{inner}</div></div>'
        )
        scene_js.append(f'enter("#{sid}",{s:.2f});')

    lab_html = [
        f'<div id="{lid}" class="clip" data-start="{s:.2f}" data-duration="{e - s:.2f}" data-track-index="2">'
        f'<div class="label">{text}</div></div>'
        for lid, s, e, text in labels
    ]
    lab_js = [
        f'tl.from("#{lid} .label",{{y:-30,opacity:0,duration:.25,ease:"back.out(2)"}},{s:.2f});'
        for lid, s, e, _ in labels
    ]

    tpl = pathlib.Path(template_path).read_text(encoding="utf-8")
    rendered = (
        tpl.replace("%DUR%", str(duration))
        .replace("%SCENES%", "\n".join(scene_html))
        .replace("%LABELS%", "\n".join(lab_html))
        .replace("%CAPS%", "\n".join(cap_html))
        .replace("%JS%", "\n".join(scene_js + lab_js + cap_js))
        .replace("%EXTRA_JS%", extra_js)
    )
    out = pathlib.Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(rendered, encoding="utf-8")
    return out


def search_library(query="", category=None):
    """Search your photo library catalog.json by keyword and/or category."""
    items = json.loads(LIBRARY_CATALOG.read_text(encoding="utf-8"))
    q = query.lower().strip()
    matches = []
    for item in items:
        if category and item.get("category") != category:
            continue
        haystack = " ".join(str(item.get(k, "")) for k in ("file", "category", "description", "tags")).lower()
        if not q or q in haystack:
            matches.append(item)
    return matches
