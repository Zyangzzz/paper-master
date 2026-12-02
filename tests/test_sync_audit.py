"""Behavior checks for read-only Zotero collection auditing."""

import importlib.util
import sqlite3
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / "skills/paper-master/scripts/sync_audit.py"
spec = importlib.util.spec_from_file_location("sync_audit", SCRIPT)
sync_audit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sync_audit)


class AuditTest(unittest.TestCase):
    def test_frontmatter_keeps_apostrophes(self):
        self.assertEqual(
            sync_audit.field('zotero_collection: "Researcher\'s Work"', "zotero_collection"),
            "Researcher's Work",
        )

    def test_collection_names_are_safe_across_platforms(self):
        self.assertEqual(sync_audit.safe_name("MoE/LB"), "MoE／LB")
        self.assertEqual(sync_audit.safe_name("CON"), "＿CON")
        self.assertEqual(sync_audit.safe_name("..."), "＿")

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)
        self.vault = self.base / "Vault"
        self.root = self.vault / "Zotero"
        self.root.mkdir(parents=True)
        self.db_path = self.base / "zotero.sqlite"
        with sqlite3.connect(self.db_path) as db:
            db.executescript("""
                CREATE TABLE collections (collectionID INTEGER, collectionName TEXT, parentCollectionID INTEGER);
                CREATE TABLE items (itemID INTEGER, key TEXT);
                CREATE TABLE collectionItems (itemID INTEGER, collectionID INTEGER);
                INSERT INTO collections VALUES (1, 'Systems', NULL), (2, 'MoE/LB', 1);
                INSERT INTO items VALUES (10, 'ABC123');
                INSERT INTO collectionItems VALUES (10, 2);
            """)

    def note(self, folder="Systems/MoE／LB", collection_id="2", all_ids="2"):
        path = self.root / folder / "Paper.md"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            '---\n'
            'zotero_key: "ABC123"\n'
            f'zotero_collection: "{folder}"\n'
            f'zotero_collection_id: "{collection_id}"\n'
            f'zotero_collection_ids: "{all_ids}"\n'
            '---\n# Paper\n',
            encoding="utf-8",
        )
        return path

    def test_unchanged_note_has_no_changes_and_no_writes(self):
        note = self.note()
        before = (self.db_path.read_bytes(), note.read_bytes())
        result = sync_audit.audit(self.vault, self.db_path)
        self.assertEqual(result, {"checked_notes": 1, "changes": []})
        self.assertEqual(before, (self.db_path.read_bytes(), note.read_bytes()))

    def test_collection_rename_reports_move_without_moving(self):
        note = self.note()
        with sqlite3.connect(self.db_path) as db:
            db.execute("UPDATE collections SET collectionName = 'Load Balancing' WHERE collectionID = 2")
        result = sync_audit.audit(self.vault, self.db_path)
        change = result["changes"][0]
        self.assertEqual(change["type"], "change")
        self.assertEqual(change["primary_path"], "Systems/Load Balancing")
        self.assertIn("move", change["reasons"])
        self.assertTrue(note.exists())
        self.assertFalse(Path(change["target"]).exists())

    def test_cross_library_duplicate_key_is_ambiguous(self):
        self.note()
        with sqlite3.connect(self.db_path) as db:
            db.execute("INSERT INTO items VALUES (11, 'ABC123')")
        result = sync_audit.audit(self.vault, self.db_path)
        self.assertEqual(result["changes"][0]["type"], "ambiguous_key")


if __name__ == "__main__":
    unittest.main()
