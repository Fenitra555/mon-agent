"""Suivi local des quotas gratuits par fournisseur."""
import json
import logging
from datetime import date
from pathlib import Path
from typing import Any

logger = logging.getLogger("MonAgent.Quota")

QUOTA_FILE = Path(__file__).resolve().parent.parent / "logs" / "quota.json"

# Limites publiques vérifiées (15/12/2026).
LIMITS: dict[str, dict[str, int | None]] = {
    "Groq": {"rpm": 30, "rpd": 1000, "tpm": 8000, "tpd": 200000},
    "Gemini": {"rpm": None, "rpd": None},
    "OpenRouter": {"rpm": 20, "rpd": 50},
    "Cohere": {"rpm": 20, "monthly": 1000},
    "Cloudflare Workers AI": {"neurons_per_day": 10000},
    "NVIDIA": {"rpm": 40},
}


def _today():
    return date.today().isoformat()


def _month():
    return date.today().strftime("%Y-%m")


class QuotaManager:
    """Compteur local simple, sans appel réseau."""

    def __init__(self, path=QUOTA_FILE):
        self.path = Path(path)
        self.data = self._load()

    def _load(self) -> dict[str, Any]:
        if not self.path.exists():
            return {"date": _today(), "month": _month(), "counts": {}}
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return {"date": _today(), "month": _month(), "counts": {}}
        if data.get("date") != _today():
            kept = {}
            if data.get("month") == _month():
                for name, entry in data.get("counts", {}).items():
                    if entry.get("monthly"):
                        kept[name] = {"rpd": 0, "monthly": entry["monthly"]}
            data = {"date": _today(), "month": _month(), "counts": kept}
        return data

    def _save(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(
            json.dumps(self.data, indent=2), encoding="utf-8"
        )

    def record(self, provider):
        """Enregistre un appel réussi ou tenté."""
        counts = self.data.setdefault("counts", {})
        entry = counts.setdefault(provider, {"rpd": 0, "monthly": 0})
        entry["rpd"] = entry.get("rpd", 0) + 1
        if "monthly" in LIMITS.get(provider, {}):
            entry["monthly"] = entry.get("monthly", 0) + 1
        self._save()

    def remaining(self, provider):
        lim = LIMITS.get(provider, {})
        entry = self.data.get("counts", {}).get(provider, {})
        out = {}
        if lim.get("rpd"):
            out["rpd"] = max(0, lim["rpd"] - entry.get("rpd", 0))
        if lim.get("monthly"):
            out["monthly"] = max(0, lim["monthly"] - entry.get("monthly", 0))
        return out

    def can_use(self, provider):
        """Retourne (bool, raison)."""
        lim = LIMITS.get(provider, {})
        entry = self.data.get("counts", {}).get(provider, {})
        if "rpd" in lim and lim["rpd"] and entry.get("rpd", 0) >= lim["rpd"]:
            return False, f"quota journalier atteint ({lim['rpd']} RPD)"
        if (
            "monthly" in lim
            and lim["monthly"]
            and entry.get("monthly", 0) >= lim["monthly"]
        ):
            return False, f"quota mensuel atteint ({lim['monthly']})"
        return True, "ok"

    def summary(self):
        lines = []
        for name in LIMITS:
            rem = self.remaining(name)
            used = self.data.get("counts", {}).get(name, {})
            parts = [f"utilisé={used}"]
            if rem:
                parts.append(f"restant={rem}")
            lines.append(f"{name:<25} " + " ".join(parts))
        return "\n".join(lines)
