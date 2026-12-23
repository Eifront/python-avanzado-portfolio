"""Punto de entrada: con un título responde en la terminal; sin él, abre la ventana."""

import argparse
import sys
from collections.abc import Sequence
from pathlib import Path

from recomendador.catalogo import EJEMPLO, ErrorCatalogo, cargar
from recomendador.motor import Motor

DESCARGADO = Path("datos/netflixData.csv")


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="recomendador-netflix",
        description="Recomienda películas y series parecidas a una que te gustó.",
    )
    parser.add_argument("titulo", nargs="?", help="si se omite, se abre la ventana")
    parser.add_argument(
        "-c", "--catalogo", type=Path,
        default=DESCARGADO if DESCARGADO.exists() else EJEMPLO,
        help=f"archivo CSV (por defecto {DESCARGADO}, o el ejemplo si no existe)",
    )
    opciones = parser.parse_args(argv)

    try:
        if opciones.titulo is None:
            _abrir_ventana(opciones.catalogo)
            return 0
        motor = Motor(cargar(opciones.catalogo))
    except ErrorCatalogo as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1

    encontrados = motor.buscar(opciones.titulo)
    if not encontrados:
        print("No encontré ese título.", file=sys.stderr)
        return 1
    print(f"Porque te gustó {encontrados[0]}:")
    for r in motor.recomendar(encontrados[0]):
        print(f"  {r.similitud:4.0%}  {r.titulo}  ({'; '.join(r.motivos)})")
    return 0


def _abrir_ventana(catalogo: Path) -> None:
    import tkinter as tk

    from recomendador.ventana import Ventana

    raiz = tk.Tk()
    Ventana(raiz, catalogo)
    raiz.mainloop()
