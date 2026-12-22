"""The media tools on real files: cutting a take, auditing it for dead air, fetching wall clips."""
import contextlib
import importlib.util
import io
import json
import pathlib
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

ROOT = pathlib.Path(__file__).resolve().parent.parent
WORDS = [{"i": i, "w": f"w{i}", "s": i + 0.1, "e": i + 0.9} for i in range(4)]


def ffmpeg(*args):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *map(str, args)], check=True)


def load_tool(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "tools" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class MediaTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        shared = tempfile.TemporaryDirectory()
        cls.addClassCleanup(shared.cleanup)
        cls.take = pathlib.Path(shared.name) / "take.mp4"
        ffmpeg("-f", "lavfi", "-i", "color=c=gray:s=108x192:r=30:d=4", "-f", "lavfi", "-i", "sine=d=4",
               "-shortest", "-pix_fmt", "yuv420p", cls.take)

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = pathlib.Path(tmp.name)

    def run_tool(self, name, *args):
        return subprocess.run([sys.executable, str(ROOT / "tools" / f"{name}.py"), *map(str, args)],
                              capture_output=True, text=True)


class CheckSilence(MediaTest):
    def test_a_file_it_cannot_listen_to_is_not_reported_as_clean(self):
        silent_video = self.dir / "video-only.mp4"
        ffmpeg("-i", self.take, "-an", "-c:v", "copy", silent_video)
        garbage = self.dir / "garbage.mp4"
        garbage.write_bytes(b"not a video")
        for path in (silent_video, garbage, self.dir / "missing.mp4"):
            with self.subTest(path=path.name):
                result = self.run_tool("check_silence", path)
                self.assertEqual(result.returncode, 2, result.stdout)
                self.assertNotIn("OK", result.stdout)
                self.assertIn(path.name, result.stderr)

    def test_clean_audio_passes_and_dead_air_fails(self):
        self.assertEqual(self.run_tool("check_silence", self.take).returncode, 0)
        gap = self.dir / "gap.mp4"
        ffmpeg("-i", self.take, "-af", "volume=enable='between(t,1,2)':volume=0", "-c:v", "copy", gap)
        self.assertEqual(self.run_tool("check_silence", gap).returncode, 1)


class Cut(MediaTest):
    def cut(self, keep, words=WORDS):
        (self.dir / "words.json").write_text(json.dumps(words), encoding="utf-8")
        (self.dir / "keep.json").write_text(json.dumps(keep), encoding="utf-8")
        return self.run_tool("cut", self.take, self.dir / "words.json", self.dir / "keep.json",
                             self.dir / "cut.mp4")

    def test_ranges_can_be_reordered(self):
        result = self.cut([[2, 3], [0, 1]])
        self.assertEqual(result.returncode, 0, result.stderr)
        words = json.loads((self.dir / "words.cut.json").read_text(encoding="utf-8"))
        self.assertEqual([w["w"] for w in words], ["w2", "w3", "w0", "w1"])
        times = [t for w in words for t in (w["s"], w["e"])]
        self.assertEqual(times, sorted(times))
        self.assertGreaterEqual(times[0], 0)

    def test_close_ranges_in_order_never_replay_the_last_tail(self):
        words = [{"i": 0, "w": "a", "s": 0.1, "e": 1.0}, {"i": 1, "w": "b", "s": 1.02, "e": 2.0}]
        result = self.cut([[0, 0], [1, 1]], words)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("2 shots, 2.0s", result.stdout)

    def test_bad_ranges_are_refused_before_anything_is_written(self):
        for keep in ([], 5, {"a": 1}, [[0, 9]], [[-1, 2]], [[2, 1]], [[0]], [[0, "1"]]):
            with self.subTest(keep=keep):
                result = self.cut(keep)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("keep.json", result.stderr)
                self.assertNotIn("Traceback", result.stderr)
                self.assertFalse((self.dir / "cut.mp4").exists())

    def test_a_last_word_that_runs_past_the_take_ends_with_the_cut(self):
        result = self.cut([[0, 0]], [{"i": 0, "w": "late", "s": 3.0, "e": 4.5}])
        self.assertEqual(result.returncode, 0, result.stderr)
        [word] = json.loads((self.dir / "words.cut.json").read_text(encoding="utf-8"))
        self.assertLessEqual(word["e"], 1.05)

    def test_words_past_the_end_of_the_take_are_refused(self):
        result = self.cut([[0, 0]], [{"i": 0, "w": "late", "s": 9.0, "e": 9.5}])
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("ends before", result.stderr)
        self.assertFalse((self.dir / "words.cut.json").exists())


class FetchClips(MediaTest):
    def fetch(self, *flags, clips=("good", "bad")):
        tool = load_tool("fetch_clips")

        def download(url, out_dir, stem, write_info=False):
            if url.endswith("bad"):
                raise RuntimeError("private reel")
            path = out_dir / f"{stem}.mp4"
            path.write_bytes(b"raw")
            return path, {}

        def tile(src, dst, **_):
            dst.write_bytes(b"tile")

        argv = ["fetch_clips.py", "-o", str(self.dir), *flags,
                *(f"https://x.test/reel/{clip}" for clip in clips)]
        with mock.patch.object(tool, "download_one", download), mock.patch.object(tool, "make_wall_tile", tile), \
                mock.patch.object(sys, "argv", argv), contextlib.redirect_stdout(io.StringIO()), \
                self.assertRaisesRegex(RuntimeError, "private reel"):
            tool.main()

    def test_a_failed_clip_keeps_finished_tiles_usable_and_removes_raw_downloads(self):
        self.fetch("--wall-grid")
        [entry] = json.loads((self.dir / "manifest.json").read_text(encoding="utf-8"))
        self.assertTrue((self.dir / entry["tile"]).exists())
        self.assertFalse((self.dir / "_raw").exists())

    def test_a_run_with_no_finished_tiles_leaves_the_last_manifest_alone(self):
        (self.dir / "manifest.json").write_text("[1]", encoding="utf-8")
        self.fetch("--wall-grid", clips=("bad",))
        self.assertEqual((self.dir / "manifest.json").read_text(encoding="utf-8"), "[1]")

    def test_a_failed_clip_never_removes_downloads_you_asked_to_keep(self):
        self.fetch("--wall-grid", "--keep-raw")
        self.assertTrue((self.dir / "_raw" / "good.mp4").exists())

    def test_a_failed_plain_download_keeps_the_earlier_files(self):
        self.fetch()
        self.assertTrue((self.dir / "good.mp4").exists())

    def test_url_files_saved_by_notepad_load(self):
        urls = self.dir / "urls.txt"
        urls.write_text("https://x.test/reel/one\n", encoding="utf-8-sig")
        self.assertEqual(load_tool("fetch_clips").load_urls([], urls), ["https://x.test/reel/one"])


if __name__ == "__main__":
    unittest.main()
