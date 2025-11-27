"""Consola gráfica de logs para mostrar mensajes en la ventana principal."""

from __future__ import annotations

import tkinter as tk
from tkinter.scrolledtext import ScrolledText
from typing import Callable


class LogConsole:
    """Widget de consola para mostrar todos los logs del sistema.

    Se implementa un singleton simple a través de la variable de clase `instance`.
    """

    instance: "LogConsole | None" = None

    def __init__(self, parent: tk.Widget) -> None:
        LogConsole.instance = self

        frame = tk.Frame(parent)
        frame.pack(fill="both", expand=True, padx=10, pady=5)

        tk.Label(frame, text="Consola del sistema").pack(anchor="w")

        self._text = ScrolledText(
            frame,
            height=10,
            state="disabled",
            bg="#111",
            fg="#0f0",
            insertbackground="#0f0",
        )
        self._text.pack(fill="both", expand=True)

    def write(self, msg: str) -> None:
        """Agrega texto al log."""
        self._text.config(state="normal")
        self._text.insert("end", msg + "\n")
        self._text.see("end")
        self._text.config(state="disabled")

    @classmethod
    def get_logger(cls) -> Callable[[str], None]:
        """Devuelve una función logger(msg: str) para ser usada por otros componentes."""

        def _log(msg: str) -> None:
            if cls.instance is not None:
                cls.instance.write(msg)

        return _log
