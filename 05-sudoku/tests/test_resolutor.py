import random
from itertools import islice

import pytest

from sudoku_visual.generador import generar
from sudoku_visual.resolutor import explorar, resolver, soluciones
from sudoku_visual.tablero import VECINAS, Tablero

SUDOKU = """
53..7.... 6..195... .98....6.
8...6...3 4..8.3..1 7...2...6
.6....28. ...419..5 ....8..79
"""
SOLUCION = """
534678912 672195348 198342567
859761423 426853791 713924856
961537284 287419635 345286179
"""


@pytest.fixture
def tablero():
    return Tablero.desde_texto(SUDOKU)


def test_cada_casilla_tiene_veinte_vecinas():
    assert {len(vecinas) for vecinas in VECINAS} == {20}


def test_resuelve_sin_modificar_el_original(tablero):
    antes = tablero.copiar()
    assert resolver(tablero) == Tablero.desde_texto(SOLUCION)
    assert tablero == antes


def test_texto_de_ida_y_vuelta(tablero):
    assert Tablero.desde_texto(str(tablero)) == tablero


@pytest.mark.parametrize("texto", ["", "123", "x" * 81, "1" * 82, "²" * 81])
def test_texto_invalido(texto):
    with pytest.raises(ValueError):
        Tablero.desde_texto(texto)


def test_detecta_conflictos(tablero):
    tablero[2] = 5  # Ya hay un 5 en la primera casilla.
    assert set(tablero.conflictos()) == {0, 2}
    assert resolver(tablero) is None


def test_sin_solucion_y_sin_numeros_repetidos():
    # La última casilla de la primera fila solo podría ser 9, pero su columna ya lo tiene.
    tablero = Tablero.desde_texto("123456780" + "000000009" + "0" * 63)
    assert not list(tablero.conflictos())
    assert resolver(tablero) is None


def test_los_pasos_reconstruyen_la_solucion(tablero):
    copia = tablero.copiar()
    for casilla, valor in explorar(tablero):
        copia[casilla] = valor
    assert copia == tablero
    assert tablero.resuelto


def test_soluciones_es_perezoso():
    # Un tablero vacío tiene muchísimas soluciones; solo se calculan las que se piden.
    primeras = list(islice(soluciones(Tablero()), 3))
    assert all(tablero.resuelto for tablero in primeras)
    assert len({str(tablero) for tablero in primeras}) == 3


@pytest.mark.parametrize("semilla", range(5))
def test_los_generados_tienen_una_sola_solucion(semilla):
    tablero = generar(random.Random(semilla))
    assert len(list(islice(soluciones(tablero), 2))) == 1
    assert 81 - tablero.valores.count(0) >= 32
