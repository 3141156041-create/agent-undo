import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from agent_undo.core import (  # noqa: E402
    create_snapshot, delete_snapshot, diff_snapshot, list_snapshots,
    prune, restore_snapshot,
)


class SnapshotCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name)
        self.project = root / "project"
        (self.project / "src").mkdir(parents=True)
        (self.project / "README.md").write_text("hello\n", encoding="utf-8")
        (self.project / "src" / "main.py").write_text("print(1)\n",
                                                      encoding="utf-8")
        self.store = root / "store"

    def tearDown(self):
        self.tmp.cleanup()


class TestRoundTrip(SnapshotCase):
    def test_snapshot_modify_delete_add_restore(self):
        snap = create_snapshot(self.project, store=self.store,
                               label="before-agent")
        self.assertEqual(len(snap.files), 2)
        self.assertTrue(all(f.sha256 for f in snap.files))
        # Agent goes wrong: edits one file, deletes one, adds junk.
        (self.project / "README.md").write_text("oops\n", encoding="utf-8")
        (self.project / "src" / "main.py").unlink()
        (self.project / "junk.txt").write_text("junk", encoding="utf-8")

        diff = diff_snapshot(snap.id, store=self.store)
        self.assertEqual(diff.modified, ["README.md"])
        self.assertEqual(diff.deleted, ["src/main.py"])
        self.assertEqual(diff.added, ["junk.txt"])
        self.assertFalse(diff.clean)

        result = restore_snapshot(snap.id, store=self.store)
        self.assertEqual(result["restored"], 2)
        self.assertEqual(result["removed_added"], 1)
        self.assertEqual(
            (self.project / "README.md").read_text(encoding="utf-8"),
            "hello\n")
        self.assertTrue((self.project / "src" / "main.py").is_file())
        self.assertFalse((self.project / "junk.txt").exists())
        self.assertTrue(diff_snapshot(snap.id, store=self.store).clean)

    def test_restore_auto_backups_current_state(self):
        snap = create_snapshot(self.project, store=self.store)
        (self.project / "README.md").write_text("newer work\n",
                                                encoding="utf-8")
        result = restore_snapshot(snap.id, store=self.store)
        self.assertIsNotNone(result["backup_id"])
        # The backup itself can be restored: wrong restore is undoable.
        restore_snapshot(result["backup_id"], store=self.store)
        self.assertEqual(
            (self.project / "README.md").read_text(encoding="utf-8"),
            "newer work\n")

    def test_restore_no_backup(self):
        snap = create_snapshot(self.project, store=self.store)
        result = restore_snapshot(snap.id, store=self.store,
                                  make_backup=False)
        self.assertIsNone(result["backup_id"])
        self.assertEqual(len(list_snapshots(self.store)), 1)

    def test_single_file_snapshot_and_restore(self):
        config = self.project / "README.md"
        snap = create_snapshot(config, store=self.store)
        self.assertTrue(snap.is_file)
        config.write_text("broken", encoding="utf-8")
        restore_snapshot(snap.id, store=self.store)
        self.assertEqual(config.read_text(encoding="utf-8"), "hello\n")

    def test_empty_directory(self):
        empty = Path(self.tmp.name) / "empty"
        empty.mkdir()
        snap = create_snapshot(empty, store=self.store)
        self.assertEqual(snap.files, [])
        (empty / "added.txt").write_text("x", encoding="utf-8")
        restore_snapshot(snap.id, store=self.store)
        self.assertFalse((empty / "added.txt").exists())

    def test_incremental_reuse(self):
        create_snapshot(self.project, store=self.store)
        (self.project / "README.md").write_text("hello v2\n",
                                                encoding="utf-8")
        second = create_snapshot(self.project, store=self.store)
        # src/main.py unchanged -> reused; README.md changed -> copied.
        self.assertEqual(second.reused, 1)

    def test_list_filter_delete_prune_keep(self):
        ids = [create_snapshot(self.project, store=self.store).id
               for _ in range(4)]
        self.assertEqual(len(list_snapshots(self.store)), 4)
        self.assertEqual(
            len(list_snapshots(self.store, target=self.project)), 4)
        self.assertEqual(
            list_snapshots(self.store, target=Path(self.tmp.name)), [])
        deleted = prune(store=self.store, keep=2, target=self.project)
        self.assertEqual(sorted(deleted), sorted(ids[:2]))
        self.assertEqual([s.id for s in list_snapshots(self.store)],
                         ids[2:])
        delete_snapshot(ids[3], store=self.store)
        self.assertEqual(len(list_snapshots(self.store)), 1)

    def test_keep_on_create(self):
        for _ in range(3):
            create_snapshot(self.project, store=self.store, keep=2)
        self.assertEqual(len(list_snapshots(self.store)), 2)

    def test_missing_path_and_snapshot(self):
        with self.assertRaises(FileNotFoundError):
            create_snapshot(Path(self.tmp.name) / "nope", store=self.store)
        with self.assertRaises(FileNotFoundError):
            diff_snapshot("20990101-000000-abcdef", store=self.store)

    def test_refuses_root_and_home(self):
        with self.assertRaises(ValueError):
            create_snapshot(Path("/"), store=self.store)
        with self.assertRaises(ValueError):
            create_snapshot(Path.home(), store=self.store)


class TestIgnoreRules(SnapshotCase):
    def test_ignored_dirs_and_files(self):
        for name in (".git", "node_modules", "__pycache__", ".venv"):
            folder = self.project / name
            folder.mkdir()
            (folder / "big.bin").write_text("x" * 100, encoding="utf-8")
        (self.project / "mod.pyc").write_bytes(b"\x00")
        (self.project / ".DS_Store").write_bytes(b"\x00")
        snap = create_snapshot(self.project, store=self.store)
        rels = {f.rel for f in snap.files}
        self.assertEqual(rels, {"README.md", "src/main.py"})

    def test_ignored_dirs_untouched_by_restore(self):
        git = self.project / ".git"
        git.mkdir()
        (git / "HEAD").write_text("ref: a", encoding="utf-8")
        snap = create_snapshot(self.project, store=self.store)
        (git / "HEAD").write_text("ref: b", encoding="utf-8")
        restore_snapshot(snap.id, store=self.store)
        self.assertEqual((git / "HEAD").read_text(encoding="utf-8"),
                         "ref: b")

    def test_large_file_skipped_and_recorded(self):
        (self.project / "huge.bin").write_bytes(b"x" * 2048)
        snap = create_snapshot(self.project, store=self.store,
                               max_file_size=1024)
        self.assertNotIn("huge.bin", {f.rel for f in snap.files})
        skipped = {s["rel"]: s for s in snap.skipped}
        self.assertEqual(skipped["huge.bin"]["reason"], "too_large")
        self.assertEqual(skipped["huge.bin"]["size"], 2048)

    def test_symlink_not_followed(self):
        outside = Path(self.tmp.name) / "outside.txt"
        outside.write_text("secret-ish", encoding="utf-8")
        try:
            (self.project / "link.txt").symlink_to(outside)
        except OSError:
            self.skipTest("symlinks unavailable")
        snap = create_snapshot(self.project, store=self.store)
        self.assertNotIn("link.txt", {f.rel for f in snap.files})
        self.assertIn("link.txt", {s["rel"] for s in snap.skipped})


if __name__ == "__main__":
    unittest.main()
