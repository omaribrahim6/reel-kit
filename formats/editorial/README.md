# Format: Editorial (from @chandlerintelligence)

Seated talking-head tech breakdown with **storyboard-first planning**, depth-layered text and cards tucked **behind the speaker's head**, clean shadowed captions (no box), typing prompt bars, crisp tool badges, GitHub repo cards, magazine-cover typography, animated tone-curve panels, opt-in FFmpeg colour-grade slider reveals, whip-pan and recursive-zoom transitions, and 3x3 reel walls.

Every visual component lives in `tools/fx.py`, so you can also mix any single capability (prompt bar, whip pan, behind-head title, 3x3 wall, slider reveal) into `whiteboard`, `splitcard`, or `cutout`.

**Copy from `reference/`** (frames from the real reel): `De8SPjEAuV0.cuts.jpg` = every cut with its time, `De8SPjEAuV0.timeline-01..06.jpg` = every 0.5 s. Generate a local contact sheet with `hyperframes snapshot` to verify your layout.

Source (local copy in `reference/`, mp4 gitignored, transcript committed):
| Reel | Posted | Length | Likes / comments | Shape |
|---|---|---|---|---|
| [Claude Edited This](https://www.instagram.com/reel/De8SPjEAuV0/) `De8SPjEAuV0` | 2026-10-26 | 85 s | **23,558 / 26,341** | Editorial breakdown / workflow showcase |

Studied 2026-12-10. `NOTES.md` still overrides everything.

> **Hard rule (`NOTES.md`):** Never automatically colour-grade default talking-head footage. `tools/grade.py` and `fx.slider_reveal()` are strictly **opt-in** for beats where the creator or approved storyboard explicitly calls for a colour look or before/after reveal.

## When to pick it
- Presenter is **seated** (desk or chest-up) explaining an AI workflow, editing breakdown, or reacting/pausing over another clip (`fx.pip_video()`).
- The reel leans on **clean cinematic typography & subtle motion graphics** (behind-head mastheads, typing prompt pills, GitHub cards, whip pans, 3x3 proof walls) rather than hand-drawn Excalidraw whiteboards (`whiteboard`) or top-card splits (`splitcard`).

## Capabilities & Helpers (`tools/fx.py` + `tools/`)

| Capability | Tool / Helper | What it does |
|---|---|---|
| **Storyboard-first table** | `SCRIPT.md` + `fx.storyboard_card()` | Plan every beat (`# / Beat / Spoken line / On screen / Tool`) before touching footage; optionally render the Notion-style storyboard card on screen. |
| **Windowed person matte** | `tools/cutout_matte.py --start A --end B` | Runs `hyperframes remove-background` only on the 3–8 s window you need behind-head graphics (~1 min instead of ~30 min for a full reel). |
| **Behind-head text & reveals** | `fx.behind_head_text()`, `fx.checkerboard_reveal()` | Giant `InstrumentSerif`, `GeistPixel`, `Inter`, or hollow outline text tucked at `z=1` behind the alpha matte (`z=2`). |
| **Clean shadowed captions** | `build_clean_captions()` | Sentence-case Inter Bold white text with soft drop shadow (no stroke, no box), timed to WhisperX word edges. |
| **Prompt bar** | `fx.prompt_bar(text, t0, t1, t_end)` | Dark Claude-style rounded input pill typing character-by-character with a terracotta cursor and `↑` send button. |
| **Tool badges** | `fx.tool_badge(name, t, t_end, icon=)` | Crisp vector icon tile + bold name (`ffmpeg`, `hyperframes`, `remotion`, `whisper`, `ytdlp`, `claude`, `t3`). |
| **GitHub repo card** | `fx.github_repo_card(...)` | Compact dark GitHub repo card (`Public` pill, description, Star & Fork counts); works foreground or tucked behind the head. |
| **Magazine cover** | `fx.magazine_cover_behind()` + `fx.magazine_cover_fg()` | Thin gold border, editorial kickers, issue line, giant serif masthead behind the head, and crisp SVG vector barcode popping in per beat. |
| **Opt-in FFmpeg grading** | `tools/grade.py` (`warm`, `moody`, `custom`) | Applies FFmpeg curves/saturation/vignette to a separate overlay clip (`--no-audio`) without touching `cut.mp4`. |
| **Before/after slider** | `fx.slider_reveal(graded_src, t0, t1, t_end)` | Sweeps a vertical white divider line + `< >` handle across the frame to reveal the graded clip live. |
| **Animated tone curve** | `fx.grade_panel(steps, t_show, t_end)` | Lightroom/Resolve-style card whose SVG bezier curve, slider knobs, and numeric readouts animate on exact word timestamps. |
| **Whip pan transition** | `fx.whip_pan_js("#stage", t, direction=)` | Deterministic GSAP + SVG directional motion-blur whip pan (`left` / `right` / `up` / `down`). |
| **Recursive zoom** | `fx.recursive_zoom(src, t, duration=, levels=3)` | Nested 3-level rounded picture-in-picture zoom that shrinks, tilts, then spins and pushes through. |
| **3x3 wall of reels** | `tools/fetch_clips.py --wall-grid` + `fx.wall_of_reels()` | Downloads reels via `yt-dlp`, transcodes lightweight `360x640` muted tiles, shrinks the speaker into the centre cell, and pops 8 tiles in around it. |
| **Pause-and-play PiP** | `fx.pip_video(src, states, dur)` | Floating rounded vertical reference video on the left that scales smoothly between focus and docked size. |

## Layout (1080×1920)
| Layer (`z-index`) | Element |
|---|---|
| `z = 0` | `#plate` (`assets/cut.mp4`, carries audio) |
| `z = 1` | `#behind` (behind-head text, magazine masthead, checkerboard matte reveal, tucked cards) |
| `z = 2` | `#personwrap` (windowed alpha `.webm` mattes from `tools/cutout_matte.py`) |
| `z = 3` | `#grades` (opt-in `fx.slider_reveal()` graded clip + vertical `< >` wipe) |
| `z = 4` | `#fg` (prompt bars, tool badges, GitHub cards, magazine frame/barcode, tone curve panel, recursive zoom, 3x3 wall, PiP) |
| `z = 10` | `#caps` (`cap-clean` sentence-case white captions with soft shadow at `y = 1150`, or classic caps at `y = 1360`) |

Fonts (OFL, in `templates/hf/assets/fonts/`): Inter, Instrument Serif, Geist Pixel Square, Geist Mono, Montserrat, Oswald, Virgil.

## Filming
- Seated at desk or chest-up, head centered or slightly right of center (if leaving room for a left-side PiP breakdown card).
- Leave clean headroom in the top third (`y = 150..550`) so behind-head headlines, prompt bars, GitHub cards, and magazine mastheads sit cleanly above/behind the top of your head.
- Even, calm background behind the head makes `tools/cutout_matte.py` edges extra crisp.

## Build
```powershell
.venv\Scripts\python.exe tools\new_video.py <slug> --format editorial
```
1. Write the **Storyboard table** in `SCRIPT.md` first and approve it before editing (or before filming).
2. Run Stage 2–3 (`concat_takes.py` → `transcribe.py` → `auto_keep.py` → `cut.py` → `check_silence.py`).
3. Prep only the optional assets your storyboard needs (`cutout_matte.py`, `grade.py`, `fetch_clips.py --wall-grid`).
4. Wire `MATTES`, `BEHIND`, `GRADES`, `FG`, `EXTRA_JS` in `build_hf.py`, run it, then `npm run check` and `hyperframes snapshot`.

## Gaps vs the source (2026-12-10)
- Real editor-timeline screenshots are captured per video (e.g. headless Chrome or desktop screenshot) rather than mocked up, matching Chandler's own advice at 0:39.
- `fx.wall_of_reels()` keeps the centre tile live in the 3x3 grid via a timed video/image cell; for animated shrink-from-fullscreen directly on `#plate`, add a GSAP scale tween on `#stage` right before `t_shrink` if desired.
- Comment-keyword CTA auto-DM requires an external IG DM automation tool.
