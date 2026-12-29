"""Find stutters and half words that WhisperX tidied away ("and I d- I can't" is transcribed as "and I can't").

Decodes the cut letter by letter with no language model, so it writes what was really said, and prints
every shot as heard next to its transcript. Uses the model WhisperX already downloads to align English.
Exits 1 on a stray letter, a word said twice in a row, a short word that lasts far too long, or a scrap
of a word stranded between two cuts. Exits 2 when ffmpeg could not read the audio.

Listen to each flag. Fix real ones in words.json / keep.json and cut again; pass false alarms by their time:
  .venv/Scripts/python tools/check_stutters.py videos/<slug>/work/cut.mp4 videos/<slug>/work/words.cut.json
  .venv/Scripts/python tools/check_stutters.py <cut.mp4> <words.cut.json> --reviewed 14.85,22.33
"""
import argparse
import json
import pathlib
import re
import subprocess
import sys

SR = 16000
SHORT_MAX = 0.30   # s; a 1 to 3 letter word longer than this usually hides something
CLAUSE_MAX = 0.40  # s; speakers stretch the last word before a comma or full stop


def load_audio(media):
    import numpy as np
    proc = subprocess.run(["ffmpeg", "-v", "error", "-i", media, "-vn", "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"],
                          capture_output=True, check=False)
    if proc.returncode != 0 or not proc.stdout:
        print(f"Could not check the audio of {media}:\n{proc.stderr.decode(errors='replace').strip()}", file=sys.stderr)
        sys.exit(2)
    return np.frombuffer(proc.stdout, np.int16).astype(np.float32) / 32768


def make_listener(audio):
    """Return listen(start, end) -> [(time, letters)] for every word heard in that window."""
    import torch
    import torchaudio
    bundle = torchaudio.pipelines.WAV2VEC2_ASR_BASE_960H
    model, labels = bundle.get_model().eval(), bundle.get_labels()

    def listen(s, e):
        x = torch.tensor(audio[int(s * SR):int(e * SR)])[None]
        x = torch.nn.functional.pad((x - x.mean()) / (x.std() + 1e-7), (0, max(0, SR // 2 - x.shape[1])))
        with torch.inference_mode():
            ids = model(x)[0][0].argmax(-1).tolist()
        step, heard, prev, fresh = x.shape[1] / SR / len(ids), [], 0, True
        for i, c in enumerate(ids):
            if c != prev and c:
                if labels[c] == "|":
                    fresh = True
                else:
                    if fresh:
                        heard.append([s + i * step, ""])
                    heard[-1][1] += labels[c].lower()
                    fresh = False
            prev = c
        return heard

    return listen


def letters(text):
    return re.sub(r"[^a-z']", "", text.lower())


def too_long(word):
    """Numbers and initialisms ("4,500", "API") are short to write and slow to say, so they are never flagged."""
    core = re.sub(r"[^\w]", "", word["w"])
    if any(c.isdigit() for c in core) or (len(core) > 1 and core.isupper()) or len(letters(word["w"])) > 3:
        return False
    limit = CLAUSE_MAX if re.search(r"[.,!?;:]$", word["w"]) else SHORT_MAX
    return round(word["e"] - word["s"], 3) > limit


def find_flags(shot, heard):
    """[(time, message)] for one shot: its transcribed words and the (time, letters) actually heard."""
    said, flags = [letters(w["w"]) for w in shot], []
    if shot[-1]["e"] - shot[0]["s"] < SHORT_MAX:
        flags.append((shot[0]["s"], f"'{shot[0]['w']}' is stranded alone between two cuts"))
    for (_, before), (t, h) in zip(heard, heard[1:]):
        if before == h and len(h) > 1:
            flags.append((t, f"'{h}' said twice"))
    for t, h in heard:
        sounds_like_word = h in "rus" and {"are", "you", "it's"} & set(said)
        if len(h) == 1 and h not in "ai" and h not in said and not sounds_like_word:
            flags.append((t, f"stray sound '{h}-'"))
    flags += [(w["s"], f"'{w['w']}' lasts {w['e'] - w['s']:.2f}s") for w in shot if too_long(w)]
    return flags


def parse_times(text):
    return [float(t) for t in text.split(",") if t.strip()]


def main():
    ap = argparse.ArgumentParser(description="Find stutters and half words hidden by the transcript.")
    ap.add_argument("media")
    ap.add_argument("words", help="work/words.cut.json")
    ap.add_argument("--reviewed", type=parse_times, default=[], metavar="TIMES",
                    help="Comma-separated times of flags you listened to and found clean")
    args = ap.parse_args()

    shots = {}
    for w in json.loads(pathlib.Path(args.words).read_text(encoding="utf-8")):
        shots.setdefault(w["shot"], []).append(w)
    listen, flags = make_listener(load_audio(args.media)), []
    for shot in shots.values():
        s, e = max(0.0, shot[0]["s"] - 0.04), shot[-1]["e"] + 0.10
        heard = listen(s, e)
        print(f"{s:6.2f}-{e:6.2f}  heard: {' '.join(h for _, h in heard)}")
        print(f"{'':15}words: {' '.join(w['w'] for w in shot)}")
        flags += find_flags(shot, heard)

    left = [(t, msg) for t, msg in sorted(set(flags)) if not any(abs(t - r) < 0.02 for r in args.reviewed)]
    print()
    for t, msg in left:
        print(f"CHECK {t:.2f}s {msg}")
    if left:
        sys.exit(1)
    print("OK: no stutters left to check")


if __name__ == "__main__":
    main()
