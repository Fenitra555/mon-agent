"""Capability routing for MonAgent."""

from __future__ import annotations

import logging
import re
import unicodedata
from typing import Any

from core.skill_manager import SkillManager

logger = logging.getLogger("MonAgent.CapabilityRouter")

STOP_WORDS = {
    "a", "au", "aux", "ce", "ces", "dans", "de",
    "des", "du", "elle", "en", "et", "faire", "il",
    "je", "la", "le", "les", "ma", "mais", "mon",
    "ne", "nous", "on", "ou", "par", "pour", "que",
    "qui", "sa", "se", "son", "sur", "un", "une",
    "vous", "avec", "créer", "développer",
    "construire", "projet",
}


class CapabilityRouter:
    """Rank available skills according to a user's request."""

    def __init__(
        self,
        skill_manager: SkillManager,
        minimum_score: int = 2,
    ):
        if minimum_score < 1:
            raise ValueError("minimum_score doit être positif.")

        self.skill_manager = skill_manager
        self.minimum_score = minimum_score

    @staticmethod
    def _normalize(text: str) -> str:
        text = unicodedata.normalize("NFKD", text.lower())
        return "".join(
            char for char in text
            if not unicodedata.combining(char)
        )

    @classmethod
    def _tokens(cls, text: str) -> set[str]:
        normalized = cls._normalize(text)
        tokens = re.findall(
            r"[a-z0-9][a-z0-9_+#.-]*",
            normalized,
        )

        return {
            token for token in tokens
            if token not in STOP_WORDS and len(token) > 1
        }

    def _score(
        self,
        query: str,
        metadata: dict[str, Any],
    ) -> tuple[int, list[str]]:
        query_normalized = self._normalize(query)
        query_tokens = self._tokens(query)

        name = metadata.get("name", "")
        description = metadata.get("description", "")
        tags = metadata.get("tags", [])

        name_tokens = self._tokens(name)
        description_tokens = self._tokens(description)

        score = 0
        reasons = []

        normalized_name = self._normalize(name).replace("-", " ")

        if normalized_name and normalized_name in query_normalized:
            score += 5
            reasons.append("nom du skill reconnu")

        # Les tags exacts sont prioritaires.
        for tag in tags:
            tag_tokens = self._tokens(tag)

            if not tag_tokens:
                continue

            if tag_tokens.issubset(query_tokens):
                score += 4
                reasons.append(f"tag exact : {tag}")

            elif len(tag_tokens) == 1 and tag_tokens & query_tokens:
                score += 2
                reasons.append(f"tag partiel : {tag}")

        description_matches = query_tokens & description_tokens

        if description_matches:
            score += min(len(description_matches), 3)
            reasons.append(
                "description : " + ", ".join(sorted(description_matches))
            )

        name_matches = query_tokens & name_tokens

        if name_matches:
            score += 2 * len(name_matches)
            reasons.append(
                "nom : " + ", ".join(sorted(name_matches))
            )

        return score, reasons

    def route_many(
        self,
        query: str,
        top_k: int = 3,
    ) -> dict[str, Any]:
        """Return multiple relevant enabled skills."""

        if not isinstance(query, str) or not query.strip():
            return {
                "query": query,
                "selected": [],
                "primary": None,
                "candidates": [],
                "matched": False,
            }

        if not isinstance(top_k, int) or isinstance(top_k, bool) or top_k < 1:
            raise ValueError("top_k doit être un entier positif.")

        candidates = []

        for skill in self.skill_manager.get_skill_catalog():
            if not skill.get("enabled", False):
                continue

            score, reasons = self._score(query, skill)

            if score < self.minimum_score:
                continue

            candidates.append({
                "name": skill["name"],
                "description": skill["description"],
                "score": score,
                "reasons": reasons,
            })

        candidates.sort(
            key=lambda item: (-item["score"], item["name"])
        )

        candidates = candidates[:top_k]
        selected = [item["name"] for item in candidates]

        result = {
            "query": query,
            "selected": selected,
            "primary": selected[0] if selected else None,
            "candidates": candidates,
            "matched": bool(selected),
        }

        logger.info(
            "Routage multiple : %s -> %s",
            query[:100],
            ", ".join(selected) if selected else "aucune compétence",
        )

        return result

    def route(
        self,
        query: str,
        top_k: int = 3,
    ) -> dict[str, Any]:
        """Backward-compatible single-primary routing."""

        result = self.route_many(query, top_k=top_k)

        return {
            "query": result["query"],
            "selected": result["primary"],
            "candidates": result["candidates"],
            "matched": result["matched"],
        }

    def load_for_route(
        self,
        route_result: dict[str, Any],
    ) -> list[dict[str, Any]]:
        """Load only skills selected by route_many."""

        if not isinstance(route_result, dict):
            raise TypeError("route_result doit être un dictionnaire.")

        selected = route_result.get("selected", [])

        if not isinstance(selected, list):
            raise ValueError(
                "Le résultat doit provenir de route_many()."
            )

        loaded = []

        for name in selected:
            skill = self.skill_manager.load_skill(name)

            if skill is not None:
                loaded.append(skill)

        return loaded
