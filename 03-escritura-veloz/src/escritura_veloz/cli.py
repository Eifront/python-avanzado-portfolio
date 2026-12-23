"""Punto de entrada del programa."""

import tkinter as tk

from escritura_veloz.ventana import Ventana


def main() -> int:
    raiz = tk.Tk()
    Ventana(raiz)
    raiz.mainloop()
    return 0
