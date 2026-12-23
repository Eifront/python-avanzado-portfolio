"""Dibuja la partida con turtle y escucha el teclado."""

import time
import turtle
from functools import partial

from pong.controles import Control
from pong.modelo import ALTO, ANCHO, Estado, Lado, Partida
from pong.reloj import RelojDePasoFijo

FONDO = "#10131a"
CLARO = "#f2f4f8"
TENUE = "#3a4152"
COLORES = {Lado.IZQUIERDA: "#4cc9f0", Lado.DERECHA: "#ff8fa3"}
LADO_BASE = 20  # Las figuras de turtle miden 20 x 20 píxeles.
MILISEGUNDOS_POR_CUADRO = 16


def _crear_figura(forma: str, color: str, ancho: float, alto: float) -> turtle.Turtle:
    figura = turtle.Turtle(shape=forma)
    figura.penup()
    figura.color(color)
    figura.shapesize(alto / LADO_BASE, ancho / LADO_BASE)
    return figura


def _crear_lapiz(color: str) -> turtle.Turtle:
    lapiz = turtle.Turtle(visible=False)
    lapiz.penup()
    lapiz.color(color)
    return lapiz


class Pantalla:
    def __init__(
        self, partida: Partida, controles: dict[Lado, Control], teclas: set[str]
    ) -> None:
        self.partida = partida
        self.controles = controles
        self.teclas = teclas
        self.reloj = RelojDePasoFijo()
        self.ultimo_instante = time.perf_counter()
        self.ultimo_texto: tuple[object, ...] = ()

        self.ventana = turtle.Screen()
        self.ventana.title("Pong")
        self.ventana.setup(ANCHO + 40, ALTO + 40)
        self.ventana.bgcolor(FONDO)
        self.ventana.tracer(0)  # Dibujamos nosotros cada cuadro, con update().

        self._dibujar_cancha()
        self.lapiz = _crear_lapiz(CLARO)
        self.paletas = {
            lado: _crear_figura("square", COLORES[lado], paleta.ancho, paleta.alto)
            for lado, paleta in partida.paletas.items()
        }
        diametro = partida.pelota.radio * 2
        self.pelota = _crear_figura("circle", CLARO, diametro, diametro)
        self._escuchar_teclado()

    def iniciar(self) -> None:
        self._cuadro()
        self.ventana.mainloop()

    def _cuadro(self) -> None:
        """Unas 60 veces por segundo: calcula, dibuja y se vuelve a programar."""
        ahora = time.perf_counter()
        for dt in self.reloj.avanzar(ahora - self.ultimo_instante):
            direcciones = {
                lado: control(self.partida) for lado, control in self.controles.items()
            }
            self.partida.actualizar(dt, direcciones)
        self.ultimo_instante = ahora

        self._dibujar()
        self.ventana.ontimer(self._cuadro, MILISEGUNDOS_POR_CUADRO)

    def _dibujar(self) -> None:
        self.pelota.goto(self.partida.pelota.x, self.partida.pelota.y)
        for lado, figura in self.paletas.items():
            paleta = self.partida.paletas[lado]
            figura.goto(paleta.x, paleta.y)
        self._dibujar_textos()
        self.ventana.update()

    def _dibujar_textos(self) -> None:
        # Escribir texto es lento, así que solo se repite cuando algo cambió.
        actual = (self.partida.estado, *self.partida.puntos.values())
        if actual == self.ultimo_texto:
            return
        self.ultimo_texto = actual

        self.lapiz.clear()
        for lado, puntos in self.partida.puntos.items():
            self._escribir(lado.value * 90, ALTO / 2 - 80, str(puntos), 44)
        if mensaje := self._mensaje():
            self._escribir(0, 60, mensaje, 24)
            self._escribir(0, -90, "Espacio: jugar o pausar   ·   Esc: salir", 14)

    def _mensaje(self) -> str:
        match self.partida.estado:
            case Estado.INICIO:
                return "Presiona espacio para empezar"
            case Estado.PAUSA:
                return "Pausa"
            case Estado.FIN if self.partida.ganador is Lado.IZQUIERDA:
                return "Gana el jugador de la izquierda"
            case Estado.FIN:
                return "Gana el jugador de la derecha"
            case _:
                return ""

    def _escribir(self, x: float, y: float, texto: str, tamano: int) -> None:
        self.lapiz.goto(x, y)
        self.lapiz.write(texto, align="center", font=("Arial", tamano, "bold"))

    def _dibujar_cancha(self) -> None:
        lapiz = _crear_lapiz(TENUE)
        lapiz.pensize(3)
        esquinas = [(-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1)]
        for x, y in esquinas:
            lapiz.goto(x * ANCHO / 2, y * ALTO / 2)
            lapiz.pendown()
        lapiz.penup()
        for y in range(-ALTO // 2 + 10, ALTO // 2, 30):
            lapiz.goto(0, y)
            lapiz.pendown()
            lapiz.goto(0, y + 15)
            lapiz.penup()

    def _escuchar_teclado(self) -> None:
        self.ventana.listen()
        for tecla in ("w", "s", "Up", "Down"):
            # Con Bloq Mayús activo, la tecla llega como "W" y no como "w".
            for variante in {tecla, tecla.upper() if len(tecla) == 1 else tecla}:
                # partial deja fija la tecla de esta vuelta. Un lambda usaría la última.
                self.ventana.onkeypress(partial(self.teclas.add, tecla), variante)
                self.ventana.onkeyrelease(partial(self.teclas.discard, tecla), variante)
        self.ventana.onkey(self.partida.pulsar_espacio, "space")
        self.ventana.onkey(self.ventana.bye, "Escape")
