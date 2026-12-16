from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum


class SubtaskState(str, Enum):
    PROPOSED = "proposed"
    RUNNING = "running"
    EXECUTED = "executed"
    TESTED = "tested"
    VALIDATED = "validated"
    FAILED = "failed"
    SKIPPED = "skipped"


@dataclass
class Subtask:
    id: str
    description: str
    skill: str = ""
    prerequisites: list[str] = field(default_factory=list)
    inputs: str = ""
    expected: str = ""
    complexity: int = 2
    budget_calls: int = 3
    model: str | None = None
    state: SubtaskState = SubtaskState.PROPOSED
    result: str = ""
    error: str = ""

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "description": self.description,
            "skill": self.skill,
            "prerequisites": list(self.prerequisites),
            "inputs": self.inputs,
            "expected": self.expected,
            "complexity": self.complexity,
            "budget_calls": self.budget_calls,
            "model": self.model,
            "state": self.state.value,
            "result": self.result,
            "error": self.error,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Subtask":
        try:
            state = SubtaskState(data.get("state", "proposed"))
        except ValueError:
            state = SubtaskState.PROPOSED
        try:
            complexity = max(1, min(4, int(data.get("complexity", 2))))
        except (TypeError, ValueError):
            complexity = 2
        try:
            budget = max(1, int(data.get("budget_calls", 3)))
        except (TypeError, ValueError):
            budget = 3
        return cls(
            id=str(data.get("id", "")).strip() or "t1",
            description=str(data.get("description", "")).strip(),
            skill=str(data.get("skill", "")).strip(),
            prerequisites=list(data.get("prerequisites", []) or []),
            inputs=str(data.get("inputs", "")),
            expected=str(data.get("expected", "")),
            complexity=complexity,
            budget_calls=budget,
            model=data.get("model"),
            state=state,
            result=str(data.get("result", "")),
            error=str(data.get("error", "")),
        )


@dataclass
class Plan:
    request: str
    subtasks: list[Subtask] = field(default_factory=list)
    reasoning: str = ""

    def find(self, subtask_id: str) -> Subtask | None:
        for t in self.subtasks:
            if t.id == subtask_id:
                return t
        return None

    def _topo(self) -> list[Subtask]:
        by_id = {t.id: t for t in self.subtasks}
        pending = {
            tid: {p for p in t.prerequisites if p in by_id}
            for tid, t in by_id.items()
        }
        order = []
        ready = sorted(tid for tid, pre in pending.items() if not pre)
        while ready:
            tid = ready.pop(0)
            order.append(by_id[tid])
            del pending[tid]
            for other, pre in pending.items():
                if tid in pre:
                    pre.discard(tid)
                    if not pre:
                        ready.append(other)
            ready.sort()
        if len(order) != len(self.subtasks):
            raise ValueError("Dépendances cycliques dans le plan.")
        return order

    def validate(self) -> list[str]:
        problems = []
        ids = [t.id for t in self.subtasks]
        if len(ids) != len(set(ids)):
            problems.append("Identifiants dupliqués.")
        known = set(ids)
        for t in self.subtasks:
            for p in t.prerequisites:
                if p == t.id:
                    problems.append(f"{t.id} dépend de lui-même.")
                elif p not in known:
                    problems.append(f"{t.id} dépend de {p} inconnu.")
        try:
            self._topo()
        except ValueError as e:
            problems.append(str(e))
        return problems

    def topo_order(self) -> list[Subtask]:
        return self._topo()
