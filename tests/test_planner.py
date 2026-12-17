import unittest
from unittest.mock import Mock

from core.planner import (
    build_plan,
    fallback_plan,
    parse_plan_json,
)


class TestParsePlanJson(unittest.TestCase):

    def test_valid_json(self):
        text = '[{"id":"t1","description":"a","complexity":2}]'
        result = parse_plan_json(text)
        self.assertIsNotNone(result)
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0].id, "t1")

    def test_markdown_wrapped(self):
        text = 'Voici le plan :\n```json\n[{"description":"a"}]\n```\nfin'
        result = parse_plan_json(text)
        self.assertIsNotNone(result)
        self.assertEqual(result[0].id, "t1")

    def test_dict_with_subtasks_key(self):
        text = '{"subtasks":[{"id":"x","description":"a"}]}'
        result = parse_plan_json(text)
        self.assertEqual(result[0].id, "x")

    def test_invalid_returns_none(self):
        self.assertIsNone(parse_plan_json("pas du json"))
        self.assertIsNone(parse_plan_json(""))

    def test_empty_description_filtered(self):
        text = '[{"id":"t1","description":""},{"id":"t2","description":"ok"}]'
        result = parse_plan_json(text)
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0].id, "t2")


class TestBuildPlan(unittest.TestCase):

    def test_fallback_on_error(self):
        provider = Mock()
        provider.complete.side_effect = RuntimeError("boom")
        orch = Mock(providers=provider)
        plan = build_plan(orch, "demande")
        self.assertEqual(len(plan.subtasks), 1)
        self.assertEqual(plan.subtasks[0].description, "demande")

    def test_fallback_on_invalid_json(self):
        provider = Mock()
        provider.complete.return_value = {
            "message": Mock(content="pas du json"),
            "provider": "P", "model": "m",
        }
        orch = Mock(providers=provider)
        plan = build_plan(orch, "demande")
        self.assertEqual(len(plan.subtasks), 1)

    def test_fallback_on_invalid_plan(self):
        provider = Mock()
        provider.complete.return_value = {
            "message": Mock(content='[{"id":"t1","description":"a","prerequisites":["missing"]}]'),
            "provider": "P", "model": "m",
        }
        orch = Mock(providers=provider)
        plan = build_plan(orch, "demande")
        self.assertEqual(len(plan.subtasks), 1)

    def test_valid_plan_kept(self):
        provider = Mock()
        provider.complete.return_value = {
            "message": Mock(content='[{"id":"t1","description":"a"},{"id":"t2","description":"b","prerequisites":["t1"]}]'),
            "provider": "P", "model": "m",
        }
        orch = Mock(providers=provider)
        plan = build_plan(orch, "demande")
        self.assertEqual(len(plan.subtasks), 2)

    def test_fallback_plan_helper(self):
        plan = fallback_plan("hello")
        self.assertEqual(len(plan.subtasks), 1)
        self.assertEqual(plan.subtasks[0].id, "t1")


if __name__ == "__main__":
    unittest.main()
