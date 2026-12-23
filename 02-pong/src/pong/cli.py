"""Lee las opciones y arma el juego."""

import argparse
from collections.abc import Sequence

from pong.controles import Control, computadora, teclado
from pong.modelo import Lado, Partida


def crear_controles(jugadores: int, teclas: set[str]) -> dict[Lado, Control]:
    izquierda = teclado(teclas, arriba="w", abajo="s")
    derecha = teclado(teclas, arriba="Up", abajo="Down")
    if jugadores == 1:
        izquierda = computadora(Lado.IZQUIERDA)
    return {Lado.IZQUIERDA: izquierda, Lado.DERECHA: derecha}


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="pong", description="El clásico Pong.")
    parser.add_argument(
        "-j", "--jugadores", type=int, choices=(1, 2), default=1,
        help="1: contra la computadora (por defecto). 2: dos personas",
    )
    opciones = parser.parse_args(argv)

    # Se importa aquí para que las reglas se puedan probar sin tener una pantalla.
    from pong.pantalla import Pantalla

    teclas: set[str] = set()
    Pantalla(Partida(), crear_controles(opciones.jugadores, teclas), teclas).iniciar()
    return 0
