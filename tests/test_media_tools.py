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


if __name__ == "__main__":
    unittest.main()
