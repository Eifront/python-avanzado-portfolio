"""Decorador para repetir una operación que puede fallar por un problema pasajero."""

import functools
import logging
import time
from collections.abc import Callable
from typing import ParamSpec, TypeVar

P = ParamSpec("P")
R = TypeVar("R")

logger = logging.getLogger(__name__)


def reintentar(
    *errores: type[Exception],
    intentos: int = 3,
    espera: float = 1.0,
) -> Callable[[Callable[P, R]], Callable[P, R]]:
    """Reintenta si la función lanza alguno de `errores`. Duplica la espera cada vez."""
    if intentos < 1:
        raise ValueError("intentos debe ser al menos 1")

    def decorador(funcion: Callable[P, R]) -> Callable[P, R]:
        @functools.wraps(funcion)
        def envoltura(*args: P.args, **kwargs: P.kwargs) -> R:
            for intento in range(1, intentos):
                try:
                    return funcion(*args, **kwargs)
                except errores as error:
                    pausa = espera * 2 ** (intento - 1)
                    logger.warning(
                        "Intento %d de %d falló (%s). Reintento en %.1f s",
                        intento, intentos, error, pausa,
                    )
                    time.sleep(pausa)
            # Último intento: si falla, el error sale hacia quien llamó.
            return funcion(*args, **kwargs)

        return envoltura

    return decorador
