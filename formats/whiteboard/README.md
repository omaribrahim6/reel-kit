# Format: Whiteboard (default)

Aiden-style talking head (@aidendjohnston) with jump cuts and 1.14x punch-ins, 2 to 3 word ALL CAPS captions, white section labels, and full-screen B-roll: Virgil whiteboard diagrams that build up word by word, dark `#121114` cards, GitHub cards, and person overlays.

- **Copy from `reference/`**: stamped cut and timeline sheets from four real @aidendjohnston reels (`DgPEpaRxLoC`, `DgUHUJQzGDj`, `Dgj84PGzm13`, `DgmXpmjz_RZ`).
- Full spec: `STYLE_GUIDE.md` (visual + pacing) and `NOTES.md` (hard rules).
- Scaffold a new reel with `python tools/new_video.py my-reel --format whiteboard`.
- Best for: numbered breakdowns ("Problem 1... so step 1, <tool>").

Files: `template.tpl` (HyperFrames page, the default in `tools/render_helpers.py`), `build_hf.py` (copied into each new video by `tools/new_video.py`).
