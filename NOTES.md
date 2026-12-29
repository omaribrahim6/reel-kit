# Creator Edit Notes & Hard Rules

Append your own preferences and review notes here. **These override defaults in format READMEs.**

## Default Battle-Tested Rules
- **Process over product pitch:** Show *how* something was built or solved (tools, architecture, real numbers), not marketing fluff.
- **Clean "Words only" section:** Always keep a pure spoken script at the top of `SCRIPT.md` with zero B-roll notes inside spoken lines.
- **Never auto-flip or auto-colour-grade footage:** Keep talking-head clips as shot; only apply `tools/grade.py` when explicitly requested on specific beats.
- **Zero dead air (> 0.30s):** Never merge word ranges across pauses longer than `0.30s`. Always pass `tools/check_silence.py` on both `work/cut.mp4` and `out/final.mp4`.
- **Whisper is not proof of a clean cut:** It tidies stutters away. Run `tools/check_gaps.py` on the take and `tools/check_stutters.py` on every cut, and listen to each flag.
- **Never splice mid-sentence:** Cut between sentences, at pauses, or around full retakes. Don't stitch words from an unbroken sentence into a new one.
- **Keep the whole head in frame:** Never crop the chin or zoom into the face. In a window layout, head, chin and shoulders must fit inside it.
- **Open on something a stranger understands:** Lead with a problem the viewer already feels or a surprising result, and make each line follow from the one before. A script is not a list of features.
- **Show the real thing:** Use real app screens, pages and clips that match the words being said, not invented UI.
- **Sparse, varied sound effects:** Never repeat the same sound on every beat. No background music unless the creator asks for it.
- **No flicker:** No flashing transitions, harsh shimmer, or elements that toggle on and off within a second.
- **No split-second face flashes:** Automatically close gaps `< 0.60s` between consecutive B-roll cards (`close_micro_gaps()`).
- **No caption collisions:** Keep stamps, tags, and overlays clear of caption zones and inspect `hyperframes snapshot` PNGs before rendering.
- **Wait for full review notes:** Collect all creator review notes on a render before re-rendering once.
