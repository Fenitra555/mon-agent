import tempfile
import unittest
from pathlib import Path

from core.skill_manager import SkillManager
from core.capability_router import CapabilityRouter


def create_skill(root, name, description, tags):
    directory = Path(root) / name
    directory.mkdir(parents=True)

    content = f"""---
name: {name}
description: {description}
version: 1.0.0
tags: {tags}
---

Instructions de test.
"""

    (directory / "SKILL.md").write_text(
        content,
        encoding="utf-8",
    )


class TestCapabilityRouter(unittest.TestCase):

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)

        create_skill(
            self.root,
            "python-developer",
            "Développement Python et programmation.",
            "python, fastapi, django",
        )

        create_skill(
            self.root,
            "web-developer",
            "Développement web et frontend.",
            "html, css, javascript, react",
        )

        create_skill(
            self.root,
            "security-engineering",
            "Audit securite et vulnerabilites.",
            "security, audit, cve, securite, vulnerabilites",
        )

        self.manager = SkillManager(self.root)
        self.router = CapabilityRouter(self.manager)

    def tearDown(self):
        self.temp.cleanup()

    def test_python_routing(self):
        result = self.router.route_many(
            "Développer une API Python avec FastAPI"
        )

        self.assertIn("python-developer", result["selected"])
        self.assertEqual(result["primary"], "python-developer")

    def test_web_routing(self):
        result = self.router.route_many(
            "Créer un site web avec React et JavaScript"
        )

        self.assertIn("web-developer", result["selected"])

    def test_security_routing(self):
        result = self.router.route_many(
            "Auditer la sécurité et rechercher des vulnérabilités"
        )

        self.assertIn("security-engineering", result["selected"])

    def test_unknown_capability(self):
        result = self.router.route_many(
            "Développer une application C++"
        )

        self.assertFalse(result["matched"])
        self.assertEqual(result["selected"], [])
        self.assertIsNone(result["primary"])

    def test_top_k_limit(self):
        result = self.router.route_many(
            "Python web React security audit",
            top_k=2,
        )

        self.assertLessEqual(len(result["selected"]), 2)

    def test_disabled_skill_is_not_selected(self):
        self.manager.disable_skill("python-developer")

        result = self.router.route_many(
            "Développer une API Python avec FastAPI"
        )

        self.assertNotIn("python-developer", result["selected"])

    def test_legacy_route_returns_single_primary(self):
        result = self.router.route(
            "Développer une API Python avec FastAPI"
        )

        self.assertIsInstance(result["selected"], str)
        self.assertEqual(result["selected"], "python-developer")

    def test_invalid_top_k(self):
        with self.assertRaises(ValueError):
            self.router.route_many("Python", top_k=0)

        with self.assertRaises(ValueError):
            self.router.route_many("Python", top_k=True)

    def test_load_for_route(self):
        result = self.router.route_many(
            "Développer une API Python avec FastAPI"
        )

        loaded = self.router.load_for_route(result)

        self.assertGreaterEqual(len(loaded), 1)
        self.assertEqual(loaded[0]["name"], "python-developer")
        self.assertIn("instructions", loaded[0])


if __name__ == "__main__":
    unittest.main()
