"""Patrón Strategy para ordenar tareas."""

from __future__ import annotations

from typing import Protocol, List

from domain.task import Task


class SortStrategy(Protocol):
    """Interfaz (Strategy) para estrategias de ordenamiento de tareas."""

    def sort(self, tasks: List[Task]) -> List[Task]:
        ...


class SortById:
    """Estrategia: ordenar por id creciente."""

    def sort(self, tasks: List[Task]) -> List[Task]:
        return sorted(tasks, key=lambda t: t.id)


class SortByTitle:
    """Estrategia: ordenar por título (alfabéticamente)."""

    def sort(self, tasks: List[Task]) -> List[Task]:
        return sorted(tasks, key=lambda t: t.title.lower())


class SortByState:
    """Estrategia: ordenar por estado: Pendiente -> En progreso -> Completada."""

    def sort(self, tasks: List[Task]) -> List[Task]:
        order = {"Pendiente": 0, "En progreso": 1, "Completada": 2}
        return sorted(tasks, key=lambda t: order.get(t.state.label(), 99))
