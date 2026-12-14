import unittest
from unittest.mock import patch

from tools.console import confirm, read_request


class TestConsole(unittest.TestCase):

    def test_pasted_lines_make_one_request(self):
        with patch("builtins.input", side_effect=["a", "c", ""]), \
                patch("sys.stdin") as stdin, patch("select.select") as wait:
            stdin.isatty.return_value = True
            stdin.readline.return_value = "b\n"
            wait.side_effect = [([stdin], [], []), ([], [], [])]
            self.assertEqual(read_request("> "), "a\nb\nc")

    def test_only_o_confirms(self):
        for answer, expected in (("o", True), ("", False), ("oui", False)):
            with self.subTest(answer=answer), \
                    patch("builtins.input", return_value=answer):
                self.assertEqual(confirm("?"), expected)


if __name__ == "__main__":
    unittest.main()
