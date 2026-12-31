import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from agent_undo.danger import RULE_TITLES, rule_title  # noqa: E402
from agent_undo.i18n import (  # noqa: E402
    LANGS, SUGGESTIONS, _UI, detect_lang, level_text, normalize_lang,
    suggestion_text, t,
)

ROOT = Path(__file__).resolve().parents[1]
README_FILES = {
    "zh-CN": "README.zh-CN.md", "en": "README.md", "ja": "README.ja.md",
    "ko": "README.ko.md", "es": "README.es.md", "fr": "README.fr.md",
    "de": "README.de.md", "pt": "README.pt.md", "ru": "README.ru.md",
    "ar": "README.ar.md",
}


class TestI18n(unittest.TestCase):
    def test_ten_languages(self):
        self.assertEqual(len(LANGS), 10)
        self.assertEqual(
            set(LANGS),
            {"zh-CN", "en", "ja", "ko", "es", "fr", "de", "pt", "ru", "ar"})

    def test_every_table_complete(self):
        for table in (_UI, SUGGESTIONS, RULE_TITLES):
            for key, values in table.items():
                self.assertEqual(len(values), 10, key)
                self.assertTrue(all(v.strip() for v in values), key)

    def test_every_rule_title_every_language(self):
        for rule_id in RULE_TITLES:
            for lang in LANGS:
                self.assertTrue(rule_title(rule_id, lang).strip())

    def test_aliases_and_detect(self):
        self.assertEqual(normalize_lang("zh"), "zh-CN")
        self.assertEqual(normalize_lang("zh_CN.UTF-8"), "zh-CN")
        self.assertEqual(normalize_lang("ja_JP.UTF-8"), "ja")
        self.assertEqual(normalize_lang("pt-BR"), "pt")
        self.assertEqual(normalize_lang("xx-YY"), "en")
        self.assertEqual(normalize_lang(None), "en")
        self.assertEqual(detect_lang({"LANG": "ko_KR.UTF-8"}), "ko")
        self.assertEqual(
            detect_lang({"AGENT_UNDO_LANG": "ar", "LANG": "en_US"}), "ar")
        self.assertEqual(detect_lang({}), "en")

    def test_localised_strings_differ_and_fallback(self):
        self.assertNotEqual(t("snapshot_created", "zh-CN", id="x",
                              target="y"),
                            t("snapshot_created", "en", id="x", target="y"))
        self.assertIn("快照", suggestion_text("snapshot_first", "zh-CN"))
        self.assertEqual(level_text("critical", "en"), "CRITICAL")
        # Unknown key falls back to the key itself, never crashes.
        self.assertEqual(t("no_such_key", "fr"), "no_such_key")

    def test_ten_readmes_exist_and_link_each_other(self):
        for filename in README_FILES.values():
            path = ROOT / filename
            self.assertTrue(path.is_file(), filename)
            text = path.read_text(encoding="utf-8")
            self.assertIn("agent-undo", text)
            self.assertIn("--lang", text)
            self.assertIn("https://afdian.com/a/musediary", text)
            for other in README_FILES.values():
                self.assertIn(other, text,
                              f"{filename} should link {other}")


if __name__ == "__main__":
    unittest.main()
