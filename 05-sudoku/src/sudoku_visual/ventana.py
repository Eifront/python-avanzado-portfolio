"""Dibuja el juego con pygame y traduce teclas y clics en acciones."""

from collections.abc import Callable

import pygame

from sudoku_visual.juego import Estado, Juego
from sudoku_visual.tablero import CASILLAS, LADO, VACIA, VECINAS

CELDA = 60
MARGEN = 30
TAMANO = CELDA * LADO
ANCHO = TAMANO + MARGEN * 2
ALTO = ANCHO + 110
CUADROS_POR_SEGUNDO = 60
CUADROS_POR_PASO = 6

FONDO = "#10131a"
PANEL = "#1b2030"
VECINA = "#181d2a"
SELECCION = "#33415c"
LINEA = "#3a4152"
CLARO = "#f2f4f8"
TENUE = "#8a93a8"
ACENTO = "#4cc9f0"
ERROR = "#ff8fa3"

MOVIMIENTOS = {
    pygame.K_UP: (-1, 0),
    pygame.K_DOWN: (1, 0),
    pygame.K_LEFT: (0, -1),
    pygame.K_RIGHT: (0, 1),
}


class Ventana:
    def __init__(self, juego: Juego) -> None:
        pygame.display.init()
        pygame.font.init()
        pygame.display.set_caption("Sudoku")
        self.juego = juego
        self.pantalla = pygame.display.set_mode((ANCHO, ALTO))
        self.reloj = pygame.time.Clock()
        self.fuente_numeros = pygame.font.Font(None, 44)
        self.fuente_textos = pygame.font.Font(None, 24)
        acciones: list[tuple[str, Callable[[], None]]] = [
            ("Resolver paso a paso", juego.resolver_animado),
            ("Resolver ya", juego.resolver_ya),
            ("Reiniciar", juego.reiniciar),
            ("Nuevo", juego.nuevo),
        ]
        self.botones = self._ubicar_botones(acciones)

    def iniciar(self) -> None:
        cuadro = 0
        while self.atender_eventos():
            cuadro += 1
            if cuadro % CUADROS_POR_PASO == 0:
                # Empieza despacio, para poder seguirlo, y luego va acelerando.
                self.juego.avanzar(1 + self.juego.pasos // 60)
            self.dibujar()
            pygame.display.flip()
            self.reloj.tick(CUADROS_POR_SEGUNDO)
        pygame.quit()

    def atender_eventos(self) -> bool:
        """Devuelve False cuando hay que cerrar."""
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                return False
            if evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_ESCAPE:
                    return False
                self._al_pulsar_tecla(evento)
            elif evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
                self._al_hacer_clic(evento.pos)
        return True

    def _al_pulsar_tecla(self, evento: pygame.event.Event) -> None:
        if evento.key in MOVIMIENTOS:
            self.juego.mover(*MOVIMIENTOS[evento.key])
        elif evento.key in (pygame.K_BACKSPACE, pygame.K_DELETE):
            self.juego.escribir(VACIA)
        elif evento.unicode and evento.unicode in "123456789":
            self.juego.escribir(int(evento.unicode))

    def _al_hacer_clic(self, posicion: tuple[int, int]) -> None:
        for zona, _, accion in self.botones:
            if zona.collidepoint(posicion):
                accion()
                return
        columna, fila = ((p - MARGEN) // CELDA for p in posicion)
        if 0 <= fila < LADO and 0 <= columna < LADO:
            self.juego.seleccionada = fila * LADO + columna

    def dibujar(self) -> None:
        self.pantalla.fill(FONDO)
        conflictos = set(self.juego.tablero.conflictos())
        for casilla in range(CASILLAS):
            self._dibujar_casilla(casilla, en_conflicto=casilla in conflictos)
        for i in range(LADO + 1):
            grosor, color = (3, TENUE) if i % 3 == 0 else (1, LINEA)
            p = MARGEN + i * CELDA
            fin = MARGEN + TAMANO
            pygame.draw.line(self.pantalla, color, (p, MARGEN), (p, fin), grosor)
            pygame.draw.line(self.pantalla, color, (MARGEN, p), (fin, p), grosor)

        mensaje = self.fuente_textos.render(self.juego.mensaje, True, CLARO)
        self.pantalla.blit(mensaje, (MARGEN, MARGEN + TAMANO + 18))
        for zona, texto, _ in self.botones:
            encima = zona.collidepoint(pygame.mouse.get_pos())
            color = SELECCION if encima else PANEL
            pygame.draw.rect(self.pantalla, color, zona, border_radius=8)
            imagen = self.fuente_textos.render(texto, True, CLARO)
            self.pantalla.blit(imagen, imagen.get_rect(center=zona.center))

    def _dibujar_casilla(self, casilla: int, *, en_conflicto: bool) -> None:
        fila, columna = divmod(casilla, LADO)
        zona = pygame.Rect(
            MARGEN + columna * CELDA, MARGEN + fila * CELDA, CELDA, CELDA
        )
        if casilla == self.juego.seleccionada:
            pygame.draw.rect(self.pantalla, SELECCION, zona)
        elif casilla in VECINAS[self.juego.seleccionada]:
            pygame.draw.rect(self.pantalla, VECINA, zona)

        if valor := self.juego.tablero[casilla]:
            color = CLARO if self.juego.es_pista(casilla) else ACENTO
            if en_conflicto and self.juego.estado is not Estado.RESOLVIENDO:
                color = ERROR
            imagen = self.fuente_numeros.render(str(valor), True, color)
            self.pantalla.blit(imagen, imagen.get_rect(center=zona.center))

    def _ubicar_botones(
        self, acciones: list[tuple[str, Callable[[], None]]]
    ) -> list[tuple[pygame.Rect, str, Callable[[], None]]]:
        separacion = 10
        textos = [self.fuente_textos.size(texto)[0] for texto, _ in acciones]
        # Lo que sobra después de los textos se reparte por igual entre los botones.
        sobrante = TAMANO - sum(textos) - separacion * (len(acciones) - 1)
        relleno = sobrante // len(acciones)
        botones = []
        x = MARGEN
        for (texto, accion), ancho in zip(acciones, textos, strict=True):
            zona = pygame.Rect(x, MARGEN + TAMANO + 52, ancho + relleno, 42)
            botones.append((zona, texto, accion))
            x = zona.right + separacion
        return botones
