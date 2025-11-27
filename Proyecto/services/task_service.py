"""TaskService: Facade + Observer + Strategy + Command + Chain of Responsibility."""

from __future__ import annotations

from typing import Callable, List, Optional

from domain.task import Task
from infra.repository import TaskRepository
from patterns.strategy import SortStrategy
from patterns.chain_of_responsibility import Handler, ValidationError
from patterns.command import AddTaskCommand, ToggleTaskStateCommand, UndoManager


LoggerFn = Callable[[str], None]


class TaskService:
    """Fachada principal para el manejo de tareas.

    Patrones aplicados:
    - Facade: API simple para la UI.
    - Observer: notifica a vistas (observadores) cuando cambian las tareas.
    - Strategy: ordenamiento configurable.
    - Command: operaciones con soporte de undo.
    - Chain of Responsibility: validación de títulos.
    """

    def __init__(self, repository: TaskRepository,
                 sort_strategy: SortStrategy,
                 validator_chain: Handler,
                 logger: Optional[LoggerFn] = None) -> None:
        self._repo = repository
        self._sort_strategy = sort_strategy
        self._validator_chain = validator_chain
        self._observers: List[Callable[[List[Task]], None]] = []
        self._undo_manager = UndoManager()
        self._logger = logger

    # ---------- Logging interno ----------

    def _log(self, msg: str) -> None:
        if self._logger:
            self._logger(msg)

    # ---------- Observer ----------

    def add_observer(self, callback: Callable[[List[Task]], None]) -> None:
        """Registra una función que será notificada cuando cambien las tareas."""
        self._observers.append(callback)

    def _notify(self) -> None:
        """Notifica a todos los observers con la lista de tareas ordenadas."""
        tasks_sorted = self.get_tasks_sorted()
        for cb in self._observers:
            cb(tasks_sorted)

    # ---------- Strategy ----------

    def set_sort_strategy(self, strategy: SortStrategy, client_name: str = "Cliente") -> None:
        self._sort_strategy = strategy
        self._log(f"[{client_name}] Cambió estrategia de ordenamiento.")
        self._notify()

    def get_tasks_sorted(self) -> List[Task]:
        tasks = self._repo.list_tasks()
        return self._sort_strategy.sort(tasks)

    # ---------- API pública (Command + Validation) ----------

    def add_task(self, title: str, client_name: str = "Cliente") -> None:
        """Agrega una tarea validando el título y usando un comando con undo."""
        self._validator_chain.handle(title)
        cmd = AddTaskCommand(self, title)
        self._undo_manager.run(cmd)
        self._log(f"[{client_name}] Agregó tarea: '{title}'")
        self._repo.save_tasks(self._repo.list_tasks())
        self._notify()

    def toggle_task_state(self, task_id: int, client_name: str = "Cliente") -> None:
        """Cambia el estado de una tarea usando Command y notifica."""
        cmd = ToggleTaskStateCommand(self, task_id)
        self._undo_manager.run(cmd)
        self._log(f"[{client_name}] Cambió estado de tarea {task_id}")
        self._repo.save_tasks(self._repo.list_tasks())
        self._notify()

    def undo_last(self, client_name: str = "Cliente") -> None:
        """Deshace la última operación si existe y notifica."""
        self._undo_manager.undo_last()
        self._log(f"[{client_name}] Ejecutó UNDO")
        self._repo.save_tasks(self._repo.list_tasks())
        self._notify()

    # ---------- Métodos internos usados por Command ----------

    def _create_task_internal(self, title: str) -> Task:
        tasks = self._repo.list_tasks()
        task = Task(title)
        tasks.append(task)
        self._repo.save_tasks(tasks)
        return task

    def _delete_task_internal(self, task_id: int) -> None:
        tasks = [t for t in self._repo.list_tasks() if t.id != task_id]
        self._repo.save_tasks(tasks)

    def _toggle_task_state_internal(self, task_id: int) -> None:
        tasks = self._repo.list_tasks()
        for t in tasks:
            if t.id == task_id:
                t.advance_state()
                break
        self._repo.save_tasks(tasks)
