import json
import unittest
from types import SimpleNamespace
from unittest.mock import Mock

from core.orchestrator import Orchestrator, detect_task
from config import MAX_TOOL_CALLS, MAX_TOOL_ROUNDS


def make_message(content=None, tool_calls=None):
    return SimpleNamespace(
        content=content,
        tool_calls=tool_calls or [],
        model_dump=lambda exclude_none=True: {
            "role": "assistant",
            "content": content,
            "tool_calls": [
                {
                    "id": call.id,
                    "type": "function",
                    "function": {
                        "name": call.function.name,
                        "arguments": call.function.arguments,
                    },
                }
                for call in (tool_calls or [])
            ],
        },
    )


def make_tool_call(name, arguments, call_id="call_1"):
    return SimpleNamespace(
        id=call_id,
        function=SimpleNamespace(
            name=name,
            arguments=arguments,
        ),
    )


class TestOrchestrator(unittest.TestCase):

    def setUp(self):
        self.provider = Mock()
        self.provider.complete.return_value = {
            "message": make_message("Réponse de test"),
            "provider": "test-provider",
            "model": "test-model",
        }

        self.orchestrator = Orchestrator(
            provider_manager=self.provider,
        )

    def test_simple_response(self):
        result = self.orchestrator.ask("Bonjour")

        self.assertEqual(result["content"], "Réponse de test")
        self.assertEqual(result["provider"], "test-provider")
        self.assertEqual(result["model"], "test-model")
        self.assertEqual(result["tool_calls"], 0)

    def test_empty_input(self):
        result = self.orchestrator.ask("   ")

        self.assertIn("content", result)
        self.provider.complete.assert_not_called()

    def test_task_detection(self):
        self.assertEqual(
            detect_task("Écris un programme Python"),
            "coding",
        )

        self.assertEqual(
            detect_task("Explique brièvement cette notion"),
            "fast",
        )

        self.assertEqual(
            detect_task("Compare ces deux architectures"),
            "reasoning",
        )

        self.assertEqual(
            detect_task("Bonjour"),
            "general",
        )


    def test_task_detection_word_boundaries_and_plurals(self):
        self.assertEqual(
            detect_task("Explique rapidement ceci"),
            "fast",
        )
        self.assertEqual(
            detect_task("Compare ces architectures"),
            "reasoning",
        )

    def test_invalid_task_falls_back_to_general(self):
        result = self.orchestrator.ask(
            "Bonjour",
            task="invalid-task",
        )

        self.assertEqual(result["task"], "general")

    def test_tool_execution(self):
        tool_executor = Mock(return_value="Résultat outil")

        self.orchestrator.set_tools(
            tools=[{"type": "function"}],
            executor=tool_executor,
        )

        call = make_tool_call(
            "read_file",
            json.dumps({"path": "README.md"}),
        )

        self.provider.complete.side_effect = [
            {
                "message": make_message(tool_calls=[call]),
                "provider": "test-provider",
                "model": "test-model",
            },
            {
                "message": make_message("Terminé"),
                "provider": "test-provider",
                "model": "test-model",
            },
        ]

        result = self.orchestrator.ask("Lis le fichier")

        tool_executor.assert_called_once_with(
            "read_file",
            {"path": "README.md"},
        )

        self.assertEqual(result["content"], "Terminé")
        self.assertEqual(result["tool_calls"], 1)

        tool_messages = [
            message
            for message in self.orchestrator.messages
            if message["role"] == "tool"
        ]

        self.assertEqual(len(tool_messages), 1)
        self.assertEqual(tool_messages[0]["tool_call_id"], "call_1")

    def test_invalid_tool_json(self):
        self.orchestrator.tool_executor = Mock()

        result = self.orchestrator._execute_tool(
            "read_file",
            "{invalid-json}",
        )

        self.assertIn("JSON invalides", result)

    def test_non_dictionary_tool_arguments(self):
        self.orchestrator.tool_executor = Mock()

        result = self.orchestrator._execute_tool(
            "read_file",
            '["value"]',
        )

        self.assertIn("arguments d'outil invalides", result)

    def test_tool_without_executor(self):
        result = self.orchestrator._execute_tool(
            "read_file",
            "{}",
        )

        self.assertIn("aucun exécuteur", result)

    def test_tool_executor_exception(self):
        executor = Mock(side_effect=ValueError("Erreur test"))

        self.orchestrator.set_tools(
            tools=[],
            executor=executor,
        )

        result = self.orchestrator._execute_tool(
            "read_file",
            "{}",
        )

        self.assertIn("ValueError", result)

    def test_reset_history(self):
        self.orchestrator.ask("Bonjour")
        self.orchestrator.reset()

        self.assertEqual(len(self.orchestrator.messages), 1)
        self.assertEqual(
            self.orchestrator.messages[0]["role"],
            "system",
        )

    def test_history_copy(self):
        history = self.orchestrator.get_history()

        history.append({"role": "user", "content": "Externe"})

        self.assertEqual(len(self.orchestrator.messages), 1)

    def test_provider_error_rolls_back_history(self):
        self.provider.complete.side_effect = RuntimeError(
            "Erreur fournisseur"
        )

        initial_length = len(self.orchestrator.messages)

        with self.assertRaises(RuntimeError):
            self.orchestrator.ask("Demande de test")

        self.assertEqual(
            len(self.orchestrator.messages),
            initial_length,
        )

    def test_tool_round_limit(self):
        self.orchestrator.set_tools(
            tools=[{"type": "function"}],
            executor=Mock(return_value="OK"),
        )

        call = make_tool_call("test_tool", "{}")

        response = {
            "message": make_message(tool_calls=[call]),
            "provider": "test-provider",
            "model": "test-model",
        }

        self.provider.complete.return_value = response

        result = self.orchestrator.ask("Répète cette opération")

        self.assertIn("limite", result["content"].lower())
        self.assertLessEqual(
            result["tool_calls"],
            MAX_TOOL_ROUNDS,
        )


    def test_multiple_tool_calls_per_round(self):
        executor = Mock(return_value="OK")

        self.orchestrator.set_tools(
            tools=[{"type": "function"}],
            executor=executor,
        )

        calls = [
            make_tool_call("tool_a", "{}", "call_a"),
            make_tool_call("tool_b", "{}", "call_b"),
            make_tool_call("tool_c", "{}", "call_c"),
        ]

        self.provider.complete.return_value = {
            "message": make_message(tool_calls=calls),
            "provider": "test-provider",
            "model": "test-model",
        }

        result = self.orchestrator.ask("Exécute plusieurs outils")

        self.assertEqual(result["tool_calls"], MAX_TOOL_CALLS)
        self.assertEqual(executor.call_count, MAX_TOOL_CALLS)

        # Chaque appel demandé a bien une réponse.
        messages = self.orchestrator.messages
        asked = sum(len(m.get("tool_calls", [])) for m in messages)
        answered = sum(m["role"] == "tool" for m in messages)
        self.assertEqual(asked, answered)


    def test_history_limit(self):
        from config import MAX_HISTORY_MESSAGES

        for index in range(MAX_HISTORY_MESSAGES + 5):
            self.orchestrator.ask(f"Message de test {index}")

        self.assertLessEqual(
            len(self.orchestrator.messages),
            MAX_HISTORY_MESSAGES,
            "L'historique dépasse sa limite configurée.",
        )

        self.assertEqual(
            self.orchestrator.messages[0]["role"],
            "system",
            "Le message système doit être conservé.",
        )


if __name__ == "__main__":
    unittest.main()
