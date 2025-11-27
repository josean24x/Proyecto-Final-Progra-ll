"""Punto de entrada de la aplicación Tkinter para el proyecto integrador."""

from __future__ import annotations

import tkinter as tk

from infra.repository import JsonTaskRepository
from patterns.chain_of_responsibility import NotEmptyHandler, MaxLengthHandler
from patterns.strategy import SortById
from services.task_service import TaskService
from ui.log_console import LogConsole
from ui.views import MainControlWindow


def build_service(logger):
    """Construye y configura el TaskService con sus dependencias."""
    repo = JsonTaskRepository("tasks.json", logger=logger)
    validator = NotEmptyHandler(MaxLengthHandler(40))
    initial_strategy = SortById()
    service = TaskService(repo, initial_strategy, validator, logger=logger)
    return service


def main() -> None:
    root = tk.Tk()
    root.geometry("900x700")

    # Crear consola de logs en la ventana principal
    console = LogConsole(root)
    logger = LogConsole.get_logger()

    # Construir servicio con persistencia y logger
    service = build_service(logger)

    # Cargar tareas existentes (si las hay) y notificar a futuras vistas
    # (get_tasks_sorted se llamará desde las vistas al construirse)

    # Crear ventana principal de control
    MainControlWindow(root, service)

    root.mainloop()


if __name__ == "__main__":
    main()
