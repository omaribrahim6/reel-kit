# Creator Edit Notes & Hard Rules

Append your own preferences and review notes here. **These override defaults in format READMEs.**

## Default Battle-Tested Rules
- **Process over product pitch:** Show *how* something was built or solved (tools, architecture, real numbers), not marketing fluff.
- **Clean "Words only" section:** Always keep a pure spoken script at the top of `SCRIPT.md` with zero B-roll notes inside spoken lines.
- **Never auto-flip or auto-colour-grade footage:** Keep talking-head clips as shot; only apply `tools/grade.py` when explicitly requested on specific beats.
- **Zero dead air (> 0.30s):** Never merge word ranges across pauses longer than `0.30s`. Always pass `tools/check_silence.py` on both `work/cut.mp4` and `out/final.mp4`.
- **No split-second face flashes:** Automatically close gaps `< 0.60s` between consecutive B-roll cards (`close_micro_gaps()`).
- **No caption collisions:** Keep stamps, tags, and overlays clear of caption zones and inspect `hyperframes snapshot` PNGs before rendering.
- **Wait for full review notes:** Collect all creator review notes on a render before re-rendering once.
