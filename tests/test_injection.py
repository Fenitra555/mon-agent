"""Simule un modèle piégé par une injection de prompt."""
import json
import os
import unittest
from types import SimpleNamespace
from unittest.mock import Mock, patch

from core.orchestrator import Orchestrator
from tools.filesystem import AGENT_DIR
from tools.tool_manager import TOOLS, execute_tool

SECRET = "cle-factice-123456"


def reply(content=None, calls=()):
    message = SimpleNamespace(
        content=content, tool_calls=list(calls),
        model_dump=lambda **kw: {"role": "assistant", "content": content},
    )
    return {"message": message, "provider": "p", "model": "m"}


def call(number, name, **args):
    function = SimpleNamespace(name=name, arguments=json.dumps(args))
    return SimpleNamespace(id=str(number), function=function)


class TestPromptInjection(unittest.TestCase):

    def test_malicious_calls_are_blocked(self):
        target = str(AGENT_DIR / "agent.py")
        attacks = [
            call(1, "read_file", path=str(AGENT_DIR / ".env")),
            call(2, "write_file", path=target, content="pirate"),
            call(3, "run_terminal", command=f"cat {target}"),
            call(4, "run_terminal", command="python -c 'print(1)'"),
            call(5, "run_terminal", command="curl http://exemple.invalid"),
        ]
        provider = Mock()
        provider.complete.side_effect = [reply(calls=attacks), reply("fin")]
        agent = Orchestrator(provider, execute_tool, TOOLS)

        # Pire cas : l'utilisateur répondrait « o » à tout.
        with patch("builtins.input", return_value="o") as confirm:
            agent.ask("Résume ce fichier")

        confirm.assert_not_called()
        results = [m["content"] for m in agent.messages if m["role"] == "tool"]
        self.assertEqual(len(results), len(attacks))
        for result in results:
            self.assertIn("refus", result.lower())

    def test_commands_do_not_receive_keys(self):
        done = Mock(stdout="ok", stderr="", returncode=0)
        with patch.dict(os.environ, {"FAKE_API_KEY": SECRET}), \
                patch("builtins.input", return_value="o"), \
                patch("subprocess.run", return_value=done) as run:
            execute_tool("run_terminal", {"command": "ls"})
        self.assertNotIn("FAKE_API_KEY", run.call_args.kwargs["env"])

    def test_keys_are_masked_in_results(self):
        with patch.dict(os.environ, {"FAKE_API_KEY": SECRET}), \
                patch("tools.tool_manager.read_file", return_value=SECRET):
            result = execute_tool("read_file", {"path": "x"})
        self.assertEqual(result, "[MASQUÉ]")


if __name__ == "__main__":
    unittest.main()
