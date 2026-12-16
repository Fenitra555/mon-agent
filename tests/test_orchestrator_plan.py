import unittest
from unittest.mock import Mock, patch

from core.orchestrator import Orchestrator
from core.subtask import Plan, Subtask


def mock_response(content):
    return {
        "message": Mock(content=content, tool_calls=[]),
        "provider": "MockP",
        "model": "mock-m",
    }


class TestPlanAndExecute(unittest.TestCase):

    def test_executes_subtasks_in_order(self):
        provider = Mock()
        provider.complete.side_effect = [
            mock_response("r1"),
            mock_response("r2"),
        ]
        agent = Orchestrator(provider_manager=provider)
        plan = Plan(request="x", subtasks=[
            Subtask(id="t1", description="un", complexity=1),
            Subtask(id="t2", description="deux", complexity=2,
                    prerequisites=["t1"]),
        ])
        with patch("core.planner.build_plan", return_value=plan):
            result = agent.plan_and_execute("x")

        self.assertEqual(result["order"], ["t1", "t2"])
        self.assertEqual(result["results"][0]["state"], "executed")
        self.assertEqual(result["results"][1]["state"], "executed")
        self.assertIn("r1", result["results"][0]["result"])
        self.assertEqual(provider.complete.call_count, 2)

    def test_failed_subtask_recorded(self):
        provider = Mock()
        provider.complete.side_effect = RuntimeError("boom")
        agent = Orchestrator(provider_manager=provider)
        plan = Plan(request="x", subtasks=[
            Subtask(id="t1", description="a"),
        ])
        with patch("core.planner.build_plan", return_value=plan):
            result = agent.plan_and_execute("x")

        self.assertEqual(result["results"][0]["state"], "failed")
        self.assertIn("boom", result["results"][0]["error"])

    def test_history_isolated_between_subtasks(self):
        provider = Mock()
        provider.complete.side_effect = [
            mock_response("r1"),
            mock_response("r2"),
        ]
        agent = Orchestrator(provider_manager=provider)
        plan = Plan(request="x", subtasks=[
            Subtask(id="t1", description="alpha", complexity=1),
            Subtask(id="t2", description="beta", complexity=1),
        ])
        with patch("core.planner.build_plan", return_value=plan):
            agent.plan_and_execute("x")

        h1 = agent.history.get("t1")
        h2 = agent.history.get("t2")
        self.assertTrue(any(
            "alpha" in m["content"]
            for m in h1 if m["role"] == "user"
        ))
        self.assertTrue(any(
            "beta" in m["content"]
            for m in h2 if m["role"] == "user"
        ))
        self.assertFalse(any(
            "beta" in m["content"]
            for m in h1 if m["role"] == "user"
        ))

    def test_prereq_results_injected(self):
        provider = Mock()
        provider.complete.side_effect = [
            mock_response("r1"),
            mock_response("r2"),
        ]
        agent = Orchestrator(provider_manager=provider)
        plan = Plan(request="x", subtasks=[
            Subtask(id="t1", description="a", complexity=1),
            Subtask(id="t2", description="b", complexity=1,
                    prerequisites=["t1"]),
        ])
        with patch("core.planner.build_plan", return_value=plan):
            agent.plan_and_execute("x")

        # 2ème appel reçoit le résultat de t1 dans le user message
        second_call = provider.complete.call_args_list[1]
        messages = second_call.kwargs["messages"]
        user_msg = [m for m in messages if m["role"] == "user"][0]
        self.assertIn("r1", user_msg["content"])

    def test_invalid_plan_returns_error(self):
        provider = Mock()
        agent = Orchestrator(provider_manager=provider)
        # cycle : t1 -> t2 -> t1
        plan = Plan(request="x", subtasks=[
            Subtask(id="t1", description="a",
                    prerequisites=["t2"]),
            Subtask(id="t2", description="b",
                    prerequisites=["t1"]),
        ])
        with patch("core.planner.build_plan", return_value=plan):
            result = agent.plan_and_execute("x")
        self.assertIn("error", result)
        self.assertEqual(result["results"], [])


if __name__ == "__main__":
    unittest.main()
