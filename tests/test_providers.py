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



class TestEnvReloadAndFallback(unittest.TestCase):

    def test_reload_env_removes_deleted_key(self):
        import os
        import tempfile
        from pathlib import Path
        from unittest.mock import patch
        from config import reload_env, get_provider_configs

        with tempfile.TemporaryDirectory() as tmp:
            env = Path(tmp) / ".env"
            env.write_text("GROQ_API_KEY=abc12345\n", encoding="utf-8")
            with patch("config.ENV_PATH", env):
                reload_env()
                groq = [
                    p for p in get_provider_configs()
                    if p["name"] == "Groq"
                ][0]
                self.assertTrue(groq["enabled"])

                env.write_text("GEMINI_API_KEY=xyz98765\n", encoding="utf-8")
                reload_env()
                groq = [
                    p for p in get_provider_configs()
                    if p["name"] == "Groq"
                ][0]
                self.assertFalse(groq["enabled"])

    def test_404_skips_to_next_model(self):
        error = RuntimeError("modèle retiré")
        error.status_code = 404
        client = MagicMock()
        client.chat.completions.create.side_effect = [
            error,
            MagicMock(choices=[MagicMock(message="ok")], usage=None),
        ]
        manager = ProviderManager()
        manager.providers = [
            {
                "name": "Groq",
                "enabled": True,
                "api_key": "k",
                "base_url": "http://x",
                "preferred": ["m1", "m2"],
            }
        ]
        manager.get_client = lambda p: client

        result = manager.complete([])

        self.assertEqual(result["model"], "m2")
        self.assertEqual(client.chat.completions.create.call_count, 2)


if __name__ == "__main__":
    unittest.main()
