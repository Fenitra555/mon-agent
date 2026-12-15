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
        from unittest.mock import patch
        with patch("tools.filesystem.MAX_BACKUPS_PER_PROJECT", 5):
            for i in range(5 + 3):
                self._write(f"v{i + 2}")
        project_dir = self.backups / self.root.name
        stamps = [p for p in project_dir.iterdir() if p.is_dir()]
        self.assertEqual(len(stamps), 5)

if __name__ == "__main__":
    unittest.main()
