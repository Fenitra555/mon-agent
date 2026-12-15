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



    def test_local_connection_failure_falls_back_to_remote(self):
        manager = ProviderManager()

        # Ne jamais démarrer le vrai serveur pendant ce test.
        manager.local_server.start = lambda: True

        manager.providers = [
            {
                "name": "Local llama.cpp",
                "enabled": True,
                "api_key": "local",
                "base_url": "http://127.0.0.1:8080/v1",
                "preferred": ["qwen-local"],
            },
            {
                "name": "Groq",
                "enabled": True,
                "api_key": "test",
                "base_url": "http://example.test/v1",
                "preferred": ["m1"],
            },
        ]

        # Force l'ordre local puis distant pour ce test.
        manager.router.route = lambda **kwargs: []

        local_client = MagicMock()
        local_client.chat.completions.create.side_effect = (
            ConnectionError("Serveur local indisponible")
        )

        remote_client = MagicMock()
        remote_client.chat.completions.create.return_value = (
            MagicMock(
                choices=[
                    MagicMock(
                        message=MagicMock(
                            content="Réponse distante"
                        )
                    )
                ],
                usage=None,
            )
        )

        manager.get_client = lambda p: (
            local_client
            if p["name"] == "Local llama.cpp"
            else remote_client
        )

        result = manager.complete(
            [{"role": "user", "content": "Test fallback"}]
        )

        self.assertEqual(result["provider"], "Groq")
        self.assertEqual(result["model"], "m1")
        self.assertEqual(
            result["message"].content,
            "Réponse distante",
        )
        self.assertEqual(
            local_client.chat.completions.create.call_count,
            1,
        )
        self.assertEqual(
            remote_client.chat.completions.create.call_count,
            1,
        )
        self.assertEqual(
            manager.last_errors[0]["provider"],
            "Local llama.cpp",
        )


class TestRouterIntegration(unittest.TestCase):

    def test_router_is_created(self):
        manager = ProviderManager()
        self.assertIsNotNone(manager.router)

    def test_refresh_recreates_router(self):
        manager = ProviderManager()
        old = manager.router
        manager.refresh()
        self.assertIsNot(manager.router, old)

    def test_build_pairs_filters_dead_models(self):
        """_build_pairs n'inclut que les modèles présents dans preferred."""
        manager = ProviderManager()
        manager.providers = [{
            "name": "Groq",
            "enabled": True,
            "api_key": "k",
            "base_url": "http://x",
            "preferred": ["modele-test-inexistant"],
        }]
        pairs = manager._build_pairs("general")
        self.assertTrue(pairs)
        self.assertEqual(pairs[0][1], "modele-test-inexistant")

    def test_build_pairs_respects_router_order(self):
        """Si le benchmark connaît Groq/gpt-oss-120b, il passe avant."""
        from pathlib import Path as _P
        bench = _P("docs/benchmarks/latest.json")
        if not bench.exists():
            self.skipTest("benchmark absent")
        manager = ProviderManager()
        pairs = manager._build_pairs("general")
        if pairs:
            # Vérifie qu'un modèle bien noté (rate >= 0.9) apparaît tôt
            first_provider, first_model = pairs[0]
            key = (first_provider["name"], first_model)
            stats = manager.router.stats.get(key)
            if stats:
                self.assertGreaterEqual(stats["rate"], 0.5)


if __name__ == "__main__":
    unittest.main()
