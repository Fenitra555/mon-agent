import unittest
from unittest.mock import patch

from tools.filesystem import resolve_safe_path
from tools.terminal import run_terminal


class TestToolSecurity(unittest.TestCase):

    def test_dangerous_commands_refused(self):
        commands = [
            "python -c 'print(1)'", "python agent.py", "grep -r KEY .",
            "grep -nR KEY .", "find . -exec cat {} +", "find . -delete",
            "cat .env", "cat /etc/passwd", "cat ../x", "./ls",
            "git diff --no-index a b", "git config -l", "cat .git/config",
        ]
        with patch("builtins.input") as confirm:
            for command in commands:
                with self.subTest(command=command):
                    self.assertIn("refusée", run_terminal(command))
            confirm.assert_not_called()

    def test_safe_command_asks_confirmation(self):
        with patch("builtins.input", return_value="n") as confirm:
            run_terminal("ls -la")
            confirm.assert_called_once()

    def test_protected_paths(self):
        for path in (".env", ".git/hooks/pre-commit", "a.key", "../x"):
            with self.subTest(path=path):
                with self.assertRaises(PermissionError):
                    resolve_safe_path(path)



    def test_large_output_is_bounded(self):
        import tempfile
        from pathlib import Path

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            big = root / "big.txt"
            big.write_text("A" * 200, encoding="utf-8")
            with patch("tools.policy.ROOT_DIR", root), \
                 patch("tools.terminal.ROOT_DIR", root), \
                 patch("tools.terminal.MAX_OUTPUT_BYTES", 100), \
                 patch("tools.terminal.MAX_OUTPUT_CHARS", 50), \
                 patch("builtins.input", return_value="o"):
                result = run_terminal("cat big.txt")

        self.assertIn("tronquée", result)
        self.assertIn("affichage limité", result)

if __name__ == "__main__":
    unittest.main()
