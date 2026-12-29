"""The checks that catch bad cuts, the loudness fix, and the command that runs them in order."""
import argparse
import importlib.util
import json
import pathlib
import re
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

ROOT = pathlib.Path(__file__).resolve().parent.parent


def ffmpeg(*args):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *map(str, args)], check=True)


def load_tool(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "tools" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def lufs(path):
    log = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-vn", "-af", "ebur128", "-f", "null", "-"],
                         capture_output=True, text=True, check=True).stderr
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", log)[-1])


def word(text, s, e, i=0):
    return {"i": i, "w": text, "s": s, "e": e, "shot": 0}


class TempDir(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = pathlib.Path(tmp.name)

    def run_tool(self, name, *args):
        return subprocess.run([sys.executable, str(ROOT / "tools" / f"{name}.py"), *map(str, args)],
                              capture_output=True, text=True)


class Gaps(TempDir):
    def check(self, loud, words, *flags):
        """A 4 s take that is only audible inside the `loud` windows."""
        on = "+".join(f"between(t,{a},{b})" for a, b in loud)
        ffmpeg("-f", "lavfi", "-i", "sine=d=4", "-af", f"volume='if({on},1,0)':eval=frame", self.dir / "take.wav")
        (self.dir / "words.json").write_text(json.dumps(words), encoding="utf-8")
        return self.run_tool("check_gaps", self.dir / "take.wav", self.dir / "words.json", *flags)

    def test_sound_between_two_words_is_flagged(self):
        words = [word("one", 0, 1), word("two", 3, 4, 1)]
        self.assertEqual(self.check([(0, 1), (3, 4)], words).returncode, 0)
        result = self.check([(0, 1), (1.5, 2.5), (3, 4)], words)
        self.assertEqual(result.returncode, 1)
        self.assertIn("after 'one' before 'two'", result.stdout)

    def test_fix_moves_a_squeezed_edge_to_the_end_of_its_sound(self):
        fixed = self.dir / "fixed.json"
        self.check([(0, 1), (3, 4)], [word("one", 0, 0.6), word("two", 3, 4, 1)], "--fix", fixed)
        self.assertAlmostEqual(json.loads(fixed.read_text(encoding="utf-8"))[0]["e"], 1.0, delta=0.05)

    def test_a_file_it_cannot_listen_to_is_not_reported_as_clean(self):
        (self.dir / "words.json").write_text("[]", encoding="utf-8")
        result = self.run_tool("check_gaps", self.dir / "missing.mp4", self.dir / "words.json")
        self.assertEqual(result.returncode, 2)
        self.assertNotIn("OK", result.stdout)


class Stutters(unittest.TestCase):
    def flags(self, shot, heard=()):
        return [msg for _, msg in load_tool("check_stutters").find_flags(shot, list(heard))]

    def test_a_half_word_the_transcript_dropped_is_flagged(self):
        shot = [word("and", 0, .2), word("I", .2, .3), word("can't", .5, .9)]
        heard = [(0, "and"), (.2, "i"), (.35, "d"), (.45, "i"), (.5, "can't")]
        self.assertEqual(self.flags(shot, heard), ["stray sound 'd-'"])

    def test_a_repeated_word_is_flagged(self):
        self.assertEqual(self.flags([word("the", 0, .2), word("model", .5, .9)],
                                    [(0, "the"), (.2, "the"), (.5, "model")]), ["'the' said twice"])

    def test_a_scrap_between_two_cuts_is_flagged(self):
        self.assertEqual(self.flags([word("and", 0, .1)]), ["'and' is stranded alone between two cuts"])

    def test_only_real_short_words_can_last_too_long(self):
        for text, length, flagged in (("the", .5, True), ("log,", .35, False), ("log,", .6, True),
                                      ("4,500", .93, False), ("5.6", .64, False), ("API", .44, False),
                                      ("CLI", .4, False), ("I", .5, True), ("agents", .9, False)):
            with self.subTest(word=text, length=length):
                self.assertEqual(bool(self.flags([word(text, 1, 1 + length)])), flagged)


class Mix(TempDir):
    def setUp(self):
        super().setUp()
        self.video = self.dir / "render.mp4"
        # bursts with pauses that get quieter: one-pass loudnorm lands well under the target on this
        ffmpeg("-f", "lavfi", "-i", "color=s=108x192:r=30:d=12", "-f", "lavfi", "-i",
               "anoisesrc=d=12:c=pink:a=0.2:seed=1", "-af", "volume='if(lt(mod(t,3),2),1-0.3*mod(t,3),0.02)*if(lt(t,4),1,0.15)':eval=frame",
               "-shortest", "-pix_fmt", "yuv420p", self.video)

    def level(self, *args):
        result = self.run_tool("mix", self.video, *args)
        self.assertEqual(result.returncode, 0, result.stderr)
        return lufs(self.dir / "final.mp4")

    def test_voice_only_lands_on_target(self):
        self.assertAlmostEqual(self.level("--voice-only", self.dir / "final.mp4"), -14, delta=0.35)

    def test_music_mix_lands_on_target(self):
        ffmpeg("-f", "lavfi", "-i", "sine=f=220:d=20", self.dir / "track.wav")
        self.assertAlmostEqual(self.level(self.dir / "track.wav", self.dir / "final.mp4"), -14, delta=0.35)

    def test_silence_is_refused(self):
        quiet = self.dir / "quiet.mp4"
        ffmpeg("-i", self.video, "-af", "volume=0", "-c:v", "copy", quiet)
        result = self.run_tool("mix", quiet, "--voice-only", self.dir / "final.mp4")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("no audible voice", result.stderr)


class Finish(TempDir):
    def setUp(self):
        super().setUp()
        self.tool = load_tool("finish")
        self.video = self.dir / "001-demo"
        (self.video / "work").mkdir(parents=True)
        for name in ("cut.mp4", "words.cut.json"):
            (self.video / "work" / name).touch()

    def run_finish(self, *argv, fail_at=None):
        ran = []

        def run(command, **_):
            ran.append(" ".join(command))
            return argparse.Namespace(returncode=int(bool(fail_at and fail_at in ran[-1])))

        with mock.patch.object(self.tool, "VIDEOS_DIR", self.dir), \
                mock.patch.object(self.tool, "probe_duration", return_value=90.0), \
                mock.patch.object(self.tool.subprocess, "run", run), \
                mock.patch.object(sys, "argv", ["finish.py", *argv]), mock.patch("builtins.print"):
            try:
                self.tool.main()
            except SystemExit as stop:
                return ran, stop.code
        return ran, 0

    def test_a_failed_check_stops_before_the_render(self):
        ran, code = self.run_finish("demo", fail_at="check_stutters")
        self.assertIn("Check the cut for stutters", code)
        self.assertEqual(len(ran), 3)

    def test_preview_stops_at_the_snapshots(self):
        ran, code = self.run_finish("001-demo", "--preview")
        self.assertEqual(code, 0)
        self.assertIn("snapshot", ran[-1])

    def test_a_full_run_ends_by_checking_the_final_file(self):
        ran, _ = self.run_finish("demo", "--reviewed", "14.85")
        self.assertIn("--reviewed=14.85", ran[2])
        self.assertIn("--voice-only", ran[-2])
        self.assertRegex(ran[-1], r"check_silence.*final\.mp4")

    def test_an_unknown_reel_is_refused(self):
        ran, code = self.run_finish("other")
        self.assertEqual(ran, [])
        self.assertIn("other", code)


if __name__ == "__main__":
    unittest.main()
