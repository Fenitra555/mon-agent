import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from tools.filesystem import write_file
from tools.policy import check_command


class TestBackup(unittest.TestCase):

    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        base = Path(temp.name).resolve()
        self.root, self.backups = base / "projet", base / "backups"
        self.root.mkdir()
        self.file = self.root / "a.txt"
        self.file.write_text("avant", encoding="utf-8")

        for target, value in (
            ("tools.policy.ROOT_DIR", self.root),
            ("tools.filesystem.ROOT_DIR", self.root),
            ("tools.filesystem.BACKUP_DIR", self.backups),
        ):
            patcher = patch(target, value)
            patcher.start()
            self.addCleanup(patcher.stop)

    def write(self, answer):
        with patch("builtins.input", return_value=answer):
            return write_file("a.txt", "après")

    def test_old_version_is_kept(self):
        self.write("o")
        copies = list(self.backups.rglob("a.txt"))
        self.assertEqual(len(copies), 1)
        self.assertEqual(copies[0].read_text(encoding="utf-8"), "avant")
        self.assertEqual(self.file.read_text(encoding="utf-8"), "après")

    def test_refusal_changes_nothing(self):
        self.write("n")
        self.assertEqual(self.file.read_text(encoding="utf-8"), "avant")
        self.assertFalse(self.backups.exists())

    def test_failed_backup_blocks_write(self):
        with patch("shutil.copy2", side_effect=OSError("disque plein")):
            self.assertIn("Erreur", self.write("o"))
        self.assertEqual(self.file.read_text(encoding="utf-8"), "avant")


class TestAgentTests(unittest.TestCase):

    command = ["python", "-m", "unittest"]

    def test_disabled_by_default(self):
        with patch.dict(os.environ, {"MONAGENT_ALLOW_TESTS": ""}):
            with self.assertRaises(PermissionError):
                check_command(self.command)

    def test_explicit_opt_in(self):
        with patch.dict(os.environ, {"MONAGENT_ALLOW_TESTS": "1"}):
            check_command(self.command)


if __name__ == "__main__":
    unittest.main()
