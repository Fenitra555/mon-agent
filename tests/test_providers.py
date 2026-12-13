import unittest
from unittest.mock import MagicMock, Mock

from core.provider_manager import ProviderManager


def provider(name, enabled=True):
    return {"name": name, "enabled": enabled, "preferred": ["m1", "m2"]}


class TestApiKeys(unittest.TestCase):

    def setUp(self):
        self.manager = ProviderManager()

    def test_no_key_gives_clear_error(self):
        self.manager.providers = [provider("Groq", enabled=False)]
        with self.assertRaisesRegex(RuntimeError, "Aucun fournisseur"):
            self.manager.complete([])

    def test_removed_and_new_providers(self):
        self.manager.providers = [
            provider("Groq", enabled=False), provider("Nouveau"),
        ]
        names = [p["name"] for p in self.manager.get_candidates()]
        self.assertEqual(names, ["Nouveau"])

    def test_invalid_key_skips_to_next_provider(self):
        error = RuntimeError("clé refusée")
        error.status_code = 401
        bad, good = Mock(), MagicMock()
        bad.chat.completions.create.side_effect = error
        self.manager.providers = [provider("Groq"), provider("Gemini")]
        self.manager.get_client = lambda p: bad if p["name"] == "Groq" else good

        result = self.manager.complete([])

        self.assertEqual(result["provider"], "Gemini")
        self.assertEqual(bad.chat.completions.create.call_count, 1)


if __name__ == "__main__":
    unittest.main()
