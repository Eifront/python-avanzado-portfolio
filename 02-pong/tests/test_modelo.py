import math
import random

import pytest

from pong.controles import computadora
from pong.modelo import ALTO, ANCHO, PUNTOS_PARA_GANAR, Estado, Lado, Paleta, Partida

QUIETOS = dict.fromkeys(Lado, 0.0)
DT = 1 / 120


@pytest.fixture
def partida():
    """Una partida ya empezada, con la pelota lista para moverse."""
    partida = Partida(azar=random.Random(1))
    partida.pulsar_espacio()
    partida.espera = 0
    return partida


@pytest.mark.parametrize("direccion", [-1, 1])
def test_la_paleta_no_sale_de_la_cancha(direccion):
    paleta = Paleta(Lado.DERECHA)
    for _ in range(1000):
        paleta.mover(direccion, DT)
    assert paleta.y == direccion * (ALTO - paleta.alto) / 2


@pytest.mark.parametrize("signo", [-1, 1])
def test_rebota_en_los_bordes_hacia_adentro(partida, signo):
    pelota = partida.pelota
    pelota.x, pelota.y, pelota.vx, pelota.vy = 0, signo * (ALTO / 2 - 11), 0, signo * 300
    partida.actualizar(DT, QUIETOS)
    assert pelota.vy == -signo * 300
    assert abs(pelota.y) <= ALTO / 2 - pelota.radio


@pytest.mark.parametrize("lado", list(Lado))
def test_la_paleta_devuelve_la_pelota_mas_rapido(partida, lado):
    pelota = partida.pelota
    pelota.x, pelota.y = lado.value * 325, 0
    pelota.lanzar(lado, 0, 400)
    for _ in range(10):
        partida.actualizar(DT, QUIETOS)
    assert pelota.vx * lado.value < 0
    assert pelota.rapidez == pytest.approx(400 * pelota.ACELERACION)


def test_el_angulo_depende_de_donde_pega(partida):
    pelota = partida.pelota
    pelota.x, pelota.y = 325, 40
    pelota.lanzar(Lado.DERECHA, 0, 400)
    for _ in range(10):
        partida.actualizar(DT, QUIETOS)
    assert pelota.vy > 0


def test_ni_a_maxima_velocidad_atraviesa_la_paleta(partida):
    pelota = partida.pelota
    for inicio in range(0, 60):
        pelota.x, pelota.y = 200 + inicio / 4, 0
        pelota.lanzar(Lado.DERECHA, 0, pelota.VELOCIDAD_MAXIMA)
        for _ in range(30):
            partida.actualizar(DT, QUIETOS)
        assert pelota.vx < 0


def test_punto_y_saque_hacia_quien_lo_perdio(partida):
    partida.pelota.x, partida.pelota.vx = ANCHO / 2 + 20, 300
    partida.actualizar(DT, QUIETOS)
    assert partida.puntos == {Lado.IZQUIERDA: 1, Lado.DERECHA: 0}
    assert partida.pelota.x == 0
    assert partida.pelota.vx > 0
    assert partida.espera > 0


def test_termina_y_se_puede_reiniciar(partida):
    partida.puntos[Lado.IZQUIERDA] = PUNTOS_PARA_GANAR - 1
    partida.pelota.x, partida.pelota.vx = ANCHO / 2 + 20, 300
    partida.actualizar(DT, QUIETOS)
    assert partida.estado is Estado.FIN
    assert partida.ganador is Lado.IZQUIERDA
    partida.pulsar_espacio()
    assert partida.estado is Estado.JUGANDO
    assert partida.ganador is None


def test_en_pausa_nada_se_mueve(partida):
    partida.pulsar_espacio()
    antes = (partida.pelota.x, partida.pelota.y)
    partida.actualizar(DT, dict.fromkeys(Lado, 1.0))
    assert (partida.pelota.x, partida.pelota.y) == antes
    assert partida.paletas[Lado.DERECHA].y == 0


@pytest.mark.parametrize("semilla", range(5))
def test_partida_completa_entre_dos_computadoras(semilla):
    partida = Partida(azar=random.Random(semilla))
    partida.pulsar_espacio()
    controles = {lado: computadora(lado) for lado in Lado}
    for _ in range(120 * 60 * 30):  # Como máximo, 30 minutos de juego.
        partida.actualizar(DT, {lado: c(partida) for lado, c in controles.items()})
        assert abs(partida.pelota.y) <= ALTO / 2
        assert math.isfinite(partida.pelota.x)
        if partida.estado is Estado.FIN:
            break
    assert partida.ganador
