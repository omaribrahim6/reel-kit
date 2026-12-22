# Format: Whiteboard (default)

Aiden-style talking head (@aidendjohnston) with jump cuts and 1.14x punch-ins, 2 to 3 word ALL CAPS captions, white section labels, and full-screen B-roll: Virgil whiteboard diagrams that build up word by word, dark `#121114` cards, GitHub cards, and person overlays.

- Studied from four @aidendjohnston reels (`DgPEpaRxLoC`, `DgUHUJQzGDj`, `Dgj84PGzm13`, `DgmXpmjz_RZ`). **The source frames are not in this repo** (they belong to the creator). To compare against the real edit, pull the reels at `instagram.com/reel/<id>` with steps 1 to 3 of [Adding a new format](../README.md#adding-a-new-format-from-a-reference-reel).
- Hard rules: `NOTES.md`.
- Scaffold a new reel with `python tools/new_video.py my-reel --format whiteboard`.
- Best for: numbered breakdowns ("Problem 1... so step 1, <tool>").

Files: `template.tpl` (HyperFrames page, the default in `tools/render_helpers.py`), `build_hf.py` (copied into each new video by `tools/new_video.py`).
