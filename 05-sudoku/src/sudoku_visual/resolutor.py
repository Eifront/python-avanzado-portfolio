"""Retroceso (backtracking): probar, avanzar y deshacer cuando el camino no sirve."""

from collections.abc import Generator, Iterator
from typing import NamedTuple

from sudoku_visual.tablero import CASILLAS, VACIA, VECINAS, Tablero


class Paso(NamedTuple):
    """Un movimiento del algoritmo. Si el valor es 0, está borrando: retrocedió."""

    casilla: int
    valor: int


def candidatos(tablero: Tablero, casilla: int) -> list[int]:
    usados = {tablero[otra] for otra in VECINAS[casilla]}
    return [valor for valor in range(1, 10) if valor not in usados]


def _casilla_mas_dificil(tablero: Tablero) -> tuple[int, list[int]] | None:
    """La vacía con menos opciones. Empezar por ella evita muchísimos intentos."""
    mejor: tuple[int, list[int]] | None = None
    for casilla in range(CASILLAS):
        if tablero[casilla] != VACIA:
            continue
        opciones = candidatos(tablero, casilla)
        if mejor is None or len(opciones) < len(mejor[1]):
            mejor = casilla, opciones
            if len(opciones) <= 1:
                break  # No puede haber una mejor.
    return mejor


def explorar(tablero: Tablero) -> Generator[Paso, None, bool]:
    """Resuelve el tablero recibido. Produce cada paso y devuelve si lo logró."""
    siguiente = _casilla_mas_dificil(tablero)
    if siguiente is None:
        return True  # No quedan vacías: está resuelto.

    casilla, opciones = siguiente
    for valor in opciones:
        tablero[casilla] = valor
        yield Paso(casilla, valor)
        # yield from entrega los pasos del nivel de abajo y recibe su resultado.
        if (yield from explorar(tablero)):
            return True
        tablero[casilla] = VACIA
        yield Paso(casilla, VACIA)
    return False


def resolver(tablero: Tablero) -> Tablero | None:
    """Devuelve una copia resuelta, o None si no tiene solución."""
    return next(soluciones(tablero), None)


def soluciones(tablero: Tablero) -> Iterator[Tablero]:
    """Produce las soluciones una por una, solo a medida que se piden."""
    if any(True for _ in tablero.conflictos()):
        return
    yield from _soluciones(tablero.copiar())


def _soluciones(tablero: Tablero) -> Iterator[Tablero]:
    siguiente = _casilla_mas_dificil(tablero)
    if siguiente is None:
        yield tablero.copiar()
        return
    casilla, opciones = siguiente
    for valor in opciones:
        tablero[casilla] = valor
        yield from _soluciones(tablero)
    tablero[casilla] = VACIA
