"""El estado de la partida, separado de cómo se dibuja."""

import random
from collections.abc import Generator
from enum import Enum, auto

from sudoku_visual.generador import generar
from sudoku_visual.resolutor import Paso, explorar, resolver
from sudoku_visual.tablero import LADO, VACIA, Tablero


class Estado(Enum):
    JUGANDO = auto()
    RESOLVIENDO = auto()
    RESUELTO = auto()


class Juego:
    def __init__(
        self, azar: random.Random | None = None, tablero: Tablero | None = None
    ) -> None:
        self.azar = azar or random.Random()
        self.mensaje = ""
        self._empezar(tablero or generar(self.azar))

    def _empezar(self, tablero: Tablero) -> None:
        self.original = tablero
        self.tablero = tablero.copiar()
        self.seleccionada = 0
        self.estado = Estado.JUGANDO
        self.pasos = 0
        self._exploracion: Generator[Paso, None, bool] | None = None
        self.mensaje = "Escribe con el teclado o deja que se resuelva solo."

    def nuevo(self) -> None:
        self._empezar(generar(self.azar))

    def reiniciar(self) -> None:
        self._empezar(self.original)

    def es_pista(self, casilla: int) -> bool:
        return self.original[casilla] != VACIA

    def mover(self, filas: int, columnas: int) -> None:
        fila, columna = divmod(self.seleccionada, LADO)
        self.seleccionada = (fila + filas) % LADO * LADO + (columna + columnas) % LADO

    def escribir(self, valor: int) -> None:
        if self.estado is Estado.JUGANDO and not self.es_pista(self.seleccionada):
            self.tablero[self.seleccionada] = valor
            if self.tablero.resuelto:
                self.estado = Estado.RESUELTO
                self.mensaje = "¡Lo resolviste!"

    def resolver_animado(self) -> None:
        """Prepara el algoritmo. No calcula nada hasta que se llame a `avanzar`."""
        if self.estado is Estado.JUGANDO:
            self.tablero = self.original.copiar()
            self.pasos = 0
            self._exploracion = explorar(self.tablero)
            self.estado = Estado.RESOLVIENDO

    def avanzar(self, cantidad: int) -> None:
        """Ejecuta unos cuantos pasos del algoritmo y se detiene donde quedó."""
        if self._exploracion is None:
            return
        for _ in range(cantidad):
            try:
                paso = next(self._exploracion)
            except StopIteration as final:
                self._exploracion = None
                self._terminar(con_solucion=final.value)
                return
            self.pasos += 1
            self.seleccionada = paso.casilla
        self.mensaje = f"Buscando... {self.pasos} pasos"

    def resolver_ya(self) -> None:
        if self.estado is Estado.RESUELTO:
            return
        self._exploracion = None
        self.pasos = 0
        solucion = resolver(self.original)
        if solucion:
            self.tablero = solucion
        self._terminar(con_solucion=solucion is not None)

    def _terminar(self, *, con_solucion: bool) -> None:
        self.estado = Estado.RESUELTO if con_solucion else Estado.JUGANDO
        en_pasos = f" en {self.pasos} pasos" if self.pasos else ""
        self.mensaje = (
            f"Resuelto{en_pasos}." if con_solucion else "Este sudoku no tiene solución."
        )
