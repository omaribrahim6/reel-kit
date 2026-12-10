# Reel Kit (AI Reels Studio)

An agent-driven studio for short-form vertical tech reels (Instagram Reels, TikTok, YouTube Shorts): from raw phone clips to word-accurate jump cuts, animated captions, B-roll cards, diagrams, and loudness-normalized renders.

No Premiere or CapCut timeline dragging. Built to run locally with **FFmpeg**, **WhisperX**, and **HyperFrames**, driven by **T3 Code**, **Claude Code**, **Codex**, **Gemini / Antigravity**, **Cursor**, or **OpenCode**.

---

## Quick Start

### 1. Clone and set up the workspace

```bash
git clone https://github.com/omaribrahim6/reel-kit.git
cd reel-kit
python3 -m venv .venv
```

Activate your venv and install Python deps (or run the doctor):

**macOS / Linux:**
```bash
.venv/bin/pip install whisperx yt-dlp pillow
.venv/bin/python tools/setup.py
python3 install.py
```

**Windows PowerShell:**
```powershell
.venv\Scripts\pip.exe install whisperx yt-dlp pillow
.venv\Scripts\python.exe tools\setup.py
python install.py
```

`install.py` installs the `reels-studio` skill into your detected agent harnesses (`~/.claude/skills`, `~/.codex/skills`, `~/.gemini/skills`, `~/.cursor/skills`, `~/.config/opencode/skills`, or `~/.agents/skills`).

Or install just the skill with the Agent Skills CLI:
```bash
npx skills add omaribrahim6/reel-kit
```

### 2. Scaffold your first reel

```bash
.venv/bin/python tools/new_video.py my-first-reel --format whiteboard
```

Available formats (see [formats/README.md](formats/README.md)):
- `whiteboard` (default): full-frame talking head + Excalidraw-style step-by-step whiteboard diagrams + dark cards + ALL CAPS captions.
- `splitcard`: card on top, caption in the middle, framed talking head at the bottom + comment-keyword CTA.
- `cutout`: standing presenter cut out cleanly over scrolling GitHub pages, READMEs, and repo cards.
- `editorial`: behind-head depth typography, prompt bars, tool badges, magazine covers, opt-in colour grade reveals, 3x3 reel walls, and pause-and-play PiP.

### 3. Open the folder in your AI coding agent

Open `reel-kit/` in T3 Code, Claude Code, Codex, Cursor, or Antigravity and tell it:
> "Write a script and storyboard for `videos/001-my-first-reel/SCRIPT.md` about [your topic]."

Drop your raw phone clips into `videos/001-my-first-reel/raw/`, then tell the agent:
> "Run stages 2 to 5 on `videos/001-my-first-reel`."

---

## Pipeline Stages

1. **Research & Storyboard (`SCRIPT.md`)**: clean words-only teleprompter section + visual storyboard table before touching footage.
2. **Ingest (`tools/concat_takes.py`)**: joins phone clips in exact order without flipping or colour-grading.
3. **Transcribe & Auto-Cut (`tools/transcribe.py` -> `tools/auto_keep.py` -> `tools/cut.py`)**: word-level WhisperX timestamps, splits pauses > `0.30s`, alternating `1.0x` / `1.14x` punch-ins, verified by `tools/check_silence.py`.
4. **Captions & B-Roll (`build_hf.py` + HyperFrames)**: every visual beat anchored to exact word timestamps, micro-gaps closed automatically (`>= 0.60s`), visually inspected via `hyperframes snapshot` before rendering.
5. **Audio Mix (`tools/mix.py`)**: `-14 LUFS` voice loudness normalization (voice-only for in-app IG/TikTok audio, or mixed with local music under `-11 dB`).

---

## Requirements

- **Python 3.10+** (`.venv` with `whisperx`, `yt-dlp`, `pillow`)
- **FFmpeg & FFprobe** on `PATH`
- **Node.js 18+ & npx** (for `hyperframes`)
- All 8 open-license (OFL) fonts are bundled in `templates/hf/assets/fonts/`.

Run `.venv/bin/python tools/setup.py --check` at any time to verify your machine.

---

## License

MIT
