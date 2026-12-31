import io
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from agent_undo.cli import main  # noqa: E402


def run(argv, stdin_text=None):
    out, err = io.StringIO(), io.StringIO()
    stdin = io.StringIO(stdin_text or "")
    stdin.isatty = lambda: False  # type: ignore[method-assign]
    with redirect_stdout(out), redirect_stderr(err), \
            mock.patch.object(sys, "stdin", stdin):
        code = main(argv)
    return code, out.getvalue(), err.getvalue()


class TestCliFlow(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name)
        self.project = root / "project"
        self.project.mkdir()
        (self.project / "app.py").write_text("v1\n", encoding="utf-8")
        self.store = str(root / "store")

    def tearDown(self):
        self.tmp.cleanup()

    def test_full_flow_snapshot_diff_check_restore(self):
        code, out, _ = run(["snapshot", str(self.project),
                            "--store", self.store, "--lang", "zh-CN",
                            "--label", "before-agent", "--json"])
        self.assertEqual(code, 0)
        snap_id = json.loads(out)["id"]

        (self.project / "app.py").write_text("broken\n", encoding="utf-8")
        (self.project / "extra.txt").write_text("x", encoding="utf-8")

        code, out, _ = run(["list", "--store", self.store])
        self.assertEqual(code, 0)
        self.assertIn(snap_id, out)

        code, out, _ = run(["diff", snap_id, "--store", self.store,
                            "--json"])
        self.assertEqual(code, 0)
        diff = json.loads(out)
        self.assertEqual(diff["modified"], ["app.py"])
        self.assertEqual(diff["added"], ["extra.txt"])

        # Dangerous command: blocked by exit code, nothing executed.
        code, out, _ = run(["check", "--lang", "zh-CN", "--",
                            "rm", "-rf", "/"])
        self.assertEqual(code, 2)
        self.assertIn("严重", out)
        code, out, _ = run(["check", "--", "ls", "-la"])
        self.assertEqual(code, 0)

        # Restore needs --yes non-interactively.
        code, _, err = run(["restore", snap_id, "--store", self.store])
        self.assertEqual(code, 64)
        self.assertIn("--yes", err)

        code, out, _ = run(["restore", snap_id, "--store", self.store,
                            "--yes", "--lang", "en"])
        self.assertEqual(code, 0)
        self.assertIn("auto-snapshotted", out)
        self.assertEqual((self.project / "app.py").read_text(
            encoding="utf-8"), "v1\n")
        self.assertFalse((self.project / "extra.txt").exists())

        code, _, _ = run(["prune", "--keep", "1", "--store", self.store])
        self.assertEqual(code, 0)
        code, out, _ = run(["list", "--store", self.store, "--json"])
        self.assertEqual(len(json.loads(out)["snapshots"]), 1)

    def test_check_stdin_and_fail_on(self):
        code, out, _ = run(["check", "--stdin", "--json"],
                           stdin_text="git reset --hard HEAD~1\n")
        self.assertEqual(code, 2)
        self.assertEqual(json.loads(out)["level"], "high")
        code, _, _ = run(["check", "--fail-on", "never", "--",
                          "rm", "-rf", "/"])
        self.assertEqual(code, 0)
        code, _, _ = run(["check", "--fail-on", "critical", "--",
                          "rm", "-rf", "node_modules"])
        self.assertEqual(code, 0)  # medium < critical threshold

    def test_rules_and_languages(self):
        for lang in ("zh-CN", "en", "ja", "ko", "es", "fr", "de", "pt",
                     "ru", "ar"):
            code, out, _ = run(["rules", "--lang", lang])
            self.assertEqual(code, 0, lang)
            self.assertIn("AU001", out)
        code, out, _ = run(["check", "--lang", "ja", "--json", "--",
                            "rm", "-rf", "/tmp/x"])
        self.assertEqual(code, 2)
        self.assertTrue(json.loads(out)["findings"][0]["title"])

    def test_usage_errors(self):
        self.assertEqual(run([])[0], 64)
        self.assertEqual(run(["check"])[0], 64)
        self.assertEqual(
            run(["snapshot", "/no/such/path/here",
                 "--store", self.store])[0], 64)
        self.assertEqual(
            run(["diff", "nope", "--store", self.store])[0], 64)


if __name__ == "__main__":
    unittest.main()
