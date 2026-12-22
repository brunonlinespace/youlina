"""Offline regression of 0.3.4. Run from an extracted Felina host with this engine installed."""
import os
import sys
import json
import tempfile
import unittest
import subprocess
from pathlib import Path
from threading import Event
from unittest.mock import patch
from textwrap import dedent

from felina_fetcher.core.paths import worker_command
from felina_fetcher.engines.youlina.product import PRODUCT
from felina_fetcher.engines.youlina import video_downloader as dl
from felina_fetcher.engines.youlina import runtime_support as rt

URL = "https://youtu.be/dQw4w9WgXcQ"


class WorkerTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.fixture = self.root / "fixture"
        self.fixture.mkdir()
        package = self.fixture / "yt_dlp"
        package.mkdir()
        (package / "globals.py").write_text("class plugin_dirs:\n    value = []\n")
        (package / "utils.py").write_text("class DownloadError(Exception): pass\nclass DownloadCancelled(Exception): pass\n")
        (package / "__init__.py").write_text(dedent("""
            import os
            from pathlib import Path
            from .utils import DownloadError
            class YoutubeDL:
                def __init__(self, options):
                    self.options = options
                def __enter__(self): return self
                def __exit__(self, *args): return False
                def extract_info(self, url, download=True):
                    assert url == "https://youtu.be/dQw4w9WgXcQ", url
                    assert download and self.options["noplaylist"]
                    assert self.options["remote_components"] == []
                    assert self.options["usenetrc"] is False
                    assert "cookiesfrombrowser" not in self.options
                    self.options["logger"].info("offline fixture extraction reached")
                    if os.environ.get("FIXTURE_FAILURE"):
                        raise DownloadError("offline fixture rejected request")
                    folder = Path(self.options["paths"]["home"])
                    f = folder / "fixture [dQw4w9WgXcQ].mp4"
                    f.write_bytes(b"fixture media")
                    for hook in self.options["progress_hooks"]:
                        hook({"status": "downloading", "filename": str(f), "downloaded_bytes": 4, "total_bytes": 8})
                    return {"title": "fixture", "id": "dQw4w9WgXcQ"}
            """))
        # The actual child has this isolated, offline fixture backend on its import path.
        self.env = patch.dict(os.environ, {"PYTHONPATH": str(self.fixture), "PATH": "", "PYTHONDONTWRITEBYTECODE": "1"})
        self.env.start()
        self.addCleanup(self.env.stop)
        self.prefix = worker_command(PRODUCT, "--youlina-worker")

    def run_job(self, **kw):
        return dl.download_youtube_video_isolated(URL, self.root / "job", _worker_command_prefix=self.prefix, **kw)

    def test_original_regression_reproduced(self):
        with self.assertRaisesRegex(dl.VideoDownloadError, "exited unexpectedly \\(code 2\\)"):
            dl.download_youtube_video_isolated(URL, self.root / "job", _worker_command=self.prefix)

    def test_actual_worker_result_and_events(self):
        logs, events = [], []
        result = self.run_job(format_choice="auto", quality="best", subtitles=True,
                              on_log=logs.append, on_progress=events.append)
        self.assertEqual(result.title, "fixture")
        self.assertEqual(result.downloaded_files, 1)
        self.assertEqual(result.format_choice, "auto")
        self.assertTrue(result.subtitles_requested)
        self.assertTrue(any("offline fixture extraction reached" in log for log in logs), logs)
        self.assertEqual(events[0]["percent"], 50.0)
        self.assertTrue(Path(result.files[0]).is_file())
        self.assertFalse(result.stopped)

    def test_real_child_failure_propagates(self):
        with patch.dict(os.environ, {"FIXTURE_FAILURE": "1"}):
            with self.assertRaisesRegex(dl.VideoDownloadError, "offline fixture rejected request"):
                self.run_job()
        self.assertEqual(list((self.root / "job").iterdir()), [])

    def test_changed_manifest_rejected_with_diagnostics(self):
        self.prefix[4] = "0" * 64
        with self.assertRaisesRegex(dl.VideoDownloadError, "Engine command unavailable or ambiguous"):
            self.run_job()

    def test_pre_cancelled_job(self):
        stop = Event(); stop.set()
        self.assertTrue(self.run_job(stop_event=stop).stopped)

    def test_actual_sleep_smoke(self):
        cmd = worker_command(PRODUCT, "--youlina-stop-smoke-test")
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_frozen_prefix_shape(self):
        with patch.object(sys, "frozen", True, create=True), patch.object(sys, "executable", "/fake/Felina"):
            self.assertEqual(worker_command(PRODUCT, "--youlina-worker"),
                             ["/fake/Felina", "--engine-command", "youlina", PRODUCT.fingerprint, "--youlina-worker"])


class RuntimeTests(unittest.TestCase):
    def test_required_and_optional(self):
        missing = rt.RuntimeReport(dl.VideoCapabilities(False, False))
        self.assertEqual(len(missing.blocking), 1)
        self.assertEqual(len(missing.warnings), 4)
        incomplete = rt.RuntimeReport(dl.VideoCapabilities(True, False))
        self.assertFalse(incomplete.blocking)
        self.assertIn("available with limitations", incomplete.describe())

    def test_ejs_only(self):
        r = rt.RuntimeReport(dl.VideoCapabilities(True, False, "/ffmpeg", "deno", "/deno", "deno 2.9.5"), "/ffprobe")
        with patch.object(sys, "frozen", False, create=True), patch.object(rt.os, "name", "posix"):
            commands = rt.installation_commands(r)
            self.assertIn("yt-dlp-ejs==0.8.0", commands)
            self.assertNotIn("yt-dlp[default]", commands)
            self.assertNotIn("winget", commands)
            self.assertIn("Fedora", rt.installation_help(r))

    def test_frozen_no_pip(self):
        r = rt.RuntimeReport(dl.VideoCapabilities(False, False))
        with patch.object(sys, "frozen", True, create=True):
            self.assertNotIn("-m pip", rt.installation_commands(r))
            self.assertIn("rebuild", rt.installation_help(r))

    def test_all_ready(self):
        r = rt.RuntimeReport(dl.VideoCapabilities(True, True, "/ffmpeg", "deno", "/deno", "deno 2.9.5"), "/ffprobe")
        self.assertEqual(rt.installation_commands(r), "")
        self.assertIn("No installation required", rt.installation_help(r))

    def test_failure_guidance(self):
        self.assertIn("worker launch or execution failure", rt.failure_guidance("The isolated downloader exited unexpectedly (code 2)."))
        self.assertIn("YouTube refused", rt.failure_guidance("Sign in to confirm you're not a bot"))
        self.assertIn("Video / Auto / Best", rt.failure_guidance("Requested format is not available"))
        self.assertEqual(rt.failure_guidance("Unclassified error"), "")


if __name__ == "__main__":
    unittest.main(verbosity=2)
