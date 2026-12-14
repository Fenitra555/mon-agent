import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from tools.filesystem import (
    MAX_BACKUPS_PER_PROJECT,
    list_backups,
    restore_file,
    write_file,
)


class TestRotationAndRestore(unittest.TestCase):

    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        base = Path(temp.name).resolve()
        self.root = base / "projet"
        self.backups = base / "backups"
        self.root.mkdir()
        self.file = self.root / "a.txt"
        self.file.write_text("v1", encoding="utf-8")

        for target, value in (
            ("tools.policy.ROOT_DIR", self.root),
            ("tools.filesystem.ROOT_DIR", self.root),
            ("tools.filesystem.BACKUP_DIR", self.backups),
        ):
            patcher = patch(target, value)
            patcher.start()
            self.addCleanup(patcher.stop)

    def _write(self, content, answer="o"):
        with patch("builtins.input", return_value=answer):
            return write_file("a.txt", content)

    def test_rotation_keeps_last_n(self):
        for i in range(MAX_BACKUPS_PER_PROJECT + 3):
            self._write(f"v{i + 2}")
        project_dir = self.backups / self.root.name
        stamps = [p for p in project_dir.iterdir() if p.is_dir()]
        self.assertEqual(len(stamps), MAX_BACKUPS_PER_PROJECT)

    def test_list_backups(self):
        self._write("v2")
        self._write("v3")
        listing = list_backups("a.txt")
        self.assertEqual(len(listing.splitlines()), 2)

    def test_restore_latest(self):
        self._write("v2")  # sauvegarde v1
        self._write("v3")  # sauvegarde v2
        result = restore_file("a.txt")
        self.assertIn("Succès", result)
        self.assertEqual(self.file.read_text(encoding="utf-8"), "v2")

    def test_restore_refused(self):
        self._write("v2")
        self.file.write_text("v3", encoding="utf-8")
        with patch("builtins.input", return_value="n"):
            result = restore_file("a.txt")
        self.assertIn("refusée", result)
        self.assertEqual(self.file.read_text(encoding="utf-8"), "v3")

    def test_restore_unknown_stamp(self):
        self._write("v2")
        result = restore_file("a.txt", stamp="inconnu")
        self.assertIn("inconnue", result)


if __name__ == "__main__":
    unittest.main()
