import pytest

from pong.cli import crear_controles
from pong.controles import computadora, teclado
from pong.modelo import Lado, Partida
from pong.reloj import RelojDePasoFijo


@pytest.mark.parametrize(
    ("teclas", "esperado"),
    [(set(), 0), ({"w"}, 1), ({"s"}, -1), ({"w", "s"}, 0), ({"Up"}, 0)],
)
def test_teclado(teclas, esperado):
    assert teclado(teclas, "w", "s")(Partida()) == esperado


def test_el_teclado_ve_los_cambios_posteriores():
    teclas = set()
    control = teclado(teclas, "w", "s")
    teclas.add("w")
    assert control(Partida()) == 1


def test_la_computadora_persigue_la_pelota():
    partida = Partida()
    partida.pelota.y, partida.pelota.vx = 200, -300
    control = computadora(Lado.IZQUIERDA)
    assert control(partida) > 0
    partida.pelota.y = -200
    assert control(partida) < 0
    partida.pelota.y = 5
    assert control(partida) == 0


def test_con_un_jugador_w_no_mueve_a_la_computadora():
    teclas = {"w"}
    assert crear_controles(1, teclas)[Lado.IZQUIERDA](Partida()) == 0
    assert crear_controles(2, teclas)[Lado.IZQUIERDA](Partida()) == 1


def test_reloj_guarda_el_tiempo_que_sobra():
    reloj = RelojDePasoFijo(paso=0.01)
    assert len(list(reloj.avanzar(0.025))) == 2
    assert len(list(reloj.avanzar(0.006))) == 1


def test_reloj_no_recupera_congelamientos():
    assert len(list(RelojDePasoFijo(paso=0.01, maximo=0.05).avanzar(60))) <= 5
