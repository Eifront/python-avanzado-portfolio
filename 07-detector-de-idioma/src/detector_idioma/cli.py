"""Punto de entrada: con un texto responde en la terminal; sin él, abre la ventana."""

import argparse
from collections.abc import Sequence

from detector_idioma.detector import detectar


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="detector-de-idioma", description="Reconoce el idioma de un texto."
    )
    parser.add_argument("texto", nargs="?", help="si se omite, se abre la ventana")
    opciones = parser.parse_args(argv)

    if opciones.texto is None:
        import tkinter as tk

        from detector_idioma.ventana import Ventana

        raiz = tk.Tk()
        Ventana(raiz)
        raiz.mainloop()
        return 0

    detecciones = detectar(opciones.texto)
    if not detecciones:
        print("No se reconoció ningún idioma.")
        return 1
    for deteccion in detecciones:
        print(f"{deteccion.idioma} ({deteccion.codigo}): {deteccion.probabilidad:.0%}")
    return 0
