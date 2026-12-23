import pytest
from test_resolutor import SOLUCION, SUDOKU

from sudoku_visual.juego import Estado, Juego
from sudoku_visual.tablero import Tablero


@pytest.fixture
def juego():
    return Juego(tablero=Tablero.desde_texto(SUDOKU))


def test_no_se_puede_borrar_una_pista(juego):
    juego.seleccionada = 0
    juego.escribir(0)
    assert juego.tablero[0] == 5


def test_la_seleccion_da_la_vuelta(juego):
    juego.mover(-1, -1)
    assert juego.seleccionada == 80


def test_completar_a_mano(juego):
    for casilla, valor in enumerate(Tablero.desde_texto(SOLUCION).valores):
        juego.seleccionada = casilla
        juego.escribir(valor)
    assert juego.estado is Estado.RESUELTO


def test_animacion_por_partes(juego):
    juego.resolver_animado()
    juego.avanzar(1)
    assert juego.pasos == 1
    assert juego.estado is Estado.RESOLVIENDO
    juego.avanzar(1_000_000)
    assert juego.tablero == Tablero.desde_texto(SOLUCION)
    assert juego.estado is Estado.RESUELTO


def test_resolver_ya_ignora_los_errores_de_la_persona(juego):
    juego.seleccionada = 2
    juego.escribir(5)
    juego.resolver_ya()
    assert juego.tablero == Tablero.desde_texto(SOLUCION)


def test_informa_si_no_tiene_solucion():
    juego = Juego(tablero=Tablero.desde_texto("55" + "0" * 79))
    juego.resolver_ya()
    assert "no tiene solución" in juego.mensaje


def test_ventana_sin_pantalla(juego, monkeypatch):
    """pygame puede dibujar en memoria, así que esto funciona en cualquier servidor."""
    monkeypatch.setenv("SDL_VIDEODRIVER", "dummy")
    import pygame

    from sudoku_visual.ventana import Ventana

    ventana = Ventana(juego)
    zona, texto, _ = ventana.botones[1]
    assert texto == "Resolver ya"
    pygame.event.post(
        pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=zona.center)
    )
    assert ventana.atender_eventos()
    ventana.dibujar()
    assert juego.estado is Estado.RESUELTO
    pygame.event.post(pygame.event.Event(pygame.QUIT))
    assert not ventana.atender_eventos()
    pygame.quit()
