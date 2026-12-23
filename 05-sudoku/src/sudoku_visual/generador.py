"""Crea sudokus nuevos que tienen una única solución."""

import random
from itertools import islice

from sudoku_visual.resolutor import candidatos, resolver, soluciones
from sudoku_visual.tablero import CASILLAS, VACIA, Tablero


def generar(azar: random.Random, pistas: int = 32) -> Tablero:
    """Quita números de un tablero lleno mientras la solución siga siendo única."""
    tablero = _tablero_lleno(azar)
    orden = list(range(CASILLAS))
    azar.shuffle(orden)
    llenas = CASILLAS
    for casilla in orden:
        if llenas <= pistas:
            break
        valor = tablero[casilla]
        tablero[casilla] = VACIA
        # islice pide como máximo dos: con saber que hay una segunda es suficiente.
        if len(list(islice(soluciones(tablero), 2))) == 1:
            llenas -= 1
        else:
            tablero[casilla] = valor
    return tablero


def _tablero_lleno(azar: random.Random) -> Tablero:
    """Llena al azar las tres cajas de la diagonal, que no se afectan entre sí."""
    tablero = Tablero()
    for caja in (0, 30, 60):  # Primera casilla de cada caja.
        for desplazamiento in (0, 1, 2, 9, 10, 11, 18, 19, 20):
            casilla = caja + desplazamiento
            tablero[casilla] = azar.choice(candidatos(tablero, casilla))
    resuelto = resolver(tablero)
    assert resuelto is not None, "Siempre se puede completar a partir de la diagonal."
    return resuelto
