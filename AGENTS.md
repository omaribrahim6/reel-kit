# Reel Kit - End-to-End AI Video Playbook

Agent playbook for producing short-form vertical tech reels (Instagram Reels / TikTok / Shorts) from idea to final loudness-normalized MP4.

**Read before starting any video task:**
1. `NOTES.md` - Accumulated creator preferences and hard rules (overrides everything else).
2. `IDEAS.md` - Backlog of reel ideas, recommended formats, and statuses.
3. `formats/README.md` - Catalog of the 4 built-in formats (`whiteboard`, `splitcard`, `cutout`, `editorial`) and when to pick each.
4. `broll/library/catalog.json` - Reusable labelled B-roll photo library (check before asking the creator for new photos).

---

## Pipeline Stages (Do Each Stage Cleanly)

### Stage 0 - Idea & Scaffold
1. Log ideas in `IDEAS.md` with a recommended format (`whiteboard`, `splitcard`, `cutout`, or `editorial`).
2. Scaffold a new reel folder:
   ```bash
   .venv/bin/python tools/new_video.py <slug> --format <format>
   ```
   (On Windows: `.venv\Scripts\python.exe tools\new_video.py <slug> --format <format>`)
3. Read the chosen format's `README.md` before scripting: length, rhythm and card kinds differ per format.
4. When the creator sends a link to a reel they like as a new format, follow "Adding a new format from a reference reel" in `formats/README.md`: pull it, transcribe it, study its frames, build the format, prove it on their footage, then add it to the catalog.

### Stage 1 - Research, Script & Storyboard (`videos/<slug>/SCRIPT.md`)
1. Verify all stats, repo names, and technical details from real sources first (never leave placeholders).
2. Put a clean **Words only** section at the top of `SCRIPT.md` with zero editing notes mixed into spoken lines.
3. Fill out the **Storyboard** table (`# | Beat | Spoken line | On screen | Tool / Component`) before editing footage.

### Stage 2 - Ingest Raw Clips (`raw/` -> `work/take.mp4`)
```bash
.venv/bin/python tools/concat_takes.py videos/<slug>/raw -o videos/<slug>/work/take.mp4
```
Hard rule: never flip/unmirror footage and never auto-colour-grade unless explicitly requested.

### Stage 3 - Transcribe, Cut & Audit
1. Transcribe word-level timestamps:
   ```bash
   .venv/bin/python tools/transcribe.py videos/<slug>/work/take.mp4 videos/<slug>/work/words.json
   ```
2. Find speech the transcript missed and snap squeezed word edges:
   ```bash
   .venv/bin/python tools/check_gaps.py videos/<slug>/work/take.mp4 videos/<slug>/work/words.json --fix videos/<slug>/work/words.json
   ```
   Transcribe every flagged window on its own and correct `words.json` before cutting.
3. Split pauses > `0.30s`:
   ```bash
   .venv/bin/python tools/auto_keep.py videos/<slug>/work/words.json videos/<slug>/work/keep.json --max-gap 0.30
   ```
4. Review `work/words.script.txt` next to `SCRIPT.md`, drop retakes/stutters, and never merge across gaps > `0.30s`.
5. Cut on word edges with alternating `1.0x` / `1.14x` punch-in:
   ```bash
   .venv/bin/python tools/cut.py videos/<slug>/work/take.mp4 videos/<slug>/work/words.json videos/<slug>/work/keep.json videos/<slug>/work/cut.mp4
   ```
6. Mandatory silence gate:
   ```bash
   .venv/bin/python tools/check_silence.py videos/<slug>/work/cut.mp4 --words videos/<slug>/work/words.cut.json
   ```
7. Mandatory stutter gate (Whisper hides stutters, so a clean transcript proves nothing):
   ```bash
   .venv/bin/python tools/check_stutters.py videos/<slug>/work/cut.mp4 videos/<slug>/work/words.cut.json
   ```
   Read every "heard" line against its "words" line and check each flagged moment in the audio. Fix real ones in `words.json` / `keep.json` and cut again. Pass false alarms by time with `--reviewed 14.85,22.33`, and tell the creator which ones you passed.

### Stage 4 - Captions & B-Roll in HyperFrames
1. Read `formats/<format>/README.md` before editing `videos/<slug>/build_hf.py`.
2. Anchor every scene, pop-in (`data-at`), and label to exact word timestamps from `work/words.cut.json`.
3. Aim for a visual change every 2-3 seconds, close micro-gaps `< 0.60s` to prevent split-second face flashes, and keep overlays above captions (`y < 1220px`).
4. Check the cut, build the page and take snapshots, then inspect `work/snaps` BEFORE rendering:
   ```bash
   .venv/bin/python tools/finish.py <slug> --preview
   ```
   Add the `--reviewed` times from Stage 3 if there are any. For other moments, run `npx --yes hyperframes@0.10.15 snapshot --at 2,8,16 --out ../work/snaps` inside `videos/<slug>/hf`.

### Stage 5 - Render, Loudness Mix & Final Silence Gate
Once the snapshots look right, one command repeats the checks, renders, mixes to -14 LUFS and checks `out/final.mp4`. It stops at the first failure:
```bash
.venv/bin/python tools/finish.py <slug>
.venv/bin/python tools/finish.py <slug> --music music/hype/track.mp3 --drop <drop_sec> --land <land_sec>
```
To redo only the mix, call `tools/mix.py` yourself, then run `tools/check_silence.py` on `out/final.mp4`.

Voice-only (recommended when adding in-app Instagram/TikTok audio):
```bash
.venv/bin/python tools/mix.py videos/<slug>/out/render.mp4 --voice-only videos/<slug>/out/final.mp4
```
Or with a local music track (`-11 dB` under voice):
```bash
.venv/bin/python tools/mix.py videos/<slug>/out/render.mp4 music/hype/track.mp3 videos/<slug>/out/final.mp4 --drop <drop_sec> --land <land_sec>
```
Run `tools/check_silence.py` on `out/final.mp4` before delivering.

### Stage 6 - Continuous Improvement
Append every piece of creator review feedback and its general rule to `NOTES.md` before re-rendering.
