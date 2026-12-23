"""Punto de entrada del programa."""

import argparse
import tkinter as tk
from collections.abc import Sequence
from pathlib import Path

from editor_de_texto.ventana import Ventana


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="editor-de-texto", description="Un editor de texto sencillo."
    )
    parser.add_argument("archivo", nargs="?", type=Path, help="archivo para abrir")
    opciones = parser.parse_args(argv)

    raiz = tk.Tk()
    Ventana(raiz, opciones.archivo)
    raiz.mainloop()
    return 0
