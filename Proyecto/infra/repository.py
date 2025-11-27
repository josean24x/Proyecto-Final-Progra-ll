"""Infraestructura de repositorios de tareas.

Incluye:
- Interfaz TaskRepository
- Implementación basada en JSON (JsonTaskRepository)
"""

from __future__ import annotations

import json
from abc import ABC, abstractmethod
from typing import Callable, List, Optional

from domain.task import Task, PendingState, InProgressState, DoneState


LoggerFn = Callable[[str], None]


class TaskRepository(ABC):
    """Interfaz de repositorio de tareas."""

    @abstractmethod
    def list_tasks(self) -> List[Task]:
        """Devuelve una lista de tareas."""
        pass

    @abstractmethod
    def save_tasks(self, tasks: List[Task]) -> None:
        """Persiste la lista de tareas."""
        pass


class JsonTaskRepository(TaskRepository):
    """Repositorio que almacena tareas en un archivo JSON."""

    def __init__(self, path: str = "tasks.json",
                 logger: Optional[LoggerFn] = None) -> None:
        self._path = path
        self._logger = logger

    def _log(self, msg: str) -> None:
        if self._logger:
            self._logger(msg)

    def list_tasks(self) -> List[Task]:
        try:
            with open(self._path, "r", encoding="utf-8") as f:
                data = json.load(f)
        except FileNotFoundError:
            self._log(f"[Repository] Archivo {self._path} no existe, iniciando vacío.")
            return []

        tasks: List[Task] = []
        max_id = 0

        for d in data:
            title = d.get("title", "")
            task = Task(title)
            # Restaurar ID y estado
            task.id = int(d.get("id", task.id))
            state_label = d.get("state", "Pendiente")
            if state_label == "En progreso":
                task.state = InProgressState()
            elif state_label == "Completada":
                task.state = DoneState()
            else:
                task.state = PendingState()

            tasks.append(task)
            if task.id > max_id:
                max_id = task.id

        # Ajustar contador global de IDs para no reutilizar IDs antiguos
        if max_id >= Task._id_counter:
            Task._id_counter = max_id + 1

        self._log(f"[Repository] Cargadas {len(tasks)} tareas desde {self._path}")
        return tasks

    def save_tasks(self, tasks: List[Task]) -> None:
        data = [
            {"id": t.id, "title": t.title, "state": t.state.label()}
            for t in tasks
        ]
        with open(self._path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4, ensure_ascii=False)

        self._log(f"[Repository] Guardadas {len(tasks)} tareas en {self._path}")
