<h1 align="center">Reel Kit</h1>

<p align="center">
  <strong>Edit vertical video with your coding agent, from raw takes to a finished MP4.</strong><br>
  Cut pauses and retakes, time captions to each word, and mix the audio locally.
</p>

<p align="center">
  <a href="#formats"><img alt="4 edit formats" src="https://img.shields.io/badge/edit_formats-4-f6866a?style=flat-square&amp;labelColor=252650"></a>
  <a href="#editing-pipeline"><img alt="1080 × 1920 MP4" src="https://img.shields.io/badge/MP4-1080_%C3%97_1920-5159ad?style=flat-square&amp;labelColor=252650"></a>
  <a href="LICENSE"><img alt="MIT License" src="https://img.shields.io/badge/license-MIT-26775f?style=flat-square&amp;labelColor=252650"></a>
</p>

<p align="center">
  <a href="https://omaribrahim.me/content/reel-kit"><strong>Setup prompt</strong></a> &nbsp;·&nbsp;
  <a href="#quick-start">Install</a> &nbsp;·&nbsp;
  <a href="#formats">Formats</a> &nbsp;·&nbsp;
  <a href="#your-first-reel">First reel</a>
</p>

<a href="#formats"><img width="100%" src="docs/formats.svg" alt="Illustrated layouts for Whiteboard, Splitcard, Cutout and Editorial, from left to right."></a>

## Formats

Choose a layout **before you film**. The illustrations above show where the presenter, captions and graphics sit in each one.

| Format | How to shoot it | What goes on screen |
| --- | --- | --- |
| [`whiteboard`](formats/whiteboard/README.md) | Sit down and explain a process. | Full-screen diagrams and numbered steps alternate with the presenter. This is the default. |
| [`splitcard`](formats/splitcard/README.md) | Stay seated and demo one tool. | A card sits above your face, with captions between the two. |
| [`cutout`](formats/cutout/README.md) | Stand and walk through a site or repo. | Your silhouette sits over the page, with short captions across your chest. |
| [`editorial`](formats/editorial/README.md) | Sit down for a breakdown or reaction. | Titles tuck behind your head. Prompt bars, covers and picture-in-picture clips follow the story. |

## Quick start

[Copy the setup prompt](https://omaribrahim.me/content/reel-kit) to have your coding agent walk through the install, or run the commands below.

You'll need Git, **Python 3.10–3.13** for [WhisperX](https://pypi.org/project/whisperx/), **Node.js 22.19+** with npm and npx for [HyperFrames 0.10.15](https://registry.npmjs.org/hyperframes/0.10.15), and **FFmpeg** with **ffprobe** on your PATH. The [eight fonts](templates/hf/assets/fonts/) are included under the [SIL Open Font License](templates/hf/assets/fonts/OFL.txt).

```sh
git clone https://github.com/omaribrahim6/reel-kit.git
cd reel-kit
```

**macOS or Linux**

```sh
python3 -m venv .venv
.venv/bin/python -m pip install whisperx yt-dlp pillow
.venv/bin/python install.py
```

**Windows PowerShell**

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install whisperx yt-dlp pillow
.\.venv\Scripts\python.exe install.py
```

The [installer](install.py) adds the [`reels-studio` skill](skills/reels-studio/SKILL.md) to detected agent directories and runs the [setup check](tools/setup.py). Look for `[OK] Python module: whisperx` before editing. A missing WhisperX install only produces a warning.

<details>
<summary><strong>Install the skill locally or repeat the checks</strong></summary>

- Add `--local .` to the installer command to keep the skill in this project's `.agents/skills` and `.claude/skills`.
- If you already have the workspace and dependencies, `npx skills add omaribrahim6/reel-kit` installs just the skill.
- To check the environment again, run `.venv/bin/python tools/setup.py --check` or `.\.venv\Scripts\python.exe tools\setup.py --check` on Windows.

</details>

## Your first reel

From the repo root, create a project. Replace `whiteboard` with any [format](#formats) above.

```sh
.venv/bin/python tools/new_video.py my-first-reel --format whiteboard
```

On Windows PowerShell:

```powershell
.\.venv\Scripts\python.exe tools\new_video.py my-first-reel --format whiteboard
```

Open the repo in your coding agent. In a fresh workspace, the [project generator](tools/new_video.py) creates `videos/001-my-first-reel/`. Use the folder it prints if you already have other reels.

**Before filming**, try a prompt like this:

> Write a 30-second script in `videos/001-my-first-reel/SCRIPT.md` about how I cut pauses from a recording. Put the spoken lines first. Storyboard a waveform, a pause and the jump cut that removes it.

**After filming**, copy your clips into `videos/001-my-first-reel/raw/` in playback order. Then ask:

> Follow stages 2 through 5 in AGENTS.md for `videos/001-my-first-reel`. Flag repeated takes for me to review. Show me caption and diagram snapshots before rendering. Use a voice-only mix and check the final file for silence.

**To copy a creator's editing style**, send your agent a link to their reel:

> Turn this reel into a new format called `my-style`: <link>. Follow "Adding a new format from a reference reel" in formats/README.md and prove it on my last cut.

The agent downloads the reel with its creator credit, transcribes it, saves stamped frame sheets, then builds and tests a template until your footage matches the reference. The new format shows up in `new_video.py --format` once it has a `build_hf.py`.

The default [transcriber](tools/transcribe.py) uses English speech and runs on CPU. The first run downloads model weights. The finished reel goes in `videos/001-my-first-reel/out/final.mp4`.

## Editing pipeline

| Stage | What happens |
| --- | --- |
| 1. [Storyboard](templates/SCRIPT.template.md) | Separate the teleprompter copy from the shot list and visual cues. |
| 2. [Join takes](tools/concat_takes.py) | Combine clips into `work/take.mp4`, preserving the original footage. |
| 3. [Cut](tools/auto_keep.py) | WhisperX timestamps each word. Split at pauses longer than 0.30 seconds, review retakes and [cut](tools/cut.py) with alternating 1× and 1.14× punch-ins. [Gap](tools/check_gaps.py) and [stutter](tools/check_stutters.py) checks catch speech the transcript missed or tidied away. |
| 4. [Compose](formats/README.md) | Time captions and B-roll to `work/words.cut.json`. Check HyperFrames snapshots for overlaps before rendering. |
| 5. [Mix](tools/mix.py) | Bring the reel to −14 LUFS, optionally add music and run the [silence check](tools/check_silence.py) on the export. |

Once the cut is ready, [`tools/finish.py <slug> --preview`](tools/finish.py) checks it and takes snapshots. Run it again without `--preview` to render, mix and check the final file.

See the [editing playbook](AGENTS.md) for individual commands. Add your filming and editing preferences to [NOTES.md](NOTES.md) so your agent can reuse them on the next reel.

<p align="center"><a href="LICENSE">MIT</a> · <a href="https://omaribrahim.me/content">More tools by Omar Ibrahim</a></p>
