import unittest
from unittest.mock import MagicMock, Mock, patch

from core.provider_manager import ProviderManager


def make_provider(name, local=False):
    return {
        "name": name,
        "local": local,
        "enabled": True,
        "api_key": "local" if local else "test",
        "base_url": (
            "http://127.0.0.1:8080/v1"
            if local else "http://example.test/v1"
        ),
        "preferred": ["qwen-local"] if local else ["m1"],
    }


def successful_response(content="OK"):
    return MagicMock(
        choices=[
            MagicMock(
                message=MagicMock(content=content)
            )
        ],
        usage=None,
    )


class TestProviderLifecycle(unittest.TestCase):

    def setUp(self):
        self.manager = ProviderManager()

    def tearDown(self):
        self.manager.close()

    def test_remote_provider_does_not_start_local_server(self):
        self.manager.local_server.start = Mock()

        self.manager._prepare_provider(make_provider("Groq"))

        self.manager.local_server.start.assert_not_called()

    def test_local_provider_starts_local_server(self):
        self.manager.local_server.start = Mock()

        self.manager._prepare_provider(
            make_provider("Local llama.cpp", local=True)
        )

        self.manager.local_server.start.assert_called_once()

    def test_start_failure_falls_back_to_remote(self):
        local = make_provider("Local llama.cpp", local=True)
        remote = make_provider("Groq")

        self.manager.providers = [local, remote]
        self.manager.router.route = lambda **kwargs: []

        self.manager.local_server.start = Mock(
            side_effect=RuntimeError("Démarrage impossible")
        )

        remote_client = MagicMock()
        remote_client.chat.completions.create.return_value = (
            successful_response("Réponse distante")
        )

        self.manager.get_client = lambda provider: remote_client

        result = self.manager.complete([
            {"role": "user", "content": "Test"}
        ])

        self.assertEqual(result["provider"], "Groq")
        self.assertEqual(result["model"], "m1")
        self.assertEqual(
            result["message"].content,
            "Réponse distante",
        )
        remote_client.chat.completions.create.assert_called_once()

    def test_close_continues_after_client_close_failure(self):
        first_client = Mock()
        first_client.close.side_effect = RuntimeError("Erreur client")

        second_client = Mock()

        local_server = Mock()

        self.manager.clients = {
            "first": first_client,
            "second": second_client,
        }
        self.manager.local_server = local_server

        self.manager.close()

        first_client.close.assert_called_once()
        second_client.close.assert_called_once()
        local_server.close.assert_called_once()
        self.assertEqual(self.manager.clients, {})

    def test_refresh_continues_after_close_failures(self):
        client = Mock()
        client.close.side_effect = RuntimeError("Erreur client")

        old_server = Mock()
        old_server.close.side_effect = RuntimeError("Erreur serveur")

        new_server = Mock()
        new_router = Mock()

        self.manager.clients = {"client": client}
        self.manager.local_server = old_server

        with patch(
            "core.provider_manager.reload_env"
        ), patch(
            "core.provider_manager.get_provider_configs",
            return_value=[make_provider("Groq")],
        ), patch(
            "core.provider_manager.LocalServerManager",
            return_value=new_server,
        ), patch(
            "core.provider_manager.ModelRouter",
            return_value=new_router,
        ):
            self.manager.refresh()

        client.close.assert_called_once()
        old_server.close.assert_called_once()
        self.assertIs(self.manager.local_server, new_server)
        self.assertIs(self.manager.router, new_router)
        self.assertEqual(
            [p["name"] for p in self.manager.providers],
            ["Groq"],
        )
        self.assertEqual(self.manager.clients, {})

    def test_connection_test_continues_after_local_start_failure(self):
        local = make_provider("Local llama.cpp", local=True)
        remote = make_provider("Groq")

        self.manager.providers = [local, remote]

        self.manager.local_server.start = Mock(
            side_effect=RuntimeError("Démarrage impossible")
        )

        remote_client = MagicMock()
        remote_client.chat.completions.create.return_value = (
            successful_response()
        )

        self.manager.get_client = lambda provider: remote_client

        results = self.manager.test_connections()

        self.assertEqual(results[0]["provider"], "Local llama.cpp")
        self.assertEqual(results[0]["status"], "ERROR")

        self.assertEqual(results[1]["provider"], "Groq")
        self.assertEqual(results[1]["status"], "OK")

        remote_client.chat.completions.create.assert_called_once()


if __name__ == "__main__":
    unittest.main()
