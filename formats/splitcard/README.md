# Format: Splitcard (from @nick_saraev)

Card on top, caption in the middle, the presenter's face in a framed window at the bottom. Hard cuts to a full-screen talking head, to a card with no face, and to a comment-keyword CTA.

Sources (local copies in `reference/`, mp4s gitignored, transcripts committed):
| Reel | Posted | Length | Likes / comments | Variant |
|---|---|---|---|---|
| [fastsh](https://www.instagram.com/reel/DgueSXXhlpn/) `DgueSXXhlpn` | 2026-12-09 | 37 s | 141 / 72 | Tool drop |
| [5 YC repos](https://www.instagram.com/reel/DggdsQVNYwe/) `DggdsQVNYwe` | 2026-12-04 | 51 s | 99 / 26 | List / roundup |
| [Floor plan → 3D walkthrough](https://www.instagram.com/reel/Dgqow7OT-0k/) `Dgqow7OT-0k` | 2026-12-07 | 42 s | **2,780 / 2,174** | Workflow tutorial with app UI |

Studied 2026-12-10 frame by frame. **Copy from `reference/`** (frames from Nick's real reels): `overview.jpg` = one row per reel, `<id>.cuts.jpg` = every cut with its time, `<id>.timeline-NN.jpg` = every 0.5 s. Run `hyperframes snapshot` on your footage to inspect framing.

`NOTES.md` still overrides everything.

## Why it works
- The face never leaves the screen for long, but the top half changes **every 1 to 1.5 s** (card swaps, counters ticking, checkmarks and tool calls landing on words). Faster than Aiden's 2 to 3 s.
- **The workflow reel did 20x the others.** It shows the thing being done (photo uploaded, prompt typed, tool calls running, result) instead of describing a tool, and the CTA offers the exact prompts. Comments almost equal likes on all three because of "comment KEYWORD".
- Real numbers in every beat (39 s → 21 s, 71x fewer tokens, $2,000+ per walkthrough).

## Variants (pick by what's being shown)
| Variant | Use when | Backbone |
|---|---|---|
| **Tool drop** (source 37 s) | One tool or repo, one claim | Hero card → repo card → problem steps → Old/Now fix → benchmark → works-with checklist → CTA |
| **List / roundup** (source 51 s) | 3 to 5 tools, repos or tips | Master checklist "5 GitHub repos 0/5" ticking per name → per item: card-only repo card ("The first is…") with the README line highlighted as he reads it → item checklist "gstack 1/3" (or the stat as title: "71x fewer tokens 2/3") → next item, alternating light/dark theme per item → CTA |
| **Workflow tutorial** (source 42 s) | Showing how something was built in T3 Code / Claude Code | Hook with result images → card-only before/after → **T3 composer**: file chip uploads, prompt types itself → **T3 thread**: tool calls land one by one, current one outlined → result images / renders → price or payoff counter → the guide doc ("every prompt I used") → CTA |

## Layout (1080×1920)
| Zone | Spec |
|---|---|
| Background (theme) | `light` `#ECECEA` + perspective grid. `dark` `#0c0c0e` + dot grid. `blue` blueprint `#17406f` + grid. `paper` warm `#e7dfd1` + grid. **Match the theme to the topic** (blueprint for architecture) and switch it to mark sections. |
| Top zone | x 90 to 990, bottom edge at **y 915** (split) or **y 1235** (card mode, `zone(..., tall=True)`). |
| Card | 900 px wide, radius 30, `#111114` (or light `#fafafa`). Frame skin: `brackets` (blue L corners, 6 px) or `handles` (thin grey selection box with square handles, Figma style). |
| Caption | Split: centred on y ≈ 1030, Inter 600, 84 px, sentence case. Card mode: y ≈ 1320. Full: white Inter 500, 60 px on the chest (y ≈ 1300). 1 to 3 words, a highlighted word can sit anywhere in the caption. Highlight skin: `pixel` (Silkscreen uppercase chip) or `pill` (Inter bold, rounded). |
| Face window | x 90 to 990, top **y 1160**, bleeds off the bottom. Nick's sits lower with his head popping out (person matte); see Gaps. |

Fonts (all OFL, in `templates/hf/assets/fonts/`): Inter, Geist Pixel Square (titles, big numbers; stroked to fake bold), Silkscreen Bold (pixel chips), Virgil (stickers, "comment" script).

## Components (`splitcard.py` + `template.tpl`)
| Helper / class | What it does |
|---|---|
| `zone(*parts, tall=)`, `card(inner, light=, height=)` | Bottom-aligned stack in the top zone; framed card. |
| `checklist(title, rows, times)` | Title + `0/N` counter pill (filled while counting, outlined when done). Rows dim until their time, then checked with a blue outline as the current row. |
| `counter(labels, times)` | Any ticking label: `$1,626 → $1,999 → $2,000+`, `100% → 58%`. |
| `mark(text, t0, t1)` | Blue highlighter sweeps across text as it's read (README lines). |
| `typed(text, t0, t1)` | Text types itself out. |
| `cursor([(t, x, y), ...])` | Mouse cursor glides between points with a click squash on arrival. |
| `t3_compose(project, prompt, (t0, t1), file=(src, name, t))` | T3 Code new-thread screen (clean IDE/agent composer mockup): file chip pops "Uploading..." → ready, prompt types, model + send row. |
| `t3_thread(project, thread, [(t, kind, payload)])` | T3 thread: user bubble, assistant text, tool rows (`("Bash ", "npm run build")`) outlined while running then checked, result image. |
| `.sc-title`, `.sc-big`, `.sc-steps`, `.sc-ba`, `.sc-sticker`, `.sc-shot`, `.sc-cta` | Pixel title, big pixel card text, step pill, before/after, handwritten sticker, screenshot fill, comment CTA. |

Timing attributes on any element: `data-at` (pop in), `data-until` (hide), `data-on` / `data-done` (state), `data-mark`, `data-type`, `data-move`. All are plain timeline tweens, so every seek renders the same frame.

## Rhythm (fastsh, tool drop)
| Time | Mode | Beat |
|---|---|---|
| 0.0 to 4.5 | split, light | Hook: result + numbers. Hero card, then token grid 100% → 58%. |
| 4.6 to 8.4 | split, light | Name it, free + open source, how new it is. Logo, then repo card. |
| 8.7 to 10.5 | full | Social proof. |
| 10.7 to 15.7 | split, light | The problem, in steps. |
| 15.8 to 21.3 | split, dark | The fix (Old → Now, flow + sticker). |
| 21.5 to 26.1 | full | Payoff in plain words. |
| 26.2 to 30.5 | split, light | Proof: real benchmark screenshot, before/after. |
| 30.8 to 33.9 | split, light | Works-with checklist. |
| 34.0 to 37.0 | cta | "Comment FAST". |

## Rhythm (floor plan, workflow tutorial)
| Time | Mode | Beat |
|---|---|---|
| 0.0 to 2.5 | split, paper | Hook title "AI is taking *architects' jobs?*" over plan + render images. |
| 2.5 to 7.4 | card, blue → dark | Photo of the floor plan, plan → 3D model → render, stacked before/after. |
| 7.6 to 8.3 | full | "Let me show you how." |
| 8.4 to 15.3 | split, paper → blue | Composer: cursor drops the photo, prompt types. Thread: Read → Write → Bash land on words, Blender screenshot inside. Labels pop on furniture / paint / lights. |
| 15.4 to 19.5 | card, dark | Draw the camera line across the plan, camera view below. |
| 19.9 to 27.6 | split, paper → blue | Renders fill a 2x2 grid; thread shows a materials table, then the generate_video tool call with its JSON. |
| 27.9 to 35.0 | split, dark → light | Final walkthrough video with a mini-map; "Same layout / Same lighting / Same materials" chips. |
| 35.3 to 38.3 | split, blue | Price counter $1,626 → $2,000+ per walkthrough. |
| 38.4 to 42.5 | split → cta | The guide doc with every prompt, then "comment Workflow". |

## Script shape
- Tool drop: Result + two numbers → name + "free, open source, dropped N days ago" → problem → fix → one benchmark → works with → comment keyword.
- List: one hook line + "This is N repos, some from X" → per item: "The first is X, <what it does in one line>, <one number>" → comment keyword.
- Workflow: "X is now taking Y's jobs, because you can <result>, using only <tool>. Let me show you how." → "First / Then / Next / Finally" steps, each one an action in the app → who pays for this → "comment WORD for the full guide with every prompt".
- Always the creator's natural voice (casual, real numbers, no pitch words per `NOTES.md`). Never promise a guide or repo that doesn't exist yet.

## Filming for this format
- Seated, chest-up, eye level, head centred, plain wall. The window crops to the face, so a busy room reads worse here than in the whiteboard format. For standing / full upper body, use a standing format instead (see `formats/README.md`).
- Mic visible in full-mode shots is fine.

## How to build one
```powershell
.venv\Scripts\python.exe tools\new_video.py <slug> --format splitcard
```
Then the normal Stage 2 to 3 pipeline. In `build_hf.py` set `HIGHLIGHT`, `FACE_Y, FACE_S` (tune once per shoot from a snapshot), `MODES` and `SCENES`. For T3 beats, record or screenshot the real result (renders, app, terminal output) for `img` items; the composer and thread themselves are drawn by the template.

## Gaps vs the references (2026-12-10)
- **Head pop-out not built.** Nick's head breaks out above the face window, which needs a per-frame person matte (e.g. RobustVideoMatting) rendered as an alpha WebM. Until then the window sits higher (y 1160) so the whole head fits. Update 2026-12-10: the `cutout` format now makes that alpha WebM locally with `hyperframes remove-background` (see `formats/cutout/README.md`), so the pop-out is buildable; not wired into splitcard yet.
- Not built: line drawing across an image (camera path), video playing inside a card with a scrubber, image dragged in by the cursor, the architectural wall border, the Figma x/y/w/h readout. Add them when a reel needs them.
- Skipped the pixel crab mascot (Claude Code's, not a format element) and the 3D tilt on the Old card.
- Nick's IG captions recap the video. Ours stay tags-only per `NOTES.md`.
- Comment-keyword CTA needs an IG auto-DM tool to deliver the link.
