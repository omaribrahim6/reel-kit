"""Cutout format helpers (formats/cutout/README.md).

Presenter filmed standing (upper body), cut out of his background with `hyperframes remove-background`,
in front of full-screen content (GitHub pages, cards, portraits). He jumps between full size and a
corner while the content pans, zooms and gets highlighted on his words. One-word captions.

All times are seconds on cut.mp4, from word timestamps with t(idx). Positions are frame px (1080x1920).
"""
import html
import json
import pathlib
import re

TEMPLATE = pathlib.Path(__file__).resolve().parent / "template.tpl"


def esc(s):
    return html.escape(str(s))


# Cutout placements (transform origin = bottom centre of the frame)
POSITIONS = {
    "full": {"x": 0, "y": 0, "scale": 1},
    "big": {"x": -110, "y": 120, "scale": 1.18},     # hook punch-in, a bit left
    "right": {"x": 300, "y": 40, "scale": 0.62},     # bottom-right corner over dense content
    "left": {"x": -300, "y": 40, "scale": 0.62},
    "low": {"x": 0, "y": 60, "scale": 0.7},          # centred, lower, under a header + stack
}


def moves_js(moves):
    """moves: [(t, position)] hard cuts of the cutout. Only leave "full" when a .bg scene covers the plate,
    or the presenter appears twice (the plate still shows him in place)."""
    out = []
    for t, pos in moves:
        p = POSITIONS[pos]
        out.append(f'tl.set("#personwrap",{{x:{p["x"]},y:{p["y"]},scale:{p["scale"]}}},{t:.2f});')
    return "\n".join(out)


def captions(words, duration, highlight=()):
    """One word per caption, swapped on word timestamps. Words in `highlight` go in a black Oswald box
    (the CTA keyword, the repo names)."""
    highlight = set(highlight)
    cap_html, cap_js = [], []
    for i, w in enumerate(words):
        s = max(0.05, w["s"])
        nxt = words[i + 1] if i + 1 < len(words) else None
        e = nxt["s"] if nxt and nxt["s"] - w["e"] < 0.6 else w["e"] + 0.15
        e = min(round(e, 2), duration)
        word = esc(w["w"].strip())
        inner = f'<span class="box">{esc(re.sub(r"[.,!?]+$", "", w["w"].strip()))}</span>' if i in highlight else f"<span>{word}</span>"
        cap_html.append(f'<div id="c{i}" class="cap">{inner}</div>')
        cap_js.append(f'cap("#c{i}",{s:.2f},{e:.2f});')
    return cap_html, cap_js, len(words)


def bg_cls(dim=False):
    """Scene class for content behind the cutout: ("id", s, e, bg_cls(dim=True), html)."""
    return "bg dim" if dim else "bg"


def overlays_js(overlays):
    """overlays: [(id, s, e, html)] passed to render_hf_html as labels (one track, so no overlaps).
    They sit above the cutout; this wires their data-at / data-until / data-sweep pops."""
    return "\n".join(f'enter("#{oid}",{s:.2f});' for oid, s, e, _ in overlays)


def shot(src, keys, *overlays):
    """Full-width screenshot (any height) that pans/zooms: keys = [(t, y_px, scale), ...] (y negative scrolls
    down). Pass sweep(...) overlays to highlight lines; they use image px and move with it."""
    k = json.dumps([[round(t, 2), y, sc] for t, y, sc in keys])
    return f"<div class=\"cx-shot\" data-keys='{k}'><img src=\"{esc(src)}\">{''.join(overlays)}</div>"


def sweep(x, y, w, h, t0, t1):
    """Yellow highlighter swept left to right over a screenshot region from t0 to t1 (image px)."""
    return (f'<div class="pop cx-hl" data-sweep="{t0:.2f}:{t1:.2f}" '
            f'style="left:{x}px;top:{y}px;width:{w}px;height:{h}px"></div>')


def spot(x, y, w, h, t0, t1=None):
    """Spotlight box (white outline, everything else dimmed) from t0 to t1, in frame px."""
    until = f' data-until="{t1:.2f}"' if t1 else ""
    return (f'<div class="pop cx-spot" data-at="{t0:.2f}"{until} '
            f'style="left:{x}px;top:{y}px;width:{w}px;height:{h}px"></div>')


def faces(*srcs):
    """2x2 grid of circular portraits (the people behind the tools), a hook background."""
    return '<div class="cx-faces">' + "".join(f'<div><img src="{esc(s)}"></div>' for s in srcs[:4]) + "</div>"


def stack(items):
    """Screenshot cards that stack down the screen, one per (src, t)."""
    imgs = "".join(f'<img class="pop" data-at="{t:.2f}" style="position:static" src="{esc(src)}">' for src, t in items)
    return f'<div class="cx-stack">{imgs}</div>'


def title(lines, t):
    """Black line-boxed title (each line its own box), e.g. ["Make your Claude Code build", "like a 100X engineer"]."""
    spans = "".join(f"<span>{esc(l)}</span>" for l in lines)
    return f'<div class="pop cx-title" data-at="{t:.2f}">{spans}</div>'


def head(text, t, top=250):
    """Yellow condensed caps header ("THE FOUR HORSEMEN", "MY USE CASE")."""
    return f'<div class="pop cx-head" data-at="{t:.2f}" style="top:{top}px">{esc(text)}</div>'


def label(text, x, y, t, t1=None):
    """Yellow stroked caps label popped next to something on screen ("GARRY TAN", "GSTACK")."""
    until = f' data-until="{t1:.2f}"' if t1 else ""
    return f'<div class="pop cx-label" data-at="{t:.2f}"{until} style="left:{x}px;top:{y}px">{esc(text)}</div>'


def count(values, times, unit=""):
    """Big green number that ticks through values at times[i-1] ("0.21M" -> "0.97M" -> "1.02M"), unit below."""
    parts = []
    for i, v in enumerate(values):
        at = f'class="pop" data-at="{times[i - 1]:.2f}" style="position:static"' if i else ""
        until = f' data-until="{times[i]:.2f}"' if i < len(values) - 1 else ""
        parts.append(f"<i {at}{until}>{esc(v)}</i>")
    unit_html = f"<small>{esc(unit)}</small>" if unit else ""
    return f'<div class="pop cx-count"><b class="swap">{"".join(parts)}</b>{unit_html}</div>'
