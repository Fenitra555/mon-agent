"""Planificateur : décompose une demande en sous-tâches."""
import json
import logging
import re

from core.subtask import Plan, Subtask

logger = logging.getLogger("MonAgent.Planner")

PLANNER_SYSTEM_PROMPT = """Tu es un planificateur. Décompose la demande
en 1 à {max_subtasks} sous-tâches indépendantes ou séquentielles.

Réponds STRICTEMENT en JSON, sans texte autour, au format :
[
  {{"id": "t1", "description": "...", "complexity": 1-4,
    "prerequisites": [], "expected": "..."}},
  ...
]

Règles :
- complexity : 1 (simple), 2 (courant), 3 (raisonnement), 4 (expert).
- prerequisites : ids des sous-tâches dont celle-ci dépend.
- Ignore la politesse et les salutations.
- Si la demande est simple, retourne UNE seule sous-tâche.
"""

PLAN_JSON_RE = re.compile(r"\[.*?\]", re.DOTALL)


def parse_plan_json(text: str) -> list[Subtask] | None:
    """Extrait une liste de sous-tâches depuis le texte du LLM."""
    if not text or not text.strip():
        return None

    candidate = None
    stripped = text.strip()
    try:
        candidate = json.loads(stripped)
    except json.JSONDecodeError:
        match = PLAN_JSON_RE.search(text)
        if match:
            try:
                candidate = json.loads(match.group(0))
            except json.JSONDecodeError:
                candidate = None

    if isinstance(candidate, dict) and "subtasks" in candidate:
        candidate = candidate["subtasks"]
    if not isinstance(candidate, list):
        return None

    subtasks = []
    for index, item in enumerate(candidate):
        if not isinstance(item, dict):
            continue
        item = dict(item)
        item.setdefault("id", f"t{index + 1}")
        if not str(item.get("description", "")).strip():
            continue
        subtasks.append(Subtask.from_dict(item))
    return subtasks or None


def fallback_plan(user_input: str) -> Plan:
    return Plan(
        request=user_input,
        subtasks=[Subtask(
            id="t1",
            description=user_input,
            complexity=2,
        )],
        reasoning="plan de secours (une seule sous-tâche)",
    )


def build_plan(orchestrator, user_input: str, max_subtasks: int = 5) -> Plan:
    prompt = PLANNER_SYSTEM_PROMPT.format(max_subtasks=max_subtasks)
    try:
        result = orchestrator.providers.complete(
            messages=[
                {"role": "system", "content": prompt},
                {"role": "user", "content": user_input},
            ],
            task="fast",
            max_tokens=800,
        )
        text = result["message"].content or ""
        subtasks = parse_plan_json(text)
        if not subtasks:
            logger.warning("Plan illisible, repli sur plan trivial.")
            return fallback_plan(user_input)
        plan = Plan(
            request=user_input,
            subtasks=subtasks[:max_subtasks],
            reasoning=text[:200],
        )
        problems = plan.validate()
        if problems:
            logger.warning("Plan invalide : %s", problems)
            return fallback_plan(user_input)
        return plan
    except Exception as error:
        logger.warning("Planner en échec : %s", error)
        return fallback_plan(user_input)


STEP_WORDS = (
    " puis ", " ensuite ", "d'abord", " après ", "étape", ";", "1)", "1.",
)


def needs_plan(text: str) -> bool:
    """Évite l'appel de planification pour une demande simple."""
    flat = " ".join(text.lower().split())
    words = len(flat.split())
    if words < 12:
        return False
    return (
        "\n" in text
        or words >= 40
        or any(word in flat for word in STEP_WORDS)
    )
