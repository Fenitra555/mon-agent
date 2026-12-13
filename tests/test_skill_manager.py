import tempfile
import unittest
from pathlib import Path

from core.skill_manager import (
    SkillManager,
    SkillError,
    SkillNotFoundError,
    MAX_SKILL_SIZE,
)


def create_skill(root, name, content=None):
    directory = Path(root) / name
    directory.mkdir(parents=True, exist_ok=True)

    if content is None:
        content = f"""---
name: {name}
description: Skill de test.
version: 1.0.0
tags: test, python
---

Instructions de test.
"""

    (directory / "SKILL.md").write_text(
        content,
        encoding="utf-8",
    )
    return directory


class TestSkillManager(unittest.TestCase):

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)

    def tearDown(self):
        self.temp.cleanup()

    def test_discover_valid_skill(self):
        create_skill(self.root, "python-test")

        manager = SkillManager(self.root)

        catalog = manager.get_skill_catalog()

        self.assertEqual(len(catalog), 1)
        self.assertEqual(catalog[0]["name"], "python-test")

    def test_invalid_skill_is_ignored(self):
        create_skill(
            self.root,
            "invalid-skill",
            "---\nname: invalid-skill\n---\n",
        )

        manager = SkillManager(self.root)

        self.assertEqual(manager.get_skill_catalog(), [])
        self.assertIn("invalid-skill", manager.get_invalid_skills())

    def test_load_skill_instructions(self):
        create_skill(self.root, "python-test")

        manager = SkillManager(self.root)
        skill = manager.load_skill("python-test")

        self.assertEqual(skill["name"], "python-test")
        self.assertIn("Instructions de test", skill["instructions"])

    def test_disable_and_enable_skill(self):
        create_skill(self.root, "python-test")

        manager = SkillManager(self.root)

        self.assertTrue(manager.disable_skill("python-test"))
        self.assertFalse(manager.is_enabled("python-test"))

        with self.assertRaises(SkillError):
            manager.load_skill("python-test")

        self.assertTrue(manager.enable_skill("python-test"))
        self.assertTrue(manager.is_enabled("python-test"))

    def test_unknown_skill_raises_error(self):
        manager = SkillManager(self.root)

        with self.assertRaises(SkillNotFoundError):
            manager.load_skill("unknown")

    def test_invalid_skill_name_is_rejected(self):
        manager = SkillManager(self.root)

        with self.assertRaises(SkillError):
            manager._safe_skill_path("../outside")

    def test_oversized_skill_is_rejected(self):
        content = (
            "---\n"
            "name: large-skill\n"
            "description: Test.\n"
            "version: 1.0.0\n"
            "---\n"
            + ("A" * (MAX_SKILL_SIZE + 1))
        )

        create_skill(self.root, "large-skill", content)

        manager = SkillManager(self.root)

        self.assertIn("large-skill", manager.get_invalid_skills())

    def test_skill_name_must_match_directory(self):
        create_skill(
            self.root,
            "python-test",
            """---
name: another-name
description: Test.
version: 1.0.0
---

Instructions.
""",
        )

        manager = SkillManager(self.root)

        self.assertNotIn(
            "python-test",
            [skill["name"] for skill in manager.get_skill_catalog()],
        )


if __name__ == "__main__":
    unittest.main()
