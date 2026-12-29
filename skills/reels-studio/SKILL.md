---
name: reels-studio
description: "End-to-end vertical tech reel editing pipeline using FFmpeg, WhisperX, and HyperFrames (scaffolding, scripting + storyboards, word-edge jump cuts, silence audits, 4 visual formats - whiteboard, splitcard, cutout, editorial - snapshot inspection, and -14 LUFS loudness mixing). Use when creating, scripting, cutting, or rendering short-form vertical videos inside a Reel Kit workspace, or when turning a link to someone's reel into a new reusable edit format."
---

# Reels Studio

Run an end-to-end vertical video pipeline (1080x1920) directly from your coding agent without manual timeline editing.

## 1. Check workspace context first

Read these files in the Reel Kit workspace before touching footage:
1. `NOTES.md` (creator hard rules, overrides everything else)
2. `formats/README.md` (choose `whiteboard`, `splitcard`, `cutout`, or `editorial`)
3. `broll/library/catalog.json` (reuse existing labelled B-roll first)

Verify dependencies with:
```bash
.venv/bin/python tools/setup.py --check
```

## 2. Run the 5-stage pipeline in order

1. **Scaffold & Script (`Stage 0-1`):**
   - `python tools/new_video.py <slug> --format <whiteboard|splitcard|cutout|editorial>`
   - Write `videos/<slug>/SCRIPT.md` with a clean **Words only** section at the top and a **Storyboard** table mapping spoken lines to visual beats.
2. **Ingest (`Stage 2`):**
   - `python tools/concat_takes.py videos/<slug>/raw -o videos/<slug>/work/take.mp4`
   - Never flip/unmirror or auto-colour-grade raw footage.
3. **Transcribe, Auto-Cut & Silence Audit (`Stage 3`):**
   - `python tools/transcribe.py videos/<slug>/work/take.mp4 videos/<slug>/work/words.json`
   - `python tools/check_gaps.py videos/<slug>/work/take.mp4 videos/<slug>/work/words.json --fix videos/<slug>/work/words.json`, then transcribe flagged windows on their own.
   - `python tools/auto_keep.py videos/<slug>/work/words.json videos/<slug>/work/keep.json --max-gap 0.30`
   - Review `work/words.script.txt` against `SCRIPT.md`, drop retakes/stutters, never merge across pauses > `0.30s`.
   - `python tools/cut.py videos/<slug>/work/take.mp4 videos/<slug>/work/words.json videos/<slug>/work/keep.json videos/<slug>/work/cut.mp4`
   - Mandatory gate: `python tools/check_stutters.py videos/<slug>/work/cut.mp4 videos/<slug>/work/words.cut.json`. Check each flag in the audio, fix real ones and cut again, pass false alarms with `--reviewed <times>`.
   - Mandatory gate: `python tools/check_silence.py videos/<slug>/work/cut.mp4 --words videos/<slug>/work/words.cut.json`
4. **HyperFrames Composition & Visual Inspection (`Stage 4`):**
   - Read `formats/<format>/README.md` before editing `videos/<slug>/build_hf.py`.
   - Anchor scenes and `data-at` pops to exact word timestamps in `work/words.cut.json`.
   - Visual change every 2-3s, close micro-gaps `< 0.60s`, keep stamps/overlays clear of captions.
   - `python tools/finish.py <slug> --preview` checks the cut, builds the page and saves snapshots to `work/snaps`. Inspect the PNGs for layout/typo bugs.
5. **Render, Mix & Final Gate (`Stage 5`):**
   - `python tools/finish.py <slug>` renders, mixes to -14 LUFS and checks `out/final.mp4`, stopping at the first failure. Add `--reviewed <times>` or `--music <track>` as needed.
   - To redo only the mix: `python tools/mix.py videos/<slug>/out/render.mp4 --voice-only videos/<slug>/out/final.mp4` (or pass a music track + `--drop` / `--land`).
   - After a manual mix, run `tools/check_silence.py` on `out/final.mp4` before delivering.

## 3. Turn a reel link into a new format

When the creator sends a reel they want to copy the editing style of:
1. `python tools/fetch_clips.py --info -o reference <url>` downloads the video and its creator credit.
2. `python tools/transcribe.py reference/<id>.mp4 reference/<id>.words.json` times every word.
3. `python tools/ref_frames.py reference/<id>.mp4 formats/<name>/reference` saves stamped timeline and cut sheets.
4. Follow "Adding a new format from a reference reel" in `formats/README.md` to build the template, prove it on the creator's own footage, and add it to the catalog.
