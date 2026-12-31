import json
import sys
import tempfile
import threading
import unittest
import unittest.mock
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from agent_undo import updates, webui
from agent_undo.app_html import UI

LANGS = ["zh-CN", "en", "ja", "ko", "es", "fr", "de", "pt", "ru", "ar"]


class TestPage(unittest.TestCase):
    def test_ten_langs_same_keys(self):
        self.assertEqual(sorted(UI), sorted(LANGS))
        base = set(UI["zh-CN"])
        for lang in LANGS:
            self.assertEqual(set(UI[lang]), base, lang)
            for key, text in UI[lang].items():
                self.assertTrue(text.strip(), f"{lang}:{key}")

    def test_clean_minimal_no_flashy(self):
        html = webui.render_html()
        for token in ("prefers-color-scheme", "#f5f5f7",
                      "confirm_restore_title", "/api/snapshot",
                      "/api/restore", "/api/delete", "/api/check",
                      "/api/check-update", "nav_protect", "dir = lang"):
            self.assertIn(token, html)
        for banned in ("backdrop-filter", "App Store", "苹果商店",
                       "Mac App"):
            self.assertNotIn(banned, html)

    def test_icon_embedded(self):
        self.assertIn("#F6B84C", webui.render_html())


class TestApi(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.project = Path(self.tmp.name) / "project"
        self.project.mkdir()
        (self.project / "a.txt").write_text("hello", encoding="utf-8")
        self.store = Path(self.tmp.name) / "store"

    def tearDown(self):
        self.tmp.cleanup()

    def test_state_detects_candidates_and_snapshots(self):
        webui.do_snapshot(str(self.project), "before", store=self.store)
        data = webui.state_payload("en", store=self.store,
                                   cwd=str(self.project))
        self.assertEqual(data["lang"], "en")
        self.assertIn(str(self.project.resolve()), data["candidates"])
        self.assertEqual(len(data["snapshots"]), 1)
        self.assertEqual(data["snapshots"][0]["file_count"], 1)

    def test_snapshot_diff_restore_delete_roundtrip(self):
        snap = webui.do_snapshot(str(self.project), store=self.store)
        (self.project / "a.txt").write_text("changed", encoding="utf-8")
        (self.project / "new.txt").write_text("new", encoding="utf-8")
        diff = webui.do_diff(snap["id"], store=self.store)
        self.assertEqual(diff["modified"], ["a.txt"])
        self.assertEqual(diff["added"], ["new.txt"])
        result = webui.do_restore(snap["id"], store=self.store)
        self.assertTrue(result["backup_id"])
        self.assertEqual((self.project / "a.txt").read_text(
            encoding="utf-8"), "hello")
        self.assertFalse((self.project / "new.txt").exists())
        self.assertEqual(webui.do_delete(snap["id"],
                                         store=self.store)["deleted"],
                         snap["id"])

    def test_bad_inputs_rejected(self):
        with self.assertRaises(ValueError):
            webui.do_snapshot("", store=self.store)
        with self.assertRaises(ValueError):
            webui.do_restore("../etc", store=self.store)
        with self.assertRaises(ValueError):
            webui.do_check("   ")

    def test_check_command_levels(self):
        self.assertIn(webui.do_check("rm -rf ~/x")["level"],
                      ("high", "critical"))
        self.assertEqual(webui.do_check("ls -la")["level"], "safe")

    def test_server_roundtrip(self):
        srv = webui.make_server(store=self.store)
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        try:
            base = f"http://127.0.0.1:{srv.server_address[1]}"
            with urllib.request.urlopen(base + "/", timeout=10) as r:
                self.assertEqual(r.status, 200)
                self.assertIn("Agent Undo", r.read().decode("utf-8"))
            with urllib.request.urlopen(base + "/api/state?lang=ja",
                                        timeout=10) as r:
                data = json.loads(r.read().decode("utf-8"))
            self.assertEqual(data["lang"], "ja")
            req = urllib.request.Request(
                base + "/api/check",
                data=json.dumps({"command": "git reset --hard",
                                 "lang": "zh-CN"}).encode("utf-8"),
                headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=10) as r:
                data = json.loads(r.read().decode("utf-8"))
            self.assertIn(data["level"], ("high", "critical"))
        finally:
            srv.shutdown()
            srv.server_close()


class TestUpdates(unittest.TestCase):
    def test_version_compare_and_pick_asset(self):
        self.assertTrue(updates.is_newer("v0.3.0", "0.2.0"))
        self.assertFalse(updates.is_newer("0.2.0", "0.2.0"))
        assets = [{"name": "agent-undo-windows.exe",
                   "browser_download_url": "https://x/win"},
                  {"name": "agent-undo-linux",
                   "browser_download_url": "https://x/lin"}]
        self.assertEqual(updates.pick_asset(assets, "Windows")["url"],
                         "https://x/win")
        self.assertEqual(updates.pick_asset(assets, "Linux")["url"],
                         "https://x/lin")

    def test_check_update_mocked_and_offline(self):
        payload = {"tag_name": "v9.9.9", "html_url": "https://x/r",
                   "assets": [{"name": "agent-undo-linux",
                               "browser_download_url": "https://x/lin"}]}
        with unittest.mock.patch.object(updates, "_fetch_json",
                                        return_value=payload):
            info = updates.check_software_update()
        self.assertTrue(info["update"])
        self.assertEqual(info["latest"], "9.9.9")
        with unittest.mock.patch.object(updates, "_fetch_json",
                                        side_effect=OSError("offline")):
            info = updates.check_software_update()
        self.assertFalse(info["update"])
        self.assertIn("offline", info["error"])


if __name__ == "__main__":
    unittest.main()
