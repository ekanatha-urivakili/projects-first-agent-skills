import contextlib
import io
import pathlib
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

SCRIPTS_DIR = pathlib.Path(__file__).resolve().parent.parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import make_gifs


class MakeGifsTests(unittest.TestCase):
    """ffmpeg is replaced, so these run where it is not installed."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.source = pathlib.Path(tmp.name) / "test-results"
        self.target = pathlib.Path(tmp.name) / "gifs"

    def add_video(self, name):
        video = self.source / name
        video.parent.mkdir(parents=True, exist_ok=True)
        video.write_bytes(b"video")

    def run_script(self, installed=True, result=None):
        result = result or subprocess.CompletedProcess([], 0, "", "")
        out, err = io.StringIO(), io.StringIO()
        which = "/bin/ffmpeg" if installed else None
        with mock.patch.object(make_gifs.shutil, "which", return_value=which), \
                mock.patch.object(make_gifs.subprocess, "run", side_effect=[result] * 9) as run, \
                contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = make_gifs.main(["--source", str(self.source), "--target", str(self.target)])
        return code, out.getvalue(), err.getvalue(), run

    def test_each_test_and_retry_gets_its_own_gif(self):
        self.add_video("pay-chromium/video.webm")
        self.add_video("pay-chromium-retry1/video.webm")
        code, out, _, run = self.run_script()
        self.assertEqual(code, 0)
        self.assertIn("pay-chromium-video.gif", out)
        self.assertIn("pay-chromium-retry1-video.gif", out)
        self.assertEqual(run.call_count, 2)

    def test_missing_ffmpeg_and_missing_videos_are_reported(self):
        code, _, err, run = self.run_script()
        self.assertEqual((code, run.call_count), (1, 0))
        self.assertIn("no videos", err)
        self.add_video("pay/video.webm")
        code, _, err, run = self.run_script(installed=False)
        self.assertEqual((code, run.call_count), (1, 0))
        self.assertIn("ffmpeg is not installed", err)

    def test_failed_conversion_is_not_reported_as_made(self):
        self.add_video("pay/video.webm")
        failed = subprocess.CompletedProcess([], 1, "", "bad file")
        code, out, err, _ = self.run_script(result=failed)
        self.assertEqual((code, out), (1, ""))
        self.assertIn("bad file", err)

    def test_failed_conversion_leaves_no_older_gif_behind(self):
        self.add_video("pay/video.webm")
        self.target.mkdir()
        (self.target / "pay-video.gif").write_bytes(b"older run")
        self.run_script(result=subprocess.CompletedProcess([], 1, "", "bad file"))
        self.assertEqual(list(self.target.iterdir()), [])

    def test_ffmpeg_restricts_protocol_and_resolves_paths(self):
        self.add_video("-dash/video.webm")
        code, _, _, run = self.run_script()
        self.assertEqual(code, 0)
        command = run.call_args.args[0]
        self.assertIn("-protocol_whitelist", command)
        idx = command.index("-protocol_whitelist")
        self.assertEqual(command[idx + 1], "file")
        input_path = command[command.index("-i") + 1]
        output_path = command[-1]
        self.assertTrue(pathlib.Path(input_path).is_absolute())
        self.assertTrue(pathlib.Path(output_path).is_absolute())


if __name__ == "__main__":
    unittest.main()
