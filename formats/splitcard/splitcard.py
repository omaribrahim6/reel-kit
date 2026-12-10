"""Splitcard format helpers (formats/splitcard/README.md).

Layout: a card in the top half, a sentence-case caption in the middle, the presenter's face in a framed
window at the bottom. Hard-cut to full-screen talking head, to card-only (no face), or to the CTA.

Use from a video's build_hf.py (see formats/splitcard/build_hf.py). All times are seconds on cut.mp4,
taken from word timestamps with t(idx).
"""
import html
import json
import pathlib
import re

TEMPLATE = pathlib.Path(__file__).resolve().parent / "template.tpl"
BRK = '<div class="brk"><b></b><b></b><b></b><b></b></div>'

# Face window on screen (must match #facewin in template.tpl)
WIN_L, WIN_R, WIN_T, W, H = 90, 990, 1160, 1080, 1920


def esc(s):
    return html.escape(str(s))


def card(inner, light=False, height=None, style=""):
    """A framed card. `inner` is clipped to the rounded corners."""
    h = f"height:{height}px;" if height else ""
    cls = "sc-card light" if light else "sc-card"
    return f'<div class="{cls}" style="{h}{style}">{BRK}<div class="clip-in">{inner}</div></div>'


def zone(*parts, tall=False):
    """Stack parts bottom-aligned in the top zone: bottom at y=915, or y=1235 with tall=True (card mode)."""
    return f'<div class="zone{" tall" if tall else ""}">{"".join(parts)}</div>'


def hl(text):
    """Highlight chip (pixel or pill, per the root data-hl skin), for card HTML."""
    return f'<span class="sc-hl">{esc(text)}</span>'


def mark(text, t0, t1):
    """Text that gets a blue highlighter swept across it from t0 to t1 (e.g. a README line as he reads it)."""
    return f'<span class="sc-mark" data-mark="{t0:.2f}:{t1:.2f}">{esc(text)}</span>'


def counter(labels, times):
    """A counter pill that swaps label i in at times[i-1]. Filled while counting, outlined at the last label."""
    out = []
    for i, lab in enumerate(labels):
        attrs = []
        if i > 0:
            attrs.append(f'class="pop{" full" if i == len(labels) - 1 else ""}" data-at="{times[i - 1]:.2f}" style="position:static"')
        if i < len(labels) - 1:
            attrs.append(f'data-until="{times[i]:.2f}"')
        out.append(f'<i {" ".join(attrs)}>{esc(lab)}</i>')
    return f'<span class="count swap">{"".join(out)}</span>'


def checklist(title, rows, times, sm=False):
    """Title + n/N counter + rows that tick on times[i] (current row outlined until the next one ticks).

    Example: checklist("5 GitHub repos", ["GStack", "Graphify", ...], [t(14), t(16), ...])"""
    n = len(rows)
    cnt = counter([f"{k}/{n}" for k in range(n + 1)], times)
    title_html = f'<div class="sc-title{" sm" if sm else ""}">{esc(title)} {cnt}</div>'
    row_html = []
    for i, r in enumerate(rows):
        done = f' data-done="{times[i + 1]:.2f}"' if i + 1 < n else ""
        row_html.append(f'<div data-on="{times[i]:.2f}"{done}>{esc(r)}</div>')
    return title_html, f'<div class="sc-check">{"".join(row_html)}</div>'


def typed(text, t0, t1, cls=""):
    """Text that types itself out from t0 to t1 (one <i> per character, revealed by the timeline)."""
    chars = "".join(f"<i>{esc(c)}</i>" for c in text)
    return f'<div class="{cls}" data-type="{t0:.2f}:{t1:.2f}" style="font-style:normal">{chars}</div>'


CURSOR_SVG = ('<svg viewBox="0 0 24 24"><path d="M4 2l16 9.5-7 1.6 4.2 7.4-2.8 1.5-4.2-7.5L4 19z" '
              'fill="#fff" stroke="#111" stroke-width="1.4" stroke-linejoin="round"/></svg>')


def cursor(points):
    """Mouse cursor gliding through [(t, x, y), ...] in frame px, with a click squash at each arrival."""
    pts = json.dumps([[round(t, 2), x, y] for t, x, y in points])
    x0, y0 = points[0][1], points[0][2]
    return f"<div class=\"pop sc-cursor\" data-move='{pts}' style=\"opacity:0;left:{x0}px;top:{y0}px\">{CURSOR_SVG}</div>"


def t3_bar(project, thread="New thread"):
    return f'<div class="t3-bar">{esc(project)} / <b>{esc(thread)}</b></div>'


def t3_compose(project, prompt, t_type, file=None, model="Opus 5.5 High"):
    """T3 Code new-thread screen: optional file chip that uploads, then the prompt types itself.

    t_type = (start, end) of the typing. file = (img_src, name, t_drop): chip pops at t_drop,
    shows "Uploading..." for 0.6 s, then the file type. Pair with cursor() for the click."""
    chip = ""
    if file:
        src, name, t_drop = file
        ext = name.rsplit(".", 1)[-1].upper()
        chip = (f'<div class="t3-file pop" data-at="{t_drop:.2f}" style="position:static"><img src="{esc(src)}">'
                f'<div><b>{esc(name)}</b><span class="swap"><i data-until="{t_drop + 0.6:.2f}">Uploading...</i>'
                f'<i class="pop" data-at="{t_drop + 0.6:.2f}" style="position:static">{ext} · ready</i></span></div></div>')
    return (
        f'<div class="t3">{t3_bar(project)}<div class="t3-body">'
        f'<div class="t3-hero">What should we build in <b>{esc(project)}</b>?</div>'
        f'<div class="t3-comp">{chip}{typed(prompt, t_type[0], t_type[1], "t3-text")}'
        f'<div class="t3-row">+ attach<span class="model">{esc(model)}</span><span class="t3-send">&uarr;</span></div>'
        f"</div></div></div>"
    )


def t3_thread(project, thread, items):
    """T3 Code thread. items: list of (t, kind, payload), kind in
    "user" (text), "say" (text), "tool" ((name, arg)), "img" (src). Each pops at t; tools are outlined
    while running and get a check when the next item lands."""
    parts = []
    for i, (t, kind, payload) in enumerate(items):
        nxt = items[i + 1][0] if i + 1 < len(items) else None
        at = f'class="pop {{}}" data-at="{t:.2f}" style="position:static"'
        if kind == "user":
            parts.append(f'<div {at.format("t3-user")}>{esc(payload)}</div>')
        elif kind == "say":
            parts.append(f'<div {at.format("t3-say")}>{esc(payload)}</div>')
        elif kind == "tool":
            name, arg = payload
            done = f' data-done="{nxt:.2f}"' if nxt else ""
            parts.append(f'<div {at.format("t3-tool")} data-on="{t:.2f}"{done}><b>{esc(name)}</b>{esc(arg)}</div>')
        elif kind == "img":
            parts.append(f'<div {at.format("t3-img")}><img class="sc-shot" src="{esc(payload)}"></div>')
    return (f'<div class="t3">{t3_bar(project, thread)}'
            f'<div class="t3-body" style="justify-content:flex-start">{"".join(parts)}</div></div>')


def split_captions(words, duration, highlight=()):
    """1-3 word sentence-case captions. Word indices in `highlight` render as a highlight chip."""
    highlight = set(highlight)
    groups, cur = [], []
    for i, w in enumerate(words):
        cur.append(i)
        nxt = words[i + 1] if i + 1 < len(words) else None
        text_len = len(" ".join(words[k]["w"] for k in cur))
        brk = (
            len(cur) >= 3
            or bool(re.search(r"[.,!?]$", w["w"]))
            or nxt is None
            or (nxt["s"] - w["e"] >= 0.15)
            or text_len > 16
        )
        if brk:
            groups.append(cur)
            cur = []

    cap_html, cap_js = [], []
    for gi, g in enumerate(groups):
        s = max(0.05, words[g[0]]["s"])
        if gi + 1 < len(groups) and words[groups[gi + 1][0]]["s"] - words[g[-1]]["e"] < 0.6:
            e = words[groups[gi + 1][0]]["s"]
        else:
            e = words[g[-1]]["e"] + 0.15
        e = min(round(e, 2), duration)
        parts = []
        for k in g:
            word = esc(re.sub(r"[.,!?]+$", "", words[k]["w"]).strip())
            parts.append(f'<span class="sc-hl">{word}</span>' if k in highlight else word)
        cap_html.append(f'<div id="c{gi}" class="cap"><span>{" ".join(parts)}</span></div>')
        cap_js.append(f'cap("#c{gi}",{s:.2f},{e:.2f});')
    return cap_html, cap_js, len(groups)


def face_window(face_y, face_s):
    """GSAP props that move cut.mp4 so the face lands inside the window, clipped to it.

    face_y: screen y where the top of the source frame lands; face_s: scale of the source frame.
    Tune both once per shoot so the head sits in the window (check a snapshot)."""
    left = W / 2 - (W / 2 - WIN_L) / face_s
    right = W / 2 + (WIN_R - W / 2) / face_s
    top = (WIN_T - face_y) / face_s
    r = 30 / face_s
    clip = f"inset({top:.1f}px {W - right:.1f}px 0px {left:.1f}px round {r:.1f}px {r:.1f}px 0px 0px)"
    return {"y": face_y, "scale": face_s, "clipPath": clip, "opacity": 1}


FULL = {"y": 0, "scale": 1, "clipPath": "inset(0px 0px 0px 0px round 0px 0px 0px 0px)", "opacity": 1}


def modes_js(modes, face_y=1050, face_s=1.0, frame="brackets", hl="pixel"):
    """modes: [(start_s, mode, theme)] in time order.

    mode: "split" (card + caption + face window), "card" (tall card, no face), "full" (talking head),
          "cta" (full, captions hidden for the comment-keyword overlay).
    theme: "light" | "dark" | "blue" | "paper" (background behind cards; pick to match the topic).
    frame: "brackets" (blue L corners) | "handles" (thin selection box). hl: "pixel" | "pill" highlight chips."""
    win = face_window(face_y, face_s)
    card_props = dict(FULL, opacity=0)
    out = [f'tl.set("#root",{{attr:{{"data-frame":"{frame}","data-hl":"{hl}"}}}},0);']
    for m in modes:
        t, mode = m[0], m[1]
        theme = m[2] if len(m) > 2 else "light"
        props = {"split": win, "card": card_props}.get(mode, FULL)
        js_props = ",".join(f"{k}:{v!r}" if isinstance(v, str) else f"{k}:{v}" for k, v in props.items())
        out.append(f'tl.set("#root",{{attr:{{"data-mode":"{mode}","data-theme":"{theme}"}}}},{t:.2f});')
        out.append(f'tl.set("#arollwrap",{{{js_props}}},{t:.2f});')
    return "\n".join(out)
