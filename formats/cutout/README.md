# Format: Cutout (from @jens.heitmann)

Presenter **standing, upper body**, cut out of his own background and placed in front of full-screen content: GitHub pages that scroll and get highlighted, a stack of repo cards, a portrait grid, big counters. He jumps between full size, a bottom corner and small on black. One word of caption at a time on his chest. Between content beats he is just himself in his real room.

**The source frames are not in this repo** (they belong to the creator). To compare against the real edit, pull the reel below with steps 1 to 3 of [Adding a new format](../README.md#adding-a-new-format-from-a-reference-reel). Run `hyperframes snapshot` to inspect your cutout framing.

Source:
| Reel | Posted | Length | Likes / comments | Shape |
|---|---|---|---|---|
| [Four horsemen of vibe coding](https://www.instagram.com/reel/Dgvvi5Txj8U/) `Dgvvi5Txj8U` | 2026-12-09 | 84 s | **3,335 / 1,203** | Series episode, 4-repo roundup |

Studied 2026-12-10. `NOTES.md` still overrides everything.

## When to pick it
- Presenter is **standing** (waist or chest up), not at the desk.
- The reel walks through **things on screen**: repos, READMEs, profiles, docs, a list of 3 to 5 tools. The page is the star and he points at it.
- Seated single-tool or T3 workflow demo: use `splitcard`. Seated numbered "how I did X" story: use `whiteboard`.

## Why it works
- His body never leaves, but the backdrop changes **every 2 to 3 s** (cuts at 27.9, 32.5, 33.5, 37.0, 40.5, 41.6, 44.2, 46.3, 49.5, 51.8, 54.0, 56.7, 61.3, 63.7, 68.5, 72.3, 77.1 s).
- The highlighter tracks the exact sentence he is reading off the README, so viewers read along.
- Real proof on screen: the repos themselves, star counts ticking to 1.02M, the creators' faces and names.
- Series framing ("Welcome back to GitHub Go To...") and a comment keyword CTA ("comment horsemen"): 1,203 comments.

## Beat map of the source (84 s)
| Time | Says | Screen |
|---|---|---|
| 0.0 to 9.3 | Hook: "four GitHub repos known as the four horsemen... top engineers are using" + "Let's talk about it." | Dimmed 2x2 grid of the four creators' circular portraits, black line-boxed title "Make your Claude Code build / like a 100X engineer" (starts centred, snaps to the top at 0.5 s). Cutout big, walks in. |
| 9.9 to 16.6 | Series intro: "Welcome back to GitHub Go To, where I talk about open source tools..." | Plain talking head in his real room, series logo at the top. |
| 16.6 to 23.2 | Names the four | Black. Cutout small bottom-right. Yellow header "THE FOUR HORSEMEN", one repo card strip stacks in per name. |
| 23.5 to 27.8 | "close to over a million stars" | Stack dims, green counter 0.21M → 0.97M → 1.02M, yellow "STARS". |
| 28.3 to 68.3 | One repo each (~10 s): name, creator + role, what it does in one line | Repo page full screen, cutout bottom-right. Name gets a yellow outline + yellow label ("GSTACK"). Page zooms on the About, then scrolls to the README; a white spotlight box isolates the sentence he reads while the rest dims, and the highlighter sweeps it word by word. Creator profile page for people (Karpathy). |
| 68.6 to 76.9 | Personal use + analogy ("like building the Megazord") | Black, yellow "MY USE CASE", card stack again, then the analogy image with the four faces on it. Cutout small, low left. |
| 77.1 to 84 | CTA: "links above, or comment horsemen and I'll send it" | Plain talking head, tiny repo URL list at the top. |

## Layout (1080×1920)
| Element | Spec |
|---|---|
| Plate | `cut.mp4` untouched, carries the audio. Shows through wherever no scene is active. |
| Cutout | `cutout.webm` (alpha) over the scenes. Positions in `cutout.py` `POSITIONS`: `full`, `big` (hook), `right` / `left` (0.62 scale, bottom corner over pages), `low` (0.7, centred on black). Hard cuts, no tweens. |
| Captions | One word, Montserrat 800 80 px white + shadow, centred on **y ≈ 1485** (his chest), same spot in every layout. Highlighted words: black Oswald uppercase box. HyperFrames warns this sits in the IG/TikTok bottom safe zone; the source does the same, keep it. |
| Headers | Yellow `#FFE500` Oswald 700 caps, ~100 px, centred near y 250. |
| Title | Oswald 500 64 px, white on black line boxes, near y 210. |
| Pages | GitHub at phone width, captured at 1080 px wide (see Build), full bleed. Spotlight: white-outlined box, rest dimmed 45%. Highlighter: yellow, multiply. |
| Counter | Green `#3ddc5b` Oswald 220 px with black stroke, yellow unit under it. |

Fonts (OFL, in `templates/hf/assets/fonts/`): Montserrat, Oswald.

## Components (`cutout.py` + `template.tpl`)
| Helper | What it does |
|---|---|
| `MOVES` + `moves_js()` | Cutout placement cuts `(t, position)`. |
| `SCENES` (behind him) | `(id, s, e, bg_cls(dim?), html)`. `faces(*imgs)` portrait grid, `shot(img, keys, *sweeps)` pan/zoom page with `sweep(x, y, w, h, t0, t1)` highlighter (image px), `stack([(img, t)])` cards landing one per word. |
| `OVERLAYS` (above him) | `(id, s, e, html)`, one at a time. `title(lines, t)`, `head(text, t)`, `label(text, x, y, t, t1)`, `spot(x, y, w, h, t0, t1)` (frame px), `count(values, times, unit)`. Passed to `render_hf_html` as labels; `overlays_js()` wires their pops. |
| `captions(words, dur, highlight)` | One word per caption on word timestamps. |

## Script shape (the source runs 84 s; length follows the content)
1. **Hook (8 s):** the claim + who uses it ("the repos the top engineers in the world are using") + "Let's talk about it."
2. **Series intro (6 s, optional):** "Welcome back to <series>, where I talk about <topic> I actually use." Pick one series name and keep it.
3. **Name the list + one proof number (10 s):** "Today's repos are A, B, C and D. Together they have over a million stars."
4. **One beat per item (8 to 12 s each):** name → who made it and what they are known for → what it does in one plain sentence (read straight off the README so the highlighter has a line to sweep).
5. **How I use them (8 s):** a personal angle and one fun analogy.
6. **CTA (7 s):** "Links are above, or comment <WORD> and I'll send them to you."

## Filming
- Stand, framed chest or waist up, head in the top third, phone at chest height. Hands in frame are fine, the matte keeps them.
- Plain, evenly lit wall behind, nothing moving. The real room shows on the plain talking-head beats, so make it look decent.
- No hat brim or hair touching the frame edge, so the matte has a clean outline.

## Build
1. Cut as usual (`cut.py`, silence gate).
2. Matte (local, free): `npx --yes hyperframes@0.10.15 remove-background videos/<slug>/work/cut.mp4 -o videos/<slug>/hf/assets/cutout.webm`. Use `tools/cutout_matte.py --start <s> --end <e>` to only matte the segments that need a cutout, keeping local CPU time fast.
3. Pages: screenshot at phone width with HyperFrames' bundled Chrome, e.g. `chrome-headless-shell --no-sandbox --hide-scrollbars --window-size=430,1700 --force-device-scale-factor=2.512 --user-agent="<iPhone UA>" --screenshot=repo.png https://github.com/<owner>/<repo>` (1080 px wide). Read off the image px for `sweep()`.
4. Fill `MOVES`, `SCENES`, `OVERLAYS` in `build_hf.py`, run it, then `npm run check` and `snapshot` and compare with the source reel.

## Gaps vs the source (2026-12-10)
- Hook title does not animate from centre to top; it pops in at the top.
- No yellow outline box (used on the repo name and on quoted lines without dimming); `spot()` is the white, dimmed version.
- Stack cards are whatever image you pass; the source uses cropped page header strips.
- Analogy image with face circles placed on it, the series logo, and the CTA URL list are plain image/overlay work per reel, no helper.
- The highlighter sweeps a box at a constant speed, not word by word.
