# Formats

Each folder here is one vertical reel edit style you can film for. Start a reel in one with:

```powershell
.venv\Scripts\python.exe tools\new_video.py <slug> --format <name>
```

`new_video.py` lists every folder that has a `build_hf.py`, so a new format needs no code change to show up.

## Catalog

| Format | Look | Best for | Source reels run | Source | Added |
|---|---|---|---|---|---|
| [`whiteboard`](whiteboard/README.md) (default) | Full-frame talking head, ALL CAPS captions, full-screen whiteboard / dark cards | Numbered "how I did X" breakdowns | ~90 s | @aidendjohnston | 2026-12-06 |
| [`splitcard`](splitcard/README.md) | Card on top, caption in the middle, face in a bracketed window at the bottom | One tool or one claim, comment-keyword CTA | ~40 s | @nick_saraev | 2026-12-10 |
| [`cutout`](cutout/README.md) | Standing upper body cut out over full-screen pages (GitHub, READMEs, profiles), one-word captions on the chest | Repo / tool roundups and walkthroughs of things on screen, filmed standing | ~85 s | @jens.heitmann | 2026-12-10 |
| [`editorial`](editorial/README.md) | Seated talking head with behind-head depth typography, magazine covers, typing prompt bars, tool badges, GitHub cards, opt-in grade slider reveals, whip pans, 3x3 reel walls, clean shadowed captions | AI workflow showcases, edit/tool breakdowns, pause-and-play reaction reels | ~85 s | @chandlerintelligence | 2026-12-10 |

Studied but not built yet: @snackoverflowgeorge numbered series with cutout presenter on gradient (`reference/2026-12-07-snackoverflowgeorge-format.md`).

## Picking a format (do this for every idea you pitch)
Decide from **how you film it** and **what is on screen**, then say why in one line:
| Presenter is... | The reel shows... | Format |
|---|---|---|
| Seated | A numbered "how I did X" story, an architecture or process to draw | `whiteboard` |
| Seated | One tool or claim, a list ticked off, or a T3 Code workflow (prompt typed, tool calls, result) | `splitcard` (tool drop / list / workflow variant) |
| Seated | Clean editorial typography behind his head, prompt bars, opt-in colour grade reveals, whip pans, 3x3 reel walls, or a pause-and-play breakdown of another clip | `editorial` |
| Standing | Repos, READMEs, docs or profiles he walks through, a roundup of 3 to 5 things | `cutout` |
If two fit, pitch the one whose source reel performed best for that shape and name the runner-up.

## Folder contract

```text
formats/<name>/
├── README.md      # The spec: why it works, layout px table, card kinds, rhythm table, script shape, filming notes, gaps vs the source
├── template.tpl   # HyperFrames page (placeholders %DUR% %SCENES% %LABELS% %CAPS% %JS% %EXTRA_JS%, rendered by render_hf_html)
├── build_hf.py    # Starter copied into videos/<slug>/ ({{SLUG}} is replaced)
├── <name>.py      # Optional helpers specific to this format
├── reference/     # Frames from the REAL source reels (tools/ref_frames.py). This is the target to copy.
│   ├── <id>.cuts.jpg          # Frame after every cut / card swap, stamped with its real time
│   └── <id>.timeline-NN.jpg   # Every 0.5 s, stamped, 32 tiles per sheet
└── demo.jpg       # Optional local preview sheet rendered on your footage.
```

**When building or editing a video in a format, study `reference/` first, then `README.md`.** `demo*.jpg` only shows what our template currently does; where it differs from `reference/`, the reference is right and the template has a gap.

Shared across formats: `tools/` (cut, captions timing, silence gate, mix), `templates/hf/` (fonts, HyperFrames config), `NOTES.md` (always wins).

## Adding a new format from a reference reel

1. **Pull it:** `python tools/fetch_clips.py --info -o reference <url>` downloads the reel to `reference/<id>.mp4` (gitignored) with `<id>.info.json` (creator, likes, comments, date) for the credit line.
2. **Transcribe:** `python tools/transcribe.py reference/<id>.mp4 reference/<id>.words.json` writes word timestamps and a readable `reference/<id>.words.script.txt`.
3. **Study it:** `python tools/ref_frames.py reference/<id>.mp4 formats/<name>/reference` saves stamped timeline and cut sheets from the real reel (commit them; the mp4 stays local). Pull 3 to 4 full-res frames too. Measure the layout in px, list every card kind, time each beat against the transcript, and note why it performs (comments vs likes, pace of visual change).
4. **Build it:** `formats/<name>/template.tpl` + `build_hf.py` (+ helpers). Reuse `render_hf_html`, captions timing and the `data-at` pop system. Use only OFL fonts, saved to `templates/hf/assets/fonts/`.
5. **Prove it:** build a test render from any cut take (`work/cut.mp4` + `words.cut.json`), run `hyperframes check` and `snapshot`, look at the frames next to `reference/` and fix until it matches. Save the contact sheet as `demo.jpg`.
6. **Write `README.md`** in the shape of `splitcard/README.md`, including **gaps vs the source** and any conflict with `NOTES.md` (ask the creator, never silently override).
7. **Add a catalog row** above and commit.
