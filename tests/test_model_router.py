import json
import tempfile
import unittest
from pathlib import Path

from core.model_router import ModelRouter


class TestModelRouter(unittest.TestCase):

    def _make_bench(self, results):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        p = Path(tmp.name) / "latest.json"
        p.write_text(
            json.dumps({"results": results}),
            encoding="utf-8",
        )
        return p

    def test_route_sorted_by_rate_then_latency(self):
        p = self._make_bench([
            {"provider": "P1", "model": "m1", "passed": True,
             "elapsed_ms": 1000, "level": 2},
            {"provider": "P1", "model": "m1", "passed": True,
             "elapsed_ms": 1000, "level": 2},
            {"provider": "P2", "model": "m2", "passed": True,
             "elapsed_ms": 500, "level": 2},
            {"provider": "P2", "model": "m2", "passed": True,
             "elapsed_ms": 500, "level": 2},
        ])
        router = ModelRouter(p)
        r = router.route(level=2)
        # mêmes pass rates (100%), m2 plus rapide -> premier
        self.assertEqual(r[0]["provider"], "P2")
        self.assertEqual(r[1]["provider"], "P1")

    def test_low_score_filtered_out(self):
        p = self._make_bench([
            {"provider": "P1", "model": "m1", "passed": True,
             "elapsed_ms": 1000, "level": 2},
            {"provider": "P1", "model": "m1", "passed": True,
             "elapsed_ms": 1000, "level": 2},
            {"provider": "P2", "model": "m2", "passed": False,
             "elapsed_ms": 100, "level": 2},
            {"provider": "P2", "model": "m2", "passed": True,
             "elapsed_ms": 100, "level": 2},
        ])
        router = ModelRouter(p)
        r = router.route(level=2)
        # m2 a 50% < seuil L2 (85%) -> exclu
        self.assertEqual([c["provider"] for c in r], ["P1"])

    def test_level_4_stricter(self):
        p = self._make_bench([
            {"provider": "P1", "model": "m1", "passed": True,
             "elapsed_ms": 1000, "level": 3},
            {"provider": "P1", "model": "m1", "passed": False,
             "elapsed_ms": 1000, "level": 3},
        ])
        router = ModelRouter(p)
        # L4 exige 100%, m1 a 50% -> filtré, fallback
        r = router.route(level=4)
        self.assertTrue(r)
        self.assertIn("fallback", r[0]["reason"])

    def test_too_slow_model_filtered_out(self):
        p = self._make_bench([
            {"provider": "Lent", "model": "m1", "passed": True,
             "elapsed_ms": 9000, "level": 2},
            {"provider": "Vif", "model": "m2", "passed": True,
             "elapsed_ms": 900, "level": 2},
        ])
        router = ModelRouter(p)
        # Niveau 2 : 8000 ms au plus ; niveau 3 : 15000 ms.
        self.assertEqual(
            [c["provider"] for c in router.route(level=2)], ["Vif"])
        self.assertIn(
            "Lent", [c["provider"] for c in router.route(level=3)])

    def test_exclude(self):
        p = self._make_bench([
            {"provider": "P1", "model": "m1", "passed": True,
             "elapsed_ms": 1000, "level": 2},
        ])
        router = ModelRouter(p)
        r = router.route(level=2, exclude=[("P1", "m1")])
        self.assertTrue(r)
        self.assertNotEqual(r[0]["provider"], "P1")

    def test_fallback_when_no_benchmark(self):
        router = ModelRouter("/tmp/does-not-exist.json")
        r = router.route(level=2)
        self.assertGreater(len(r), 0)
        self.assertIn("fallback", r[0]["reason"])

    def test_explain(self):
        p = self._make_bench([
            {"provider": "P1", "model": "m1", "passed": True,
             "elapsed_ms": 1000, "level": 2},
        ])
        router = ModelRouter(p)
        text = router.explain(level=2)
        self.assertIn("Niveau 2", text)
        self.assertIn("P1", text)


if __name__ == "__main__":
    unittest.main()
