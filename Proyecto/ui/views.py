"""Vistas Tkinter que actúan como clientes/observers del TaskService."""

from __future__ import annotations

import tkinter as tk
from tkinter import messagebox
from typing import List, Optional

from domain.task import Task
from patterns.chain_of_responsibility import ValidationError
from patterns.strategy import SortStrategy, SortById, SortByTitle, SortByState
from services.task_service import TaskService


class TaskListView:
    """Ventana de lista de tareas (cliente).

    - Se registra como observer de TaskService (Observer).
    - Muestra la lista de tareas.
    - Permite agregar tareas, cambiar estado y hacer undo.
    - Permite cambiar la estrategia de ordenamiento (Strategy).
    """

    def __init__(self, root: tk.Tk, service: TaskService,
                 client_name: str, use_toplevel: bool = True) -> None:
        self._service = service
        self._client_name = client_name

        if use_toplevel:
            self.window = tk.Toplevel(root)
        else:
            self.window = root

        self.window.title(client_name)

        # ---------- Widgets ----------
        self.listbox = tk.Listbox(self.window, width=50)
        self.listbox.pack(padx=10, pady=5)

        entry_frame = tk.Frame(self.window)
        entry_frame.pack(padx=10, pady=5, fill="x")

        tk.Label(entry_frame, text="Nueva tarea:").pack(side="left")
        self.entry_title = tk.Entry(entry_frame)
        self.entry_title.pack(side="left", expand=True, fill="x")

        btn_frame = tk.Frame(self.window)
        btn_frame.pack(padx=10, pady=5)

        self.btn_add = tk.Button(btn_frame, text="Agregar", command=self.on_add_task)
        self.btn_add.pack(side="left", padx=5)

        self.btn_toggle = tk.Button(btn_frame, text="Cambiar estado", command=self.on_toggle_state)
        self.btn_toggle.pack(side="left", padx=5)

        self.btn_undo = tk.Button(btn_frame, text="Undo", command=self.on_undo)
        self.btn_undo.pack(side="left", padx=5)

        # Selección de estrategia de ordenamiento (Strategy)
        sort_frame = tk.Frame(self.window)
        sort_frame.pack(padx=10, pady=5)

        tk.Label(sort_frame, text="Ordenar por:").pack(side="left")
        self.sort_var = tk.StringVar(value="id")
        for text, value in [("ID", "id"), ("Título", "title"), ("Estado", "state")]:
            rb = tk.Radiobutton(
                sort_frame,
                text=text,
                variable=self.sort_var,
                value=value,
                command=self.on_change_sort,
            )
            rb.pack(side="left")

        # Registrar esta vista como observer
        self._service.add_observer(self.update_task_list)

        # Inicializar lista
        self.update_task_list(self._service.get_tasks_sorted())

        if use_toplevel:
            self.window.protocol("WM_DELETE_WINDOW", self.window.destroy)

    # ---------- Callbacks de botones ----------

    def on_add_task(self) -> None:
        title = self.entry_title.get()
        try:
            self._service.add_task(title, client_name=self._client_name)
            self.entry_title.delete(0, tk.END)
        except ValidationError as e:
            messagebox.showerror("Error de validación", str(e))

    def _get_selected_task_id(self) -> Optional[int]:
        selection = self.listbox.curselection()
        if not selection:
            return None
        index = selection[0]
        line = self.listbox.get(index)
        try:
            task_id_str = line.split(" - ")[0]
            return int(task_id_str)
        except (ValueError, IndexError):
            return None

    def on_toggle_state(self) -> None:
        task_id = self._get_selected_task_id()
        if task_id is None:
            messagebox.showinfo("Seleccionar tarea", "Selecciona una tarea de la lista.")
            return
        self._service.toggle_task_state(task_id, client_name=self._client_name)

    def on_undo(self) -> None:
        self._service.undo_last(client_name=self._client_name)

    def on_change_sort(self) -> None:
        value = self.sort_var.get()
        if value == "id":
            strategy: SortStrategy = SortById()
        elif value == "title":
            strategy = SortByTitle()
        else:
            strategy = SortByState()
        self._service.set_sort_strategy(strategy, client_name=self._client_name)

    # ---------- Observer callback ----------

    def update_task_list(self, tasks: List[Task]) -> None:
        self.listbox.delete(0, tk.END)
        for t in tasks:
            line = f"{t.id} - {t.title} [{t.state.label()}]"
            self.listbox.insert(tk.END, line)


class MainControlWindow:
    """Ventana principal de la aplicación.

    - Permite abrir múltiples clientes (TaskListView).
    - Muestra una descripción del proyecto.
    """

    def __init__(self, root: tk.Tk, service: TaskService) -> None:
        self._root = root
        self._service = service
        self._client_count = 0

        self._root.title("Ventana principal - Proyecto integrador")

        frame = tk.Frame(self._root)
        frame.pack(padx=10, pady=10)

        tk.Label(
            frame,
            text=(
                "Proyecto integrador - Gestor de tareas\n"
                "Patrones: State, Strategy, Command, Observer, CoR, Persistencia JSON\n\n"
                "Desde esta ventana puedes abrir múltiples clientes.\n"
                "Cada cliente observa el mismo modelo (TaskService).\n\n"
                "Prueba:\n"
                "1) Abre dos clientes.\n"
                "2) Agrega/edita tareas en uno.\n"
                "3) Observa cómo el otro se actualiza (Observer).\n"
                "4) Mira la consola para ver qué cliente hace qué acción.\n"
            ),
            justify="left",
        ).pack(pady=5)

        btn_new_client = tk.Button(
            frame,
            text="Abrir nuevo cliente",
            command=self.on_new_client,
        )
        btn_new_client.pack(pady=5)

    def on_new_client(self) -> None:
        """Crea una nueva ventana cliente (TaskListView)."""
        self._client_count += 1
        client_name = f"Cliente {self._client_count}"
        TaskListView(self._root, self._service, client_name, use_toplevel=True)
