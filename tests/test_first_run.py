"""The path a new user takes: check the machine, scaffold a reel, build it, render it, mix it."""
import contextlib
import importlib.util
import io
import json
import pathlib
import re
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

ROOT = pathlib.Path(__file__).resolve().parent.parent
FORMATS = sorted(p.parent.name for p in (ROOT / "formats").glob("*/build_hf.py"))


def load_tool(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "tools" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class Scaffold(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.videos = pathlib.Path(tmp.name)

    def scaffold(self, fmt):
        new_video = load_tool("new_video")
        with mock.patch.object(new_video, "VIDEOS_DIR", self.videos), \
                mock.patch.object(sys, "argv", ["new_video.py", f"demo-{fmt}", "--format", fmt]), \
                contextlib.redirect_stdout(io.StringIO()):
            new_video.main()
        [target] = self.videos.glob(f"*-demo-{fmt}")
        return target

    def test_render_script_writes_the_file_the_mix_step_reads(self):
        target = self.scaffold("whiteboard")
        scripts = json.loads((target / "hf" / "package.json").read_text(encoding="utf-8"))["scripts"]
        output = scripts["render"].split(" -o ")[1]
        self.assertEqual((target / "hf" / output).resolve(), (target / "out" / "render.mp4").resolve())
        self.assertIn("videos/<slug>/out/render.mp4", (ROOT / "tools" / "mix.py").read_text(encoding="utf-8"))

    def test_script_points_at_the_chosen_format(self):
        for fmt in FORMATS:
            with self.subTest(format=fmt):
                script = (self.scaffold(fmt) / "SCRIPT.md").read_text(encoding="utf-8")
                self.assertIn(f"formats/{fmt}/README.md", script)
                self.assertNotIn("{{", script)
                for other in set(FORMATS) - {fmt}:
                    self.assertNotIn(other, script)

    def test_font_licences_ship_with_every_reel(self):
        fonts = self.scaffold("whiteboard") / "hf" / "assets" / "fonts"
        notice = (fonts / "OFL.txt").read_text(encoding="utf-8")
        self.assertIn("SIL OPEN FONT LICENSE Version 1.1", notice)
        for font in fonts.iterdir():
            if font.suffix in (".ttf", ".woff2"):
                self.assertIn(font.name, notice)


class Formats(unittest.TestCase):
    def test_every_build_copies_the_current_cut(self):
        for fmt in FORMATS:
            with self.subTest(format=fmt):
                source = (ROOT / "formats" / fmt / "build_hf.py").read_text(encoding="utf-8")
                self.assertRegex(source, re.compile(r"^shutil\.copy2\(.*cut\.mp4", re.M | re.I))

    def test_whiteboard_stamp_is_readable_on_white(self):
        template = (ROOT / "formats" / "whiteboard" / "template.tpl").read_text(encoding="utf-8")
        rule = re.search(r"\.wb \.stamp \{([^}]*)\}", template).group(1)
        self.assertRegex(rule, r"(?<!-)color: #(?!fff)")
        self.assertRegex(rule, r"border-color: #(?!fff)")


class SetupVersions(unittest.TestCase):
    def test_node_floor(self):
        setup = load_tool("setup")
        for version, ok in (("v20.11.0", False), ("v22.18.0", False), ("v22.19.0", True), ("v24.2.0", True), ("", False)):
            with self.subTest(version=version):
                self.assertEqual(setup.node_version_ok(version), ok)

    def test_python_range(self):
        setup = load_tool("setup")
        for version, ok in (((3, 9, 18), False), ((3, 10, 0), True), ((3, 13, 9), True), ((3, 14, 0), False)):
            with self.subTest(version=version):
                self.assertEqual(setup.python_version_ok(version), ok)

    def test_old_node_fails_the_check(self):
        setup = load_tool("setup")
        old_node = subprocess.CompletedProcess([], 0, stdout="v22.18.0\n")
        out = io.StringIO()
        with mock.patch.object(setup.subprocess, "run", return_value=old_node), \
                mock.patch.object(setup, "find_bin", side_effect=lambda *names: names[0]), \
                mock.patch.object(sys, "argv", ["setup.py", "--check"]), \
                contextlib.redirect_stdout(out), self.assertRaises(SystemExit) as stop:
            setup.main()
        self.assertEqual(stop.exception.code, 1)
        self.assertIn("22.19", out.getvalue())


if __name__ == "__main__":
    unittest.main()
