import unittest

from core.subtask import Plan, Subtask, SubtaskState


class TestSubtask(unittest.TestCase):

    def test_roundtrip(self):
        s = Subtask(
            id="t1", description="analyse",
            prerequisites=["t0"], complexity=3,
            state=SubtaskState.PROPOSED,
        )
        d = s.to_dict()
        s2 = Subtask.from_dict(d)
        self.assertEqual(s2.id, "t1")
        self.assertEqual(s2.prerequisites, ["t0"])
        self.assertEqual(s2.complexity, 3)
        self.assertEqual(s2.state, SubtaskState.PROPOSED)

    def test_complexity_clamped(self):
        s = Subtask.from_dict({"id": "a", "description": "x",
                               "complexity": 99})
        self.assertEqual(s.complexity, 4)
        s = Subtask.from_dict({"id": "a", "description": "x",
                               "complexity": 0})
        self.assertEqual(s.complexity, 1)

    def test_invalid_state_falls_back(self):
        s = Subtask.from_dict({"id": "a", "description": "x",
                               "state": "oups"})
        self.assertEqual(s.state, SubtaskState.PROPOSED)


class TestPlan(unittest.TestCase):

    def _base(self):
        return Plan(request="x", subtasks=[
            Subtask(id="t1", description="un"),
            Subtask(id="t2", description="deux",
                    prerequisites=["t1"]),
        ])

    def test_validate_ok(self):
        self.assertEqual(self._base().validate(), [])

    def test_validate_duplicate_ids(self):
        p = Plan(request="x", subtasks=[
            Subtask(id="t1", description="a"),
            Subtask(id="t1", description="b"),
        ])
        self.assertTrue(any("dupliqué" in m
                            for m in p.validate()))

    def test_validate_unknown_prereq(self):
        p = Plan(request="x", subtasks=[
            Subtask(id="t1", description="a",
                    prerequisites=["tX"]),
        ])
        self.assertTrue(any("inconnu" in m
                            for m in p.validate()))

    def test_validate_cycle(self):
        p = Plan(request="x", subtasks=[
            Subtask(id="t1", description="a",
                    prerequisites=["t2"]),
            Subtask(id="t2", description="b",
                    prerequisites=["t1"]),
        ])
        self.assertTrue(any("cyclique" in m
                            for m in p.validate()))

    def test_topo_order_respects_prereqs(self):
        p = Plan(request="x", subtasks=[
            Subtask(id="t3", description="c",
                    prerequisites=["t2"]),
            Subtask(id="t2", description="b",
                    prerequisites=["t1"]),
            Subtask(id="t1", description="a"),
        ])
        order = [t.id for t in p.topo_order()]
        self.assertEqual(order, ["t1", "t2", "t3"])


if __name__ == "__main__":
    unittest.main()
