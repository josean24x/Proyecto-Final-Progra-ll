"""Patrón Command + Undo para operaciones sobre tareas."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import List, Optional


class Command(ABC):
    """Interfaz de comando con execute/undo."""

    @abstractmethod
    def execute(self) -> None:
        ...

    @abstractmethod
    def undo(self) -> None:
        ...


class AddTaskCommand(Command):
    """Comando para agregar una tarea (soporta undo)."""

    def __init__(self, service: "TaskService", title: str) -> None:
        self._service = service
        self._title = title
        self._task_id: Optional[int] = None

    def execute(self) -> None:
        task = self._service._create_task_internal(self._title)
        self._task_id = task.id

    def undo(self) -> None:
        if self._task_id is not None:
            self._service._delete_task_internal(self._task_id)


class ToggleTaskStateCommand(Command):
    """Comando para cambiar el estado de una tarea (undo por inversión)."""

    def __init__(self, service: "TaskService", task_id: int) -> None:
        self._service = service
        self._task_id = task_id

    def execute(self) -> None:
        self._service._toggle_task_state_internal(self._task_id)

    def undo(self) -> None:
        # Llamar de nuevo invierte el estado
        self._service._toggle_task_state_internal(self._task_id)


class UndoManager:
    """Administrador de historial de comandos para soportar undo simple."""

    def __init__(self) -> None:
        self._history: List[Command] = []

    def run(self, command: Command) -> None:
        command.execute()
        self._history.append(command)

    def undo_last(self) -> None:
        if not self._history:
            return
        cmd = self._history.pop()
        cmd.undo()
