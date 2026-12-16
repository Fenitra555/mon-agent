import unittest
from unittest.mock import MagicMock, patch

from core.provider_manager import ProviderManager
from tools.tool_manager import execute_tool


def manager_with(client):
    manager = ProviderManager()
    manager.providers = [
        {"name": "Groq", "enabled": True, "preferred": ["m1", "m2"]},
    ]
    manager.get_client = lambda provider: client
    return manager


class TestQuotaPause(unittest.TestCase):

    def test_rate_limited_model_is_paused(self):
        error = RuntimeError("quota")
        error.status_code = 429
        client = MagicMock()
        client.chat.completions.create.side_effect = [
            error, MagicMock(), MagicMock(),
        ]
        manager = manager_with(client)

        manager.complete([])
        manager.complete([])

        models = [
            call.kwargs["model"]
            for call in client.chat.completions.create.call_args_list
        ]
        self.assertEqual(models, ["m1", "m2", "m2"])

    def test_all_paused_still_tries(self):
        client = MagicMock()
        manager = manager_with(client)
        manager.cooldowns = {
            ("Groq", "m1"): float("inf"), ("Groq", "m2"): float("inf"),
        }
        self.assertEqual(manager.complete([])["model"], "m1")


class TestToolLog(unittest.TestCase):

    def test_read_is_logged_without_content(self):
        with patch("tools.tool_manager.read_file", return_value="SECRET"), \
                self.assertLogs("MonAgent.Actions", "INFO") as logs:
            execute_tool("read_file", {"path": "notes.txt"})
        output = "\n".join(logs.output)
        self.assertIn("notes.txt", output)
        self.assertNotIn("SECRET", output)


if __name__ == "__main__":
    unittest.main()
