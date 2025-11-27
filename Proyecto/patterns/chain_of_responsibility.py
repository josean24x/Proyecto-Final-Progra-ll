"""Patrón Chain of Responsibility para validar títulos de tareas."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Optional


class ValidationError(Exception):
    """Error de validación de entrada de usuario."""
    pass


class Handler(ABC):
    """Clase base para manejadores de validación encadenados."""

    def __init__(self, next_handler: Optional["Handler"] = None) -> None:
        self._next = next_handler

    @abstractmethod
    def handle(self, title: str) -> None:
        ...

    def _next_handle(self, title: str) -> None:
        if self._next:
            self._next.handle(title)


class NotEmptyHandler(Handler):
    """Valida que el título no esté vacío."""

    def handle(self, title: str) -> None:
        if not title.strip():
            raise ValidationError("El título no puede estar vacío.")
        self._next_handle(title)


class MaxLengthHandler(Handler):
    """Valida que el título no exceda un máximo de caracteres."""

    def __init__(self, max_len: int, next_handler: Optional[Handler] = None) -> None:
        super().__init__(next_handler)
        self.max_len = max_len

    def handle(self, title: str) -> None:
        if len(title) > self.max_len:
            raise ValidationError(f"El título no puede tener más de {self.max_len} caracteres.")
        self._next_handle(title)
