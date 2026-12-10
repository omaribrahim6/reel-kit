"""Shared editorial motion-graphics, transitions, and layering helpers for HyperFrames.

Extracted from @chandlerintelligence (De8SPjEAuV0) and designed to work in ANY Reels Studio
format (`editorial`, `whiteboard`, `splitcard`, `cutout`). Every animation uses plain
GSAP timeline tweens/sets (zero callbacks, deterministic on any seek, passes `hyperframes check`).

Capabilities included:
  - behind_head_text() / checkerboard_reveal() : Depth-layered text & matte reveals behind cutout
  - prompt_bar()                               : Typing Claude-style prompt bar with cursor & send btn
  - tool_badge()                               : App icon + bold tool title (FFmpeg, Whisper, yt-dlp, ...)
  - github_repo_card()                         : Compact dark GitHub repo card (foreground or behind head)
  - magazine_cover_behind() + _fg()            : Editorial masthead behind head + gold frame, kickers & barcode
  - grade_panel()                              : Animated Tone Curve + Highlights/Blacks/Sat/Vignette sliders
  - slider_reveal()                            : Before/after colour-grade wipe with < > handle
  - whip_pan_js()                              : Directional SVG motion-blur whip-pan transition
  - recursive_zoom()                           : 3-level nested picture-in-picture zoom with spin & blur
  - wall_of_reels()                            : Shrink speaker to centre of 3x3 grid + pop 8 tiles around
  - storyboard_card()                          : Notion-style beat-by-beat storyboard table card
  - pip_video()                                : Floating rounded PiP reference reel (focus <-> dock)
"""
import html
import json


def esc(s):
    return html.escape(str(s))


_VID_SEQ = 0


def _next_vid_id(prefix="fx-vid"):
    global _VID_SEQ
    _VID_SEQ += 1
    return f"{prefix}-{_VID_SEQ}"


# ---------------------------------------------------------------------------
# Built-in crisp SVG vector tool icons (no external URLs or raster downloads)
# ---------------------------------------------------------------------------
TOOL_ICONS = {
    "ffmpeg": (
        '<svg viewBox="0 0 64 64" width="64" height="64" fill="none">'
        '<rect width="64" height="64" rx="14" fill="#0d0d0f"/>'
        '<path d="M14 20h15L14 35v9l24-24h12L14 50h15l21-21v15l-6 6h6" '
        'stroke="#2ecc40" stroke-width="5.5" stroke-linecap="round" stroke-linejoin="round"/>'
        "</svg>"
    ),
    "hyperframes": (
        '<svg viewBox="0 0 64 64" width="64" height="64" fill="none">'
        '<rect width="64" height="64" rx="14" fill="#111116"/>'
        '<rect x="13" y="15" width="38" height="34" rx="7" stroke="#60a5fa" stroke-width="4.5"/>'
        '<polygon points="27,24 42,32 27,40" fill="#fff"/>'
        "</svg>"
    ),
    "remotion": (
        '<svg viewBox="0 0 64 64" width="64" height="64" fill="none">'
        '<rect width="64" height="64" rx="14" fill="#fff"/>'
        '<polygon points="24,18 46,32 24,46" fill="#0b84f3"/>'
        "</svg>"
    ),
    "whisper": (
        '<svg viewBox="0 0 64 64" width="64" height="64" fill="none">'
        '<rect width="64" height="64" rx="14" fill="#111114"/>'
        '<path d="M16 32v0M24 23v18M32 16v32M40 23v18M48 32v0" '
        'stroke="#fff" stroke-width="5" stroke-linecap="round"/>'
        "</svg>"
    ),
    "ytdlp": (
        '<svg viewBox="0 0 64 64" width="64" height="64" fill="none">'
        '<rect width="64" height="64" rx="14" fill="#18181b"/>'
        '<path d="M32 16v24m0 0l-10-10m10 10l10-10M18 47h28" '
        'stroke="#ef4444" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>'
        "</svg>"
    ),
    "claude": (
        '<svg viewBox="0 0 64 64" width="64" height="64" fill="none">'
        '<rect width="64" height="64" rx="14" fill="#c96a4b"/>'
        '<path d="M32 14v36M14 32h36M19 19l26 26M45 19L19 45" '
        'stroke="#fff" stroke-width="4.8" stroke-linecap="round"/>'
        "</svg>"
    ),
    "t3": (
        '<svg viewBox="0 0 64 64" width="64" height="64" fill="none">'
        '<rect width="64" height="64" rx="14" fill="#09090b"/>'
        '<text x="32" y="42" text-anchor="middle" fill="#fff" '
        'font-family="Inter, sans-serif" font-weight="800" font-size="28">T3</text>'
        "</svg>"
    ),
}


# ---------------------------------------------------------------------------
# Shared SVG defs, CSS, and GSAP runtime (embed once in any format template)
# ---------------------------------------------------------------------------
FX_SVG_DEFS = """
<svg class="fx-defs" width="0" height="0" style="position:absolute;pointer-events:none">
  <defs>
    <filter id="fx-whip-filter" x="-25%" y="-25%" width="150%" height="150%">
      <feGaussianBlur id="fx-whip-blur" in="SourceGraphic" stdDeviation="0 0" />
    </filter>
  </defs>
</svg>
""".strip()


FX_CSS = """
/* === Shared Editorial FX Library (tools/fx.py) === */
.fx-behind-text { position: absolute; left: 40px; right: 40px; text-align: center; pointer-events: none; line-height: 0.96; }
.fx-behind-text.serif { font-family: "InstrumentSerif", Georgia, serif; font-size: 215px; font-weight: 400; color: #f6f4ec; letter-spacing: 3px; text-shadow: 0 12px 40px rgba(0,0,0,.35); }
.fx-behind-text.pixel { font-family: "GeistPixel", monospace; font-size: 118px; color: #f5f5f0; letter-spacing: 2px; line-height: 1.08; text-shadow: 0 8px 28px rgba(0,0,0,.4); }
.fx-behind-text.sans  { font-family: "Inter", sans-serif; font-size: 132px; font-weight: 700; color: #f8f8f5; letter-spacing: -3px; line-height: 1.02; }
.fx-behind-text.outline { font-family: "Inter", sans-serif; font-size: 260px; font-weight: 900; color: transparent; -webkit-text-stroke: 4px rgba(255,255,255,.32); letter-spacing: 14px; }
.fx-behind-text .accent { color: #d8c37a; font-style: italic; }

.fx-checker { position: absolute; inset: 0;
  background-color: #d4d4d8;
  background-image: linear-gradient(45deg, #a1a1aa 25%, transparent 25%),
                    linear-gradient(-45deg, #a1a1aa 25%, transparent 25%),
                    linear-gradient(45deg, transparent 75%, #a1a1aa 75%),
                    linear-gradient(-45deg, transparent 75%, #a1a1aa 75%);
  background-size: 64px 64px; background-position: 0 0, 0 32px, 32px -32px, -32px 0; }

/* Prompt Bar (Claude-style dark pill with typing cursor + send button) */
.fx-prompt { position: absolute; left: 90px; right: 90px; background: rgba(34, 32, 29, .93);
  border: 2px solid rgba(255,255,255,.13); border-radius: 30px; padding: 30px 30px 30px 38px;
  display: flex; align-items: center; justify-content: space-between; gap: 26px;
  box-shadow: 0 28px 70px rgba(0,0,0,.55); }
.fx-prompt-txt { font-family: "Inter", sans-serif; font-size: 40px; font-weight: 500; line-height: 1.32; color: #f4f2ec; flex: 1; }
.fx-prompt-txt i { font-style: normal; display: none; }
.fx-prompt-caret { display: inline-block; width: 4px; height: 42px; background: #d97757; vertical-align: -7px; margin-left: 3px; border-radius: 2px; }
.fx-prompt-send { width: 84px; height: 84px; border-radius: 22px; background: #c96a4b; color: #fff;
  display: flex; align-items: center; justify-content: center; font-size: 44px; font-weight: 700; flex: none;
  box-shadow: 0 8px 22px rgba(201,106,75,.38); }

/* Tool Badge */
.fx-badge { position: absolute; left: 0; right: 0; margin: 0 auto; width: fit-content;
  display: flex; align-items: center; gap: 26px; }
.fx-badge-ico { width: 118px; height: 118px; border-radius: 28px; overflow: hidden;
  box-shadow: 0 18px 46px rgba(0,0,0,.5); display: flex; align-items: center; justify-content: center; background: #111114; }
.fx-badge-ico svg { width: 118px; height: 118px; display: block; }
.fx-badge-name { font-family: "Inter", sans-serif; font-size: 86px; font-weight: 700; color: #fff;
  letter-spacing: -2px; text-shadow: 0 8px 28px rgba(0,0,0,.55); }

/* Compact GitHub Repo Card */
.fx-gh { position: absolute; left: 96px; right: 96px; background: rgba(13, 17, 23, .95);
  border: 2px solid #30363d; border-radius: 26px; padding: 34px 38px;
  font-family: "Inter", sans-serif; color: #e6edf3; box-shadow: 0 26px 65px rgba(0,0,0,.55); }
.fx-gh-top { display: flex; align-items: center; gap: 16px; margin-bottom: 18px; }
.fx-gh-ava { width: 48px; height: 48px; border-radius: 12px; background: #161b22; border: 1.5px solid #30363d;
  display: flex; align-items: center; justify-content: center; font-weight: 800; font-size: 24px; color: #fff; flex: none; }
.fx-gh-name { font-size: 42px; font-weight: 400; color: #c9d1d9; }
.fx-gh-name b { font-weight: 700; color: #fff; }
.fx-gh-pub { font-size: 24px; color: #8b949e; border: 1.5px solid #30363d; border-radius: 99px; padding: 4px 16px; margin-left: 6px; }
.fx-gh-desc { font-size: 31px; color: #8b949e; line-height: 1.35; margin-bottom: 24px; }
.fx-gh-stats { display: flex; gap: 16px; }
.fx-gh-pill { display: flex; align-items: center; gap: 10px; background: #161b22; border: 1.5px solid #30363d;
  border-radius: 12px; padding: 10px 20px; font-size: 26px; color: #c9d1d9; font-weight: 500; }
.fx-gh-pill span { background: #21262d; color: #fff; font-weight: 700; padding: 3px 12px; border-radius: 99px; font-size: 24px; }

/* Magazine Cover Overlay (frame + cover lines + barcode; masthead goes on behind-head layer) */
.fx-mag-frame { position: absolute; left: 56px; right: 56px; top: 150px; height: 990px;
  border: 2px solid rgba(214, 188, 126, .62); pointer-events: none; }
.fx-mag-top { position: absolute; left: 96px; right: 96px; top: 196px; display: flex; justify-content: space-between; align-items: flex-start; pointer-events: none; }
.fx-mag-kicker { font-family: "GeistMono", monospace; font-size: 24px; letter-spacing: 6px; color: rgba(235, 224, 198, .75); text-transform: uppercase; margin-bottom: 10px; }
.fx-mag-hed { font-family: "Inter", sans-serif; font-size: 46px; font-weight: 700; color: #f6f4ec; line-height: 1.12; max-width: 440px; text-shadow: 0 4px 18px rgba(0,0,0,.45); }
.fx-mag-right { text-align: right; }
.fx-mag-right .fx-mag-hed { font-size: 40px; }
.fx-mag-issue { position: absolute; left: 96px; right: 96px; top: 368px; text-align: center;
  font-family: "GeistMono", monospace; font-size: 24px; letter-spacing: 7px; color: #d8c37a; text-transform: uppercase; }
.fx-mag-masthead { position: absolute; left: 40px; right: 40px; top: 406px; text-align: center;
  font-family: "InstrumentSerif", Georgia, serif; font-size: 256px; font-weight: 400; color: #f6f4ec;
  letter-spacing: 12px; line-height: 0.9; text-shadow: 0 12px 44px rgba(0,0,0,.35); }
.fx-mag-barcode { position: absolute; left: 96px; top: 965px; background: #f8f8f5; border-radius: 10px;
  padding: 16px 18px 12px; box-shadow: 0 16px 40px rgba(0,0,0,.45); }
.fx-mag-barcode small { display: block; font-family: "GeistMono", monospace; font-size: 18px; color: #111; letter-spacing: 2px; margin-top: 8px; }

/* Animated Tone Curve + Grading Panel */
.fx-grade-card { position: absolute; left: 136px; right: 136px; background: rgba(24, 24, 27, .92);
  border: 2px solid rgba(255,255,255,.10); border-radius: 24px; padding: 30px 34px;
  display: grid; grid-template-columns: 330px 1fr; gap: 34px;
  box-shadow: 0 28px 70px rgba(0,0,0,.55); font-family: "Inter", sans-serif; color: #e4e4e7; }
.fx-grade-lbl { font-size: 22px; font-weight: 600; letter-spacing: 2.5px; color: #a1a1aa; text-transform: uppercase; margin-bottom: 14px; }
.fx-grade-box { width: 330px; height: 264px; background: #141417; border: 1.5px solid #27272a; border-radius: 10px; overflow: hidden; }
.fx-grade-box svg { width: 100%; height: 100%; display: block; }
.fx-grade-sliders { display: flex; flex-direction: column; gap: 18px; }
.fx-g-row { display: grid; grid-template-columns: 145px 1fr 64px; align-items: center; gap: 16px; font-size: 25px; color: #e4e4e7; }
.fx-g-track { position: relative; height: 4px; background: #3f3f46; border-radius: 4px; }
.fx-g-knob { position: absolute; top: 50%; left: 50%; width: 20px; height: 20px; margin: -10px 0 0 -10px;
  border-radius: 50%; background: #fff; box-shadow: 0 2px 8px rgba(0,0,0,.6); }
.fx-g-val { text-align: right; font-family: "GeistMono", monospace; font-size: 24px; color: #d4d4d8; display: inline-grid; justify-items: end; }
.fx-g-val i { grid-area: 1 / 1; font-style: normal; }

/* Before/After Slider Reveal */
.fx-slider-layer { position: absolute; inset: 0; pointer-events: none; overflow: hidden; }
.fx-slider-clip { position: absolute; inset: 0; overflow: hidden; }
.fx-slider-clip video, .fx-slider-clip img { position: absolute; inset: 0; width: 1080px; height: 1920px; object-fit: cover; }
.fx-slider-line { position: absolute; top: 0; bottom: 0; left: 0; width: 4px; margin-left: -2px;
  background: rgba(255,255,255,.92); box-shadow: 0 0 18px rgba(0,0,0,.55); opacity: 0; }
.fx-slider-handle { position: absolute; top: 50%; left: 50%; width: 64px; height: 64px; margin: -32px 0 0 -32px;
  border-radius: 50%; background: #fff; color: #111; font-family: "Inter", sans-serif; font-weight: 800; font-size: 24px;
  display: flex; align-items: center; justify-content: center; letter-spacing: 2px; box-shadow: 0 8px 26px rgba(0,0,0,.45); }

/* Recursive Zoom (nested PiP frames) */
.fx-rz-wrap { position: absolute; inset: 0; pointer-events: none; overflow: hidden; opacity: 0; }
.fx-rz-level { position: absolute; inset: 0; border-radius: 42px; overflow: hidden;
  border: 3px solid rgba(255,255,255,.28); box-shadow: 0 30px 90px rgba(0,0,0,.65); transform-origin: 50% 50%; }
.fx-rz-level img, .fx-rz-level video { width: 100%; height: 100%; object-fit: cover; display: block; }

/* 3x3 Wall of Reels */
.fx-wall-wrap { position: absolute; inset: 0; background: #09090b; pointer-events: none; opacity: 0; }
.fx-wall-grid { position: absolute; inset: 0; display: grid; grid-template-columns: repeat(3, 360px); grid-template-rows: repeat(3, 640px); }
.fx-wall-cell { position: relative; width: 360px; height: 640px; overflow: hidden; background: #141417; opacity: 0; }
.fx-wall-cell video, .fx-wall-cell img { width: 100%; height: 100%; object-fit: cover; display: block; }
.fx-wall-cell.center { opacity: 1; background: transparent; }

/* Notion-style Storyboard Card */
.fx-sb { position: absolute; left: 120px; right: 120px; background: #ffffff; color: #1f1f23;
  border-radius: 22px; overflow: hidden; box-shadow: 0 30px 80px rgba(0,0,0,.55); font-family: "Inter", sans-serif; }
.fx-sb-bar { display: flex; justify-content: space-between; align-items: center; padding: 18px 28px;
  font-size: 20px; color: #71717a; border-bottom: 1px solid #ececee; }
.fx-sb-body { padding: 26px 32px 30px; }
.fx-sb-title { font-size: 40px; font-weight: 800; letter-spacing: -1px; margin-bottom: 18px; color: #111; }
.fx-sb-meta { display: grid; grid-template-columns: 130px 1fr; row-gap: 8px; font-size: 22px; color: #52525b; margin-bottom: 24px; }
.fx-sb-pill { display: inline-block; background: #fef3c7; color: #92400e; font-weight: 600; padding: 2px 12px; border-radius: 6px; width: fit-content; }
.fx-sb-sec { font-size: 26px; font-weight: 700; margin-bottom: 12px; color: #18181b; }
.fx-sb-tbl { width: 100%; border-collapse: collapse; font-size: 20px; }
.fx-sb-tbl th { text-align: left; color: #71717a; font-weight: 600; background: #fafafa; padding: 10px 12px; border: 1px solid #e4e4e7; }
.fx-sb-tbl td { padding: 10px 12px; border: 1px solid #e4e4e7; vertical-align: top; color: #27272a; line-height: 1.32; }

/* Floating PiP Breakdown Video */
.fx-pip-wrap { position: absolute; left: 34px; top: 670px; width: 256px; height: 455px; border-radius: 28px;
  overflow: hidden; box-shadow: 0 24px 60px rgba(0,0,0,.6); border: 2px solid rgba(255,255,255,.14);
  transform-origin: 0% 0%; }
.fx-pip-wrap video, .fx-pip-wrap img { width: 100%; height: 100%; object-fit: cover; display: block; }

/* Clean Captions (sentence case + soft shadow, no box) */
.cap-clean { top: 1150px; padding: 0 90px; font-family: "Inter", sans-serif; font-weight: 700;
  color: #fff; letter-spacing: -0.5px; -webkit-text-stroke: 0;
  text-shadow: 0 4px 18px rgba(0,0,0,.85), 0 2px 5px rgba(0,0,0,.95); }
""".strip()


FX_JS = """
// === Shared Editorial FX Runtime (tools/fx.py) ===
function wireFx(scope) {
  const root = scope ? document.querySelector(scope) : document;
  if (!root) return;

  // Pop-in with subtle lift (data-fx-at) and clean hide (data-fx-until)
  root.querySelectorAll("[data-fx-at]").forEach((el) => {
    const at = parseFloat(el.dataset.fxAt);
    const kind = el.dataset.fxAnim || "pop";
    if (kind === "fade") {
      tl.fromTo(el, { opacity: 0 }, { opacity: 1, duration: 0.22, ease: "power2.out" }, at);
    } else if (kind === "cut") {
      tl.set(el, { opacity: 1, visibility: "visible" }, at);
    } else {
      tl.fromTo(el, { opacity: 0, y: 24, scale: 0.94 }, { opacity: 1, y: 0, scale: 1, duration: 0.24, ease: "power3.out" }, at);
    }
  });
  root.querySelectorAll("[data-fx-until]").forEach((el) => {
    const u = parseFloat(el.dataset.fxUntil);
    tl.to(el, { opacity: 0, duration: 0.14, ease: "power2.in" }, Math.max(0, u - 0.14));
    tl.set(el, { visibility: "hidden" }, u);
  });

  // Typing characters (data-fx-type="t0:t1") — display toggle keeps caret right at the typed edge
  root.querySelectorAll("[data-fx-type]").forEach((el) => {
    const [a, b] = el.dataset.fxType.split(":").map(Number);
    const chars = el.querySelectorAll("i");
    if (chars.length) {
      tl.fromTo(chars, { display: "none" }, { display: "inline", duration: 0.001, stagger: (b - a) / chars.length }, a);
    }
  });

  // Before/after slider reveal (data-fx-slider="t0:t1:dir")
  root.querySelectorAll("[data-fx-slider]").forEach((el) => {
    const parts = el.dataset.fxSlider.split(":");
    const t0 = parseFloat(parts[0]), t1 = parseFloat(parts[1]), dir = parts[2] || "ltr";
    const clip = el.querySelector(".fx-slider-clip");
    const line = el.querySelector(".fx-slider-line");
    const fromClip = dir === "ltr" ? "inset(0 100% 0 0)" : "inset(0 0 0 100%)";
    const toClip   = "inset(0 0% 0 0)";
    const fromX = dir === "ltr" ? 0 : 1080;
    const toX   = dir === "ltr" ? 1080 : 0;
    tl.set(clip, { clipPath: fromClip }, 0);
    tl.set(line, { x: fromX, opacity: 0 }, 0);
    tl.set(line, { opacity: 1 }, t0);
    tl.to(clip, { clipPath: toClip, duration: t1 - t0, ease: "power2.inOut" }, t0);
    tl.to(line, { x: toX, duration: t1 - t0, ease: "power2.inOut" }, t0);
    tl.to(line, { opacity: 0, duration: 0.15 }, t1);
  });

  // Animated Tone Curve & Sliders (data-fx-grade='[{"t":...,"d":"...","hi":...,"bl":...,"sat":...,"vig":...}]')
  root.querySelectorAll("[data-fx-grade]").forEach((el) => {
    const steps = JSON.parse(el.dataset.fxGrade);
    const curve = el.querySelector(".fx-g-curve");
    const kHi = el.querySelector('[data-k="hi"]');
    const kBl = el.querySelector('[data-k="bl"]');
    const kSat = el.querySelector('[data-k="sat"]');
    const kVig = el.querySelector('[data-k="vig"]');
    const pct = (v) => (v / 100) * 62; // knob travel in px inside track
    steps.forEach((st, idx) => {
      const dur = idx === 0 ? 0.001 : 0.42;
      if (curve && st.d) tl.to(curve, { attr: { d: st.d }, duration: dur, ease: "power2.out" }, st.t);
      if (kHi)  tl.to(kHi,  { x: pct(st.hi),  duration: dur, ease: "power2.out" }, st.t);
      if (kBl)  tl.to(kBl,  { x: pct(st.bl),  duration: dur, ease: "power2.out" }, st.t);
      if (kSat) tl.to(kSat, { x: pct(st.sat), duration: dur, ease: "power2.out" }, st.t);
      if (kVig) tl.to(kVig, { x: pct(st.vig), duration: dur, ease: "power2.out" }, st.t);
    });
  });

  // Recursive Zoom (data-fx-rz="t:dur")
  root.querySelectorAll("[data-fx-rz]").forEach((el) => {
    const [t0, dur] = el.dataset.fxRz.split(":").map(Number);
    const lvls = Array.from(el.querySelectorAll(".fx-rz-level"));
    const half = dur * 0.55;
    tl.set(el, { opacity: 1 }, t0);
    lvls.forEach((lv, i) => {
      const sc = Math.pow(0.76, i + 1);
      const rot = (i + 1) * -4.5;
      tl.fromTo(lv, { scale: 1.0, rotation: 0, opacity: 0.95 },
                    { scale: sc, rotation: rot, opacity: 1, duration: half, ease: "power2.out" }, t0);
      tl.to(lv, { scale: sc * 2.9, rotation: rot + 14, opacity: 0, duration: dur - half, ease: "power3.in" }, t0 + half);
    });
    tl.set(el, { opacity: 0 }, t0 + dur);
  });

  // 3x3 Wall of Reels (data-fx-wall="tShrink:tPop:step:tEnd")
  root.querySelectorAll("[data-fx-wall]").forEach((el) => {
    const [tShrink, tPop, step, tEnd] = el.dataset.fxWall.split(":").map(Number);
    const cells = Array.from(el.querySelectorAll(".fx-wall-cell:not(.center)"));
    tl.fromTo(el, { opacity: 0 }, { opacity: 1, duration: 0.25, ease: "power2.out" }, tShrink);
    cells.forEach((c, i) => {
      tl.fromTo(c, { opacity: 0, scale: 0.88 }, { opacity: 1, scale: 1, duration: 0.12, ease: "power2.out" }, tPop + i * step);
    });
    if (tEnd > 0) {
      tl.to(el, { opacity: 0, duration: 0.2, ease: "power2.in" }, tEnd - 0.2);
    }
  });

  // PiP Breakdown video states (data-fx-pip='[[t, x, y, scale], ...]')
  root.querySelectorAll("[data-fx-pip]").forEach((el) => {
    const states = JSON.parse(el.dataset.fxPip);
    if (!states.length) return;
    tl.set(el, { x: states[0][1], y: states[0][2], scale: states[0][3] }, 0);
    for (let i = 1; i < states.length; i++) {
      tl.to(el, { x: states[i][1], y: states[i][2], scale: states[i][3], duration: 0.28, ease: "power3.inOut" }, states[i][0]);
    }
  });
}
""".strip()


# ---------------------------------------------------------------------------
# Python component builders
# ---------------------------------------------------------------------------
def _until_attr(t_end):
    return f' data-fx-until="{t_end:.2f}"' if t_end is not None else ""


def behind_head_text(lines, t, t_end=None, style="serif", top=210, accent_idx=None):
    """Giant editorial text placed on the behind-head layer (z=1, underneath the person matte).

    style: "serif" (Instrument Serif), "pixel" (GeistPixel), "sans" (Inter Bold), "outline" (hollow EDIT).
    accent_idx: optional line index rendered in gold italic (.accent).
    """
    if isinstance(lines, str):
        lines = [lines]
    parts = []
    for i, ln in enumerate(lines):
        cls = ' class="accent"' if accent_idx is not None and i == accent_idx else ""
        parts.append(f"<div{cls}>{esc(ln)}</div>")
    return (
        f'<div class="fx-behind-text {esc(style)}" data-fx-at="{t:.2f}"{_until_attr(t_end)} '
        f'data-fx-anim="fade" style="top:{top}px;opacity:0">{"".join(parts)}</div>'
    )


def checkerboard_reveal(t, t_end):
    """Transparency checkerboard tucked behind the person cutout to show the segmentation matte."""
    return (
        f'<div class="fx-checker" data-fx-at="{t:.2f}" data-fx-until="{t_end:.2f}" '
        f'data-fx-anim="cut" style="opacity:0"></div>'
    )


def prompt_bar(text, t0, t1, t_end=None, top=320):
    """Dark Claude-style prompt pill that types out `text` from t0 to t1 with a terracotta send button."""
    chars = "".join(f"<i>{esc(ch)}</i>" for ch in text)
    return (
        f'<div class="fx-prompt" data-fx-at="{t0:.2f}"{_until_attr(t_end)} style="top:{top}px;opacity:0">'
        f'<div class="fx-prompt-txt" data-fx-type="{t0 + 0.12:.2f}:{t1:.2f}">{chars}'
        f'<span class="fx-prompt-caret"></span></div>'
        f'<div class="fx-prompt-send">&#8593;</div></div>'
    )


def tool_badge(name, t, t_end=None, icon=None, top=270):
    """Rounded app icon + bold tool title (e.g. FFmpeg, Whisper, HyperFrames, yt-dlp, Remotion)."""
    key = (icon or name).lower().replace("-", "").replace(" ", "")
    svg = TOOL_ICONS.get(key)
    if svg is None:
        svg = (
            f'<svg viewBox="0 0 64 64" width="64" height="64"><rect width="64" height="64" rx="14" fill="#18181b"/>'
            f'<text x="32" y="42" text-anchor="middle" fill="#fff" font-family="Inter,sans-serif" '
            f'font-weight="800" font-size="26">{esc(name[:2].upper())}</text></svg>'
        )
    return (
        f'<div class="fx-badge" data-fx-at="{t:.2f}"{_until_attr(t_end)} style="top:{top}px;opacity:0">'
        f'<div class="fx-badge-ico">{svg}</div><div class="fx-badge-name">{esc(name)}</div></div>'
    )


def github_repo_card(owner, repo, desc, stars, forks, t, t_end=None, top=320):
    """Compact dark GitHub repo card (works foreground OR tucked behind the speaker's head)."""
    initial = esc(owner[0].upper()) if owner else "G"
    return (
        f'<div class="fx-gh" data-fx-at="{t:.2f}"{_until_attr(t_end)} style="top:{top}px;opacity:0">'
        f'<div class="fx-gh-top"><div class="fx-gh-ava">{initial}</div>'
        f'<div class="fx-gh-name">{esc(owner)}/<b>{esc(repo)}</b></div>'
        f'<div class="fx-gh-pub">Public</div></div>'
        f'<div class="fx-gh-desc">{esc(desc)}</div>'
        f'<div class="fx-gh-stats">'
        f'<div class="fx-gh-pill">&#9734; Star <span>{esc(stars)}</span></div>'
        f'<div class="fx-gh-pill">&#9741; Fork <span>{esc(forks)}</span></div>'
        f'</div></div>'
    )


def _barcode_svg():
    widths = [3, 1, 2, 1, 4, 1, 1, 2, 3, 1, 2, 2, 1, 3, 1, 2, 1, 1, 3, 2, 1, 4, 1, 2, 1, 3, 1, 2, 2, 1, 3]
    x, rects = 0, []
    for i, w in enumerate(widths):
        if i % 2 == 0:
            rects.append(f'<rect x="{x}" y="0" width="{w * 3}" height="64" fill="#111"/>')
        x += w * 3
    return f'<svg viewBox="0 0 {x} 64" width="186" height="64">{"".join(rects)}</svg>'


def magazine_cover_behind(masthead, t_masthead, t_end=None):
    """Giant serif masthead meant for the behind-head layer (z=1) of a magazine-cover beat."""
    return (
        f'<div class="fx-mag-masthead" data-fx-at="{t_masthead:.2f}"{_until_attr(t_end)} '
        f'data-fx-anim="fade" style="opacity:0">{esc(masthead)}</div>'
    )


def magazine_cover_fg(issue_line, left_kicker, left_title, right_kicker, right_title, barcode_label,
                      t_frame, t_lines, t_barcode, t_end=None):
    """Foreground gold border, cover lines, issue metadata, and vector barcode sticker."""
    u = _until_attr(t_end)
    return (
        f'<div class="fx-mag-frame" data-fx-at="{t_frame:.2f}"{u} data-fx-anim="fade" style="opacity:0"></div>'
        f'<div class="fx-mag-issue" data-fx-at="{t_frame:.2f}"{u} data-fx-anim="fade" style="opacity:0">{esc(issue_line)}</div>'
        f'<div class="fx-mag-top" data-fx-at="{t_lines:.2f}"{u} style="opacity:0">'
        f'<div><div class="fx-mag-kicker">{esc(left_kicker)}</div><div class="fx-mag-hed">{esc(left_title)}</div></div>'
        f'<div class="fx-mag-right"><div class="fx-mag-kicker">{esc(right_kicker)}</div><div class="fx-mag-hed">{esc(right_title)}</div></div>'
        f'</div>'
        f'<div class="fx-mag-barcode" data-fx-at="{t_barcode:.2f}"{u} style="opacity:0">'
        f'{_barcode_svg()}<small data-layout-ignore>{esc(barcode_label)}</small></div>'
    )


def _curve_path(hi, bl):
    """Compute a cubic Bezier tone curve inside a 300x240 viewBox from highlights/blacks (-100..100)."""
    y0 = round(232 - max(0.0, bl) * 0.48, 1)
    y1 = round(168 - bl * 0.25, 1)
    y2 = round(74 - hi * 0.42, 1)
    y3 = round(10 - hi * 0.58, 1)
    return f"M 8,{y0} C 96,{y1} 204,{y2} 292,{y3}"


def grade_panel(steps, t_show, t_end=None, top=140):
    """Animated Lightroom/Resolve Tone Curve + Basic/Effects panel.

    steps: list of dicts with keys (t, hi, bl, sat, vig), e.g.:
      [
        {"t": 10.0, "hi": 0,   "bl": 0,  "sat": 0,   "vig": 0},
        {"t": 11.2, "hi": -35, "bl": 0,  "sat": 0,   "vig": 0},
        {"t": 12.4, "hi": -35, "bl": 12, "sat": 0,   "vig": 0},
        {"t": 13.6, "hi": -35, "bl": 12, "sat": -15, "vig": 0},
        {"t": 14.8, "hi": -35, "bl": 12, "sat": -15, "vig": -40},
      ]
    """
    payload = []
    for st in steps:
        payload.append({
            "t": round(float(st["t"]), 2),
            "hi": float(st.get("hi", 0)),
            "bl": float(st.get("bl", 0)),
            "sat": float(st.get("sat", 0)),
            "vig": float(st.get("vig", 0)),
            "d": _curve_path(float(st.get("hi", 0)), float(st.get("bl", 0))),
        })

    def _fmt(v):
        iv = int(round(v))
        return f"+{iv}" if iv > 0 else str(iv)

    def _val_swap(key):
        items = []
        for idx, st in enumerate(payload):
            at = f' data-fx-at="{st["t"]:.2f}" data-fx-anim="cut"' if idx > 0 else ""
            until = f' data-fx-until="{payload[idx + 1]["t"]:.2f}"' if idx + 1 < len(payload) else ""
            op = "opacity:0" if idx > 0 else "opacity:1"
            items.append(f'<i{at}{until} style="{op}">{_fmt(st[key])}</i>')
        return "".join(items)

    grid_lines = (
        '<line x1="75" y1="0" x2="75" y2="240" stroke="#242429" stroke-width="1"/>'
        '<line x1="150" y1="0" x2="150" y2="240" stroke="#242429" stroke-width="1"/>'
        '<line x1="225" y1="0" x2="225" y2="240" stroke="#242429" stroke-width="1"/>'
        '<line x1="0" y1="60" x2="300" y2="60" stroke="#242429" stroke-width="1"/>'
        '<line x1="0" y1="120" x2="300" y2="120" stroke="#242429" stroke-width="1"/>'
        '<line x1="0" y1="180" x2="300" y2="180" stroke="#242429" stroke-width="1"/>'
        '<line x1="8" y1="232" x2="292" y2="10" stroke="#2f2f36" stroke-width="1.5" stroke-dasharray="4 4"/>'
    )
    init_d = payload[0]["d"]
    data_attr = html.escape(json.dumps(payload), quote=True)
    return (
        f'<div class="fx-grade-card" data-fx-at="{t_show:.2f}"{_until_attr(t_end)} '
        f'data-fx-grade="{data_attr}" style="top:{top}px;opacity:0">'
        f'<div><div class="fx-grade-lbl">Tone Curve</div>'
        f'<div class="fx-grade-box"><svg viewBox="0 0 300 240">{grid_lines}'
        f'<path class="fx-g-curve" d="{init_d}" fill="none" stroke="#fff" stroke-width="3.5" stroke-linecap="round"/>'
        f'</svg></div></div>'
        f'<div class="fx-grade-sliders">'
        f'<div class="fx-grade-lbl">Basic</div>'
        f'<div class="fx-g-row"><span>Highlights</span><div class="fx-g-track"><div class="fx-g-knob" data-k="hi"></div></div><div class="fx-g-val">{_val_swap("hi")}</div></div>'
        f'<div class="fx-g-row"><span>Blacks</span><div class="fx-g-track"><div class="fx-g-knob" data-k="bl"></div></div><div class="fx-g-val">{_val_swap("bl")}</div></div>'
        f'<div class="fx-g-row"><span>Saturation</span><div class="fx-g-track"><div class="fx-g-knob" data-k="sat"></div></div><div class="fx-g-val">{_val_swap("sat")}</div></div>'
        f'<div class="fx-grade-lbl" style="margin-top:6px">Effects</div>'
        f'<div class="fx-g-row"><span>Vignette</span><div class="fx-g-track"><div class="fx-g-knob" data-k="vig"></div></div><div class="fx-g-val">{_val_swap("vig")}</div></div>'
        f'</div></div>'
    )


def slider_reveal(graded_src, t_start, t_wipe_end, t_hold_end, media_start=0.0, direction="ltr", track_index=6, vid_id=None):
    """Before/after FFmpeg colour-grade wipe with a vertical line and < > handle.

    Pass a muted video produced by `tools/grade.py --no-audio` (or a graded still image).
    """
    dur = round(t_hold_end - t_start, 2)
    is_img = graded_src.lower().endswith((".jpg", ".jpeg", ".png", ".webp"))
    el_id = vid_id or _next_vid_id("fx-grade")
    media = (
        f'<img src="{esc(graded_src)}">'
        if is_img
        else (
            f'<video id="{esc(el_id)}" class="clip" src="{esc(graded_src)}" data-start="{t_start:.2f}" '
            f'data-media-start="{media_start:.2f}" data-duration="{dur:.2f}" '
            f'data-track-index="{track_index}" muted></video>'
        )
    )
    return (
        f'<div class="fx-slider-layer" data-fx-slider="{t_start:.2f}:{t_wipe_end:.2f}:{esc(direction)}" '
        f'data-fx-until="{t_hold_end:.2f}">'
        f'<div class="fx-slider-clip">{media}</div>'
        f'<div class="fx-slider-line"><div class="fx-slider-handle" data-layout-allow-overflow>&lsaquo;&nbsp;&rsaquo;</div></div>'
        f'</div>'
    )


def whip_pan_js(target_sel="#stage", t=0.0, direction="left", duration=0.32):
    """Return deterministic GSAP JS for a directional motion-blur whip-pan transition."""
    half = round(duration * 0.46, 3)
    rest = round(duration - half, 3)
    axis = "x" if direction in ("left", "right") else "y"
    sign = -1 if direction in ("left", "up") else 1
    shift = 120 * sign
    blur_str = "54 0" if axis == "x" else "0 54"
    return "\n".join([
        f'tl.set("{target_sel}", {{filter: "url(#fx-whip-filter)"}}, {t:.2f});',
        f'tl.to("{target_sel}", {{{axis}: {shift}, scale: 1.24, duration: {half}, ease: "power2.in"}}, {t:.2f});',
        f'tl.to("#fx-whip-blur", {{attr: {{stdDeviation: "{blur_str}"}}, duration: {half}, ease: "power2.in"}}, {t:.2f});',
        f'tl.set("{target_sel}", {{{axis}: {-shift}}}, {t + half:.3f});',
        f'tl.to("{target_sel}", {{{axis}: 0, scale: 1, duration: {rest}, ease: "power3.out"}}, {t + half:.3f});',
        f'tl.to("#fx-whip-blur", {{attr: {{stdDeviation: "0 0"}}, duration: {rest}, ease: "power3.out"}}, {t + half:.3f});',
        f'tl.set("{target_sel}", {{filter: "none"}}, {t + duration:.3f});',
    ])


def recursive_zoom(src, t, duration=0.95, levels=3):
    """3-level nested picture-in-picture zoom that shrinks, tilts, then spins and pushes through.

    `src` can be a still frame extracted from the cut at `t` (fast, zero extra video decode!)
    or a video path.
    """
    is_img = src.lower().endswith((".jpg", ".jpeg", ".png", ".webp"))
    tag = f'<img src="{esc(src)}">' if is_img else f'<video src="{esc(src)}" muted></video>'
    inner = "".join(f'<div class="fx-rz-level">{tag}</div>' for _ in range(levels))
    return f'<div class="fx-rz-wrap" data-fx-rz="{t:.2f}:{duration:.2f}">{inner}</div>'


def wall_of_reels(center_src, tiles, t_shrink, t_pop_start, t_end, step=0.08, track_base=12):
    """Shrink speaker's shot into the centre tile of a 3x3 grid and pop 8 tiles in around it.

    `tiles`: list of 8 items. Each item may be:
      - a string path to an image (.jpg/.png/.webp) or muted tile video (.mp4 from tools/fetch_clips.py --wall-grid)
      - a dict {"src": "assets/...", "filter": "grayscale(1)"} (great for stylized filter tiles of one shot!)
    """
    dur = round(t_end - t_shrink, 2)
    # Build 9 cells (index 4 is the center tile)
    cells = []
    t_idx = 0
    for slot in range(9):
        if slot == 4:
            is_img = center_src.lower().endswith((".jpg", ".jpeg", ".png", ".webp"))
            media = (
                f'<img src="{esc(center_src)}">'
                if is_img
                else (
                    f'<video id="{esc(_next_vid_id("fx-wall-c"))}" class="clip" src="{esc(center_src)}" data-start="{t_shrink:.2f}" '
                    f'data-media-start="{t_shrink:.2f}" data-duration="{dur:.2f}" '
                    f'data-track-index="{track_base}" muted></video>'
                )
            )
            cells.append(f'<div class="fx-wall-cell center">{media}</div>')
            continue

        item = tiles[t_idx] if t_idx < len(tiles) else {"src": center_src, "filter": "grayscale(1)"}
        t_idx += 1
        if isinstance(item, str):
            src, flt = item, ""
        else:
            src, flt = item["src"], item.get("filter", "")
        style = f' style="filter:{esc(flt)}"' if flt else ""
        is_img = src.lower().endswith((".jpg", ".jpeg", ".png", ".webp"))
        if is_img:
            media = f'<img src="{esc(src)}"{style}>'
        else:
            media = (
                f'<video id="{esc(_next_vid_id("fx-wall"))}" class="clip" src="{esc(src)}" data-start="{t_pop_start + (t_idx - 1) * step:.2f}" '
                f'data-media-start="0" data-duration="{max(0.2, t_end - (t_pop_start + (t_idx - 1) * step)):.2f}" '
                f'data-track-index="{track_base + t_idx}" muted{style}></video>'
            )
        cells.append(f'<div class="fx-wall-cell">{media}</div>')

    return (
        f'<div class="fx-wall-wrap" data-fx-wall="{t_shrink:.2f}:{t_pop_start:.2f}:{step:.3f}:{t_end:.2f}">'
        f'<div class="fx-wall-grid">{"".join(cells)}</div></div>'
    )


def storyboard_card(title, meta, rows, t, t_end=None, breadcrumb="Reels Studio / Storyboard", top=96):
    """Notion-style storyboard table card (works foreground OR tucked behind the speaker's head).

    meta: dict like {"Status": "In edit", "Format": "Editorial", "Owner": "Creator"}
    rows: list of tuples (num, anchor, spoken, on_screen)
    """
    meta_html = []
    for k, v in meta.items():
        val = f'<span class="fx-sb-pill">{esc(v)}</span>' if k.lower() == "status" else f"<span>{esc(v)}</span>"
        meta_html.append(f"<div>{esc(k)}</div><div>{val}</div>")
    row_html = "".join(
        f"<tr><td>{esc(r[0])}</td><td>{esc(r[1])}</td><td>{esc(r[2])}</td><td>{esc(r[3])}</td></tr>"
        for r in rows
    )
    return (
        f'<div class="fx-sb" data-fx-at="{t:.2f}"{_until_attr(t_end)} style="top:{top}px;opacity:0">'
        f'<div class="fx-sb-bar"><span>{esc(breadcrumb)}</span><span>Synced</span></div>'
        f'<div class="fx-sb-body">'
        f'<div class="fx-sb-title">{esc(title)}</div>'
        f'<div class="fx-sb-meta">{"".join(meta_html)}</div>'
        f'<div class="fx-sb-sec">Storyboard</div>'
        f'<table class="fx-sb-tbl"><thead><tr><th>#</th><th>Beat</th><th>Spoken line</th><th>On screen</th></tr></thead>'
        f'<tbody>{row_html}</tbody></table></div></div>'
    )


def pip_video(src, states, duration, start=0.0, media_start=0.0, track_index=8, vid_id=None):
    """Floating rounded PiP reference reel that smoothly toggles between focus and docked size.

    states: list of (t, x, y, scale), e.g. [(0.0, 0, -560, 1.85), (5.5, 0, 0, 1.0)]
    start / duration: exact timeline window for the PiP video (must not exceed source clip length).
    """
    is_img = src.lower().endswith((".jpg", ".jpeg", ".png", ".webp"))
    el_id = vid_id or _next_vid_id("fx-pip")
    media = (
        f'<img src="{esc(src)}">'
        if is_img
        else (
            f'<video id="{esc(el_id)}" class="clip" src="{esc(src)}" data-start="{start:.2f}" '
            f'data-media-start="{media_start:.2f}" data-duration="{duration:.2f}" '
            f'data-track-index="{track_index}" muted></video>'
        )
    )
    data = html.escape(json.dumps([[round(t, 2), x, y, sc] for t, x, y, sc in states]), quote=True)
    return f'<div class="fx-pip-wrap" data-fx-pip="{data}">{media}</div>'
