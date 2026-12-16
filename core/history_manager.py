"""Historique séparé par sous-tâche."""
from __future__ import annotations

from typing import Any


class HistoryManager:

    def __init__(self):
        self._by_subtask: dict[str, list[dict[str, Any]]] = {}

    def get(self, subtask_id: str) -> list[dict[str, Any]]:
        return list(self._by_subtask.get(subtask_id, []))

    def set(self, subtask_id: str, messages: list[dict[str, Any]]) -> None:
        self._by_subtask[subtask_id] = list(messages)

    def add(self, subtask_id: str, message: dict[str, Any]) -> None:
        self._by_subtask.setdefault(subtask_id, []).append(message)

    def clear(self, subtask_id: str | None = None) -> None:
        if subtask_id is None:
            self._by_subtask.clear()
        else:
            self._by_subtask.pop(subtask_id, None)

    def all(self) -> dict[str, list[dict[str, Any]]]:
        return {k: list(v) for k, v in self._by_subtask.items()}
