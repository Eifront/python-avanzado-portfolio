"""Punto de entrada del programa."""

import argparse
from collections.abc import Sequence
from pathlib import Path

from sudoku_visual.juego import Juego
from sudoku_visual.tablero import Tablero


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="sudoku-visual", description="Genera y resuelve sudokus paso a paso."
    )
    parser.add_argument(
        "archivo", nargs="?", type=Path,
        help="archivo con 81 casillas; usa 0 o punto para las vacías",
    )
    opciones = parser.parse_args(argv)

    tablero = None
    if opciones.archivo:
        try:
            tablero = Tablero.desde_texto(opciones.archivo.read_text(encoding="utf-8"))
        except (OSError, ValueError) as error:
            parser.error(str(error))

    from sudoku_visual.ventana import Ventana

    Ventana(Juego(tablero=tablero)).iniciar()
    return 0
