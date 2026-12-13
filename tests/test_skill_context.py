import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock

from core.orchestrator import Orchestrator
from core.skill_context import load_skills


class TestOptionalSkills(unittest.TestCase):

    def test_add_break_remove(self):
        with tempfile.TemporaryDirectory() as root:
            self.assertEqual(load_skills("python", root), ([], ""))

            file = Path(root, "python", "SKILL.md")
            file.parent.mkdir()
            file.write_text("---\nname: python\ndescription: Aide Python\n"
                            "---\nTeste ton code.", encoding="utf-8")
            self.assertEqual(load_skills("code python", root)[0], ["python"])

            file.write_text("cassé", encoding="utf-8")
            self.assertEqual(load_skills("code python", root), ([], ""))

            file.unlink()
            self.assertEqual(load_skills("code python", root), ([], ""))

    def test_skill_not_stored_in_history(self):
        provider = Mock()
        provider.complete.return_value = {
            "message": Mock(content="OK", tool_calls=None),
            "provider": "p", "model": "m",
        }
        agent = Orchestrator(
            provider_manager=provider,
            skill_loader=lambda query: (["demo"], "CONSIGNE"),
        )

        result = agent.ask("Bonjour")

        sent = provider.complete.call_args.kwargs["messages"]
        self.assertIn("CONSIGNE", sent[0]["content"])
        self.assertNotIn("CONSIGNE", agent.messages[0]["content"])
        self.assertEqual(result["skills"], ["demo"])


if __name__ == "__main__":
    unittest.main()
