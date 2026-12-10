"""Editorial format renderer (formats/editorial/README.md).

Inspired by @chandlerintelligence (De8SPjEAuV0): seated talking-head tech reels with
storyboard-first planning, behind-head depth text & magazine covers, typing prompt bars,
tool badges, GitHub repo cards, animated tone-curve panels, opt-in FFmpeg grade slider
reveals, whip-pan & recursive-zoom transitions, 3x3 walls of reels, and clean shadowed
captions.

Reuses all components from `tools/fx.py` and caption builders from `tools/render_helpers.py`.
"""
import pathlib
import sys

STUDIO_ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
if str(STUDIO_ROOT) not in sys.path:
    sys.path.insert(0, str(STUDIO_ROOT))

from tools import fx  # noqa: E402
from tools.render_helpers import build_captions, build_clean_captions  # noqa: E402

TEMPLATE = pathlib.Path(__file__).resolve().parent / "template.tpl"


def render_editorial_html(
    out_path,
    duration,
    words,
    *,
    mattes=(),
    behind=(),
    grades=(),
    fg=(),
    extra_js="",
    caption_style="clean",
    template_path=TEMPLATE,
):
    """Render hf/index.html for the editorial format.

    mattes: list of (src, start, dur) tuples from `tools/cutout_matte.py`
            (e.g. [("assets/matte_hook.webm", 0.0, 5.0)]). Pass () if no behind-head beats.
    behind: list of HTML strings (from tools/fx.py) rendered at z=1 (behind mattes at z=2).
    grades: list of HTML strings (e.g. fx.slider_reveal(...)) rendered at z=3.
    fg:     list of HTML strings (from tools/fx.py) rendered at z=4 (above speaker).
    extra_js: extra GSAP timeline JS (e.g. fx.whip_pan_js(...)).
    caption_style: "clean" (sentence-case white + soft shadow) or "caps" (ALL CAPS stroked).
    """
    if caption_style == "caps":
        cap_html, cap_js, n_caps = build_captions(words, duration)
    else:
        cap_html, cap_js, n_caps = build_clean_captions(words, duration)

    matte_html = []
    for idx, (src, s, d) in enumerate(mattes):
        matte_html.append(
            f'<video id="matte{idx}" class="clip person-matte" src="{fx.esc(src)}" '
            f'data-start="{s:.2f}" data-media-start="0" data-duration="{d:.2f}" '
            f'data-track-index="{2 + idx}" muted></video>'
        )

    tpl = pathlib.Path(template_path).read_text(encoding="utf-8")
    rendered = (
        tpl.replace("%DUR%", str(duration))
        .replace("%FX_CSS%", fx.FX_CSS)
        .replace("%FX_SVG%", fx.FX_SVG_DEFS)
        .replace("%FX_JS%", fx.FX_JS)
        .replace("%BEHIND%", "\n".join(behind))
        .replace("%MATTES%", "\n".join(matte_html))
        .replace("%GRADES%", "\n".join(grades))
        .replace("%FG%", "\n".join(fg))
        .replace("%CAPS%", "\n".join(cap_html))
        .replace("%JS%", "\n".join(cap_js))
        .replace("%EXTRA_JS%", extra_js)
    )
    out = pathlib.Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(rendered, encoding="utf-8")
    return out, n_caps
