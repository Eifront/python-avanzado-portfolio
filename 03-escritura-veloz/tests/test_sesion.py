import random

import pytest

from escritura_veloz.frases import FRASES, elegir_frase
from escritura_veloz.sesion import Marca, Sesion


class RelojFalso:
    """Un reloj que solo avanza cuando la prueba lo pide."""

    def __init__(self):
        self.ahora = 100.0

    def __call__(self):
        return self.ahora


@pytest.fixture
def reloj():
    return RelojFalso()


def test_el_tiempo_empieza_con_la_primera_letra(reloj):
    sesion = Sesion("hola", reloj)
    reloj.ahora += 50
    assert sesion.segundos == 0
    sesion.actualizar("h")
    reloj.ahora += 2
    assert sesion.segundos == 2


def test_velocidad(reloj):
    sesion = Sesion("a" * 50, reloj)
    sesion.actualizar("a")
    reloj.ahora += 30
    sesion.actualizar("a" * 50)
    # 50 letras son 10 palabras. En medio minuto, eso equivale a 20 por minuto.
    assert sesion.palabras_por_minuto == pytest.approx(20)


def test_al_terminar_se_congela(reloj):
    sesion = Sesion("sol", reloj)
    sesion.actualizar("s")
    reloj.ahora += 1
    sesion.actualizar("sol")
    reloj.ahora += 99
    sesion.actualizar("")
    assert sesion.terminada
    assert sesion.segundos == 1
    assert sesion.escrito == "sol"


def test_un_error_corregido_baja_la_precision(reloj):
    sesion = Sesion("sol", reloj)
    for texto in ("s", "sa", "s", "so", "sol"):
        sesion.actualizar(texto)
    assert sesion.precision == pytest.approx(75)
    assert set(sesion.marcas()) == {Marca.CORRECTA}


def test_marcas(reloj):
    sesion = Sesion("sol", reloj)
    sesion.actualizar("sa")
    assert list(sesion.marcas()) == [Marca.CORRECTA, Marca.ERRONEA, Marca.PENDIENTE]


def test_acepta_tildes_escritas_como_dos_caracteres(reloj):
    sesion = Sesion("así", reloj)
    sesion.actualizar("asi\u0301")
    assert sesion.terminada
    assert sesion.precision == 100


def test_sin_escribir_no_divide_por_cero(reloj):
    sesion = Sesion("sol", reloj)
    assert (sesion.palabras_por_minuto, sesion.precision) == (0, 100)


def test_no_repite_la_frase_anterior():
    azar = random.Random(0)
    frase = None
    for _ in range(100):
        nueva = elegir_frase(azar, frase)
        assert nueva in FRASES and nueva != frase
        frase = nueva
