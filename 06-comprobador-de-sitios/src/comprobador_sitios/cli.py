"""Punto de entrada del programa."""

import tkinter as tk

from comprobador_sitios.ventana import Ventana


def main() -> int:
    raiz = tk.Tk()
    Ventana(raiz)
    raiz.mainloop()
    return 0
