"""Model Router : choix explicable du modèle selon le niveau et les mesures."""
import json
import logging
from pathlib import Path
from typing import Any

logger = logging.getLogger("MonAgent.ModelRouter")

BENCHMARK_PATH = (
    Path(__file__).resolve().parent.parent
    / "docs" / "benchmarks" / "latest.json"
)

LEVEL_RULES = {
    1: {"min_pass_rate": 0.7, "max_latency_ms": 5000,
        "description": "Tâches simples, rapidité prioritaire"},
    2: {"min_pass_rate": 0.85, "max_latency_ms": 8000,
        "description": "Développement courant"},
    3: {"min_pass_rate": 0.9, "max_latency_ms": 15000,
        "description": "Raisonnement avancé"},
    4: {"min_pass_rate": 1.0, "max_latency_ms": 30000,
        "description": "Expertise et revue"},
}

DEFAULT_ROUTING = [
    ("Groq", "openai/gpt-oss-120b"),
    ("OpenRouter", "nvidia/nemotron-3.5-super-vl:free"),
    ("NVIDIA", "nvidia/nemotron-3.5-super-vl-120b-a12b"),
    ("Cohere", "command-a-03-2025"),
    ("Gemini", "gemini-3.5-flash-lite"),
    ("Cloudflare Workers AI", "@cf/meta/llama-3.3-70b-instruct-fp8-fast"),
    ("Groq", "openai/gpt-oss-20b"),
]


class ModelRouter:
    """Choisit un ordre de modèles selon le niveau et les mesures."""

    def __init__(self, benchmark_path=None):
        self.benchmark_path = (
            Path(benchmark_path) if benchmark_path else BENCHMARK_PATH
        )
        self.stats = self._load_stats()

    def _load_stats(self):
        if not self.benchmark_path.exists():
            logger.warning(
                "Benchmark introuvable : %s", self.benchmark_path
            )
            return {}
        try:
            data = json.loads(
                self.benchmark_path.read_text(encoding="utf-8")
            )
        except (OSError, json.JSONDecodeError) as e:
            logger.warning("Benchmark illisible : %s", e)
            return {}

        agg: dict[tuple[str, str], dict[str, Any]] = {}
        for res in data.get("results", []):
            key = (res["provider"], res["model"])
            entry = agg.setdefault(key, {
                "pass": 0, "total": 0, "ms_sum": 0, "levels": {},
            })
            entry["total"] += 1
            entry["ms_sum"] += res.get("elapsed_ms", 0)
            if res.get("passed"):
                entry["pass"] += 1
            lv = res.get("level", 0)
            entry["levels"].setdefault(lv, [0, 0])
            entry["levels"][lv][1] += 1
            if res.get("passed"):
                entry["levels"][lv][0] += 1
        for stats in agg.values():
            total = stats["total"]
            stats["rate"] = stats["pass"] / total if total else 0.0
            stats["avg_ms"] = stats["ms_sum"] // total if total else 0
        return agg

    def route(self, level=2, exclude=()):
        """Retourne une liste ordonnée de candidats explicables."""
        rule = LEVEL_RULES.get(level, LEVEL_RULES[2])
        exclude_set = set(exclude)
        candidates = []

        for (prov, model), st in self.stats.items():
            if (prov, model) in exclude_set:
                continue
            if st["total"] == 0 or st["rate"] < rule["min_pass_rate"]:
                continue
            if st["avg_ms"] > rule["max_latency_ms"]:
                continue

            lv_data = st["levels"].get(level)
            if lv_data and lv_data[1] > 0:
                lv_rate = lv_data[0] / lv_data[1]
                if lv_rate < rule["min_pass_rate"]:
                    continue

            candidates.append({
                "provider": prov,
                "model": model,
                "pass_rate": st["rate"],
                "avg_ms": st["avg_ms"],
                "reason": (
                    f"pass={st['pass']}/{st['total']} "
                    f"avg={st['avg_ms']}ms"
                ),
            })

        candidates.sort(
            key=lambda c: (-c["pass_rate"], c["avg_ms"])
        )

        if not candidates:
            return [
                {
                    "provider": p, "model": m,
                    "pass_rate": None, "avg_ms": None,
                    "reason": "fallback (aucune mesure admissible)",
                }
                for p, m in DEFAULT_ROUTING
                if (p, m) not in exclude_set
            ]

        return candidates

    def explain(self, level=2):
        rule = LEVEL_RULES.get(level, LEVEL_RULES[2])
        lines = [
            f"Niveau {level} : {rule['description']}",
            (f"  seuil réussite >= {rule['min_pass_rate']:.0%}, "
             f"latence <= {rule['max_latency_ms']} ms"),
        ]
        for c in self.route(level=level):
            lines.append(
                f"  - {c['provider']} / {c['model']}  "
                f"({c['reason']})"
            )
        return "\n".join(lines)
