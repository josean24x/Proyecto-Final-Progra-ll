"""Dominio de tareas y patrón State."""

from __future__ import annotations
from abc import ABC, abstractmethod
from typing import ClassVar


class TaskState(ABC):
    """Estado abstracto de una tarea (patrón State)."""

    @abstractmethod
    def next(self, task: "Task") -> None:
        """Cambia la tarea al siguiente estado."""
        pass

    @abstractmethod
    def label(self) -> str:
        """Texto legible del estado."""
        pass


class PendingState(TaskState):
    """Estado inicial: la tarea está pendiente."""

    def next(self, task: "Task") -> None:
        task.state = InProgressState()

    def label(self) -> str:
        return "Pendiente"


class InProgressState(TaskState):
    """Estado intermedio: la tarea está en progreso."""

    def next(self, task: "Task") -> None:
        task.state = DoneState()

    def label(self) -> str:
        return "En progreso"


class DoneState(TaskState):
    """Estado final: la tarea está completada."""

    def next(self, task: "Task") -> None:
        # Estado final, no hace transición
        pass

    def label(self) -> str:
        return "Completada"


class Task:
    """Entidad de dominio Tarea que usa el patrón State."""

    _id_counter: ClassVar[int] = 1

    def __init__(self, title: str) -> None:
        self.id = Task._id_counter
        Task._id_counter += 1
        self.title = title
        self.state: TaskState = PendingState()

    def advance_state(self) -> None:
        """Pide al estado actual que avance al siguiente."""
        self.state.next(self)

    def __repr__(self) -> str:
        return f"Task(id={self.id}, title={self.title!r}, state={self.state.label()!r})"
