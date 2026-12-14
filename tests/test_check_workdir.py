# SPDX-License-Identifier: GPL-3.0-or-later
"""Regression tests for the workdir check."""

import importlib.util
import io
import json
import os
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock


REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPT = REPO_ROOT / "plugins" / "repo-ops" / "scripts" / "check-workdir.py"


def load_script():
    spec = importlib.util.spec_from_file_location("check_workdir", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class DocsDirectoryTest(unittest.TestCase):
    def setUp(self):
        self.module = load_script()
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.home = Path(self.tmp.name).resolve()
        for patcher in (
            mock.patch.object(Path, "home", return_value=self.home),
            mock.patch.object(Path, "cwd", return_value=self.home),
            mock.patch.dict(os.environ, {"CLAUDE_PLUGIN_DATA": str(self.home / "data")}),
            mock.patch("sys.argv", ["check-workdir.py"]),
            mock.patch("sys.stdin", io.StringIO('{"session_id": "s", "source": "startup"}')),
            mock.patch("sys.stdout", io.StringIO()),
        ):
            patcher.start()
            self.addCleanup(patcher.stop)

    def test_does_not_create_a_docs_directory(self):
        self.assertEqual(self.module.main(), 0)
        self.assertTrue((self.home / "tmp").is_dir())
        self.assertFalse((self.home / "docs").exists())



class LaunchMarkerTest(unittest.TestCase):
    def setUp(self):
        self.module = load_script()
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.home = Path(self.tmp.name).resolve() / "home"
        (self.home / "sub").mkdir(parents=True)
        self.data = Path(self.tmp.name).resolve() / "data"
        for patcher in (
            mock.patch.object(Path, "home", return_value=self.home),
            mock.patch.dict(os.environ, {"CLAUDE_PLUGIN_DATA": str(self.data)}),
            mock.patch("sys.stdout", io.StringIO()),
            mock.patch("sys.stderr", io.StringIO()),
        ):
            patcher.start()
            self.addCleanup(patcher.stop)

    def run_hook(self, cwd, payload, *args):
        with mock.patch.object(Path, "cwd", return_value=cwd), \
                mock.patch("sys.argv", ["check-workdir.py", *args]), \
                mock.patch("sys.stdin", io.StringIO(json.dumps(payload))):
            return self.module.main()

    def age_marker(self, session_id):
        marker = self.data / f"launch-cwd-{session_id}.txt"
        old = time.time() - 8 * 24 * 3600
        os.utime(marker, (old, old))

    def test_block_keeps_an_active_session_marker_from_expiring(self):
        self.run_hook(self.home, {"session_id": "s1", "source": "startup"})
        self.age_marker("s1")
        self.assertEqual(self.run_hook(self.home, {"session_id": "s1"}, "--block"), 0)
        self.run_hook(self.home, {"session_id": "s2", "source": "startup"})
        self.assertTrue((self.data / "launch-cwd-s1.txt").exists())

    def test_compaction_after_marker_expiry_does_not_block(self):
        self.run_hook(self.home, {"session_id": "s1", "source": "startup"})
        self.age_marker("s1")
        self.run_hook(self.home, {"session_id": "s2", "source": "startup"})
        sub = self.home / "sub"
        self.assertEqual(self.run_hook(sub, {"session_id": "s1", "source": "compact"}), 0)
        self.assertEqual(self.run_hook(sub, {"session_id": "s1"}, "--block"), 0)

    def test_non_startup_sources_record_no_marker(self):
        for source in ("compact", "resume", "clear"):
            self.run_hook(self.home / "sub", {"session_id": source, "source": source})
            self.assertFalse((self.data / f"launch-cwd-{source}.txt").exists())

    def test_startup_outside_home_still_blocks(self):
        sub = self.home / "sub"
        self.run_hook(sub, {"session_id": "s1", "source": "startup"})
        self.assertEqual(self.run_hook(self.home, {"session_id": "s1"}, "--block"), 2)


if __name__ == "__main__":
    unittest.main()
