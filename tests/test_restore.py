import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from tools.filesystem import restore_file, write_file

# Fins de ligne Windows : la restauration doit les conserver.
ORIGINAL = b"ligne 1\r\nligne 2\r\n"


class TestRestore(unittest.TestCase):

    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        base = Path(temp.name).resolve()
        root = base / "projet"
        root.mkdir()
        self.file = root / "a.txt"
        self.file.write_bytes(b"ancien")

        for target, value in (
            ("tools.policy.ROOT_DIR", root),
            ("tools.filesystem.ROOT_DIR", root),
            ("tools.filesystem.BACKUP_DIR", base / "backups"),
        ):
            patcher = patch(target, value)
            patcher.start()
            self.addCleanup(patcher.stop)

        # Une sauvegarde contenant exactement ORIGINAL.
        self.file.write_bytes(ORIGINAL)
        with patch("builtins.input", return_value="o"):
            write_file("a.txt", "nouveau")

    def restore(self, answer):
        with patch("builtins.input", return_value=answer):
            return restore_file("a.txt")

    def test_restore_is_byte_exact(self):
        self.assertIn("Succès", self.restore("o"))
        self.assertEqual(self.file.read_bytes(), ORIGINAL)

    def test_refused_restore_changes_nothing(self):
        self.restore("n")
        self.assertEqual(self.file.read_bytes(), b"nouveau")


if __name__ == "__main__":
    unittest.main()
