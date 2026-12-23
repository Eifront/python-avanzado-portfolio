"""Las reglas del juego. Este módulo no dibuja nada ni sabe que existe una ventana.

El punto (0, 0) es el centro de la cancha. Las distancias van en píxeles y el tiempo,
en segundos.
"""

import math
import random
from dataclasses import dataclass, field
from enum import Enum, auto
from typing import ClassVar

ANCHO = 800
ALTO = 600
PUNTOS_PARA_GANAR = 5
PAUSA_ANTES_DEL_SAQUE = 1.0


class Lado(Enum):
    """Su valor es la dirección horizontal hacia ese lado."""

    IZQUIERDA = -1
    DERECHA = 1

    @property
    def rival(self) -> "Lado":
        return Lado(-self.value)


class Estado(Enum):
    INICIO = auto()
    JUGANDO = auto()
    PAUSA = auto()
    FIN = auto()


@dataclass(slots=True)
class Paleta:
    lado: Lado
    y: float = 0.0
    ancho: float = 20.0
    alto: float = 100.0
    velocidad: float = 420.0

    @property
    def x(self) -> float:
        return self.lado.value * (ANCHO / 2 - 50)

    def mover(self, direccion: float, dt: float) -> None:
        """`direccion` va de -1 (abajo) a 1 (arriba). La paleta no sale de la cancha."""
        limite = (ALTO - self.alto) / 2
        nueva_y = self.y + direccion * self.velocidad * dt
        self.y = max(-limite, min(limite, nueva_y))


@dataclass(slots=True)
class Pelota:
    x: float = 0.0
    y: float = 0.0
    vx: float = 0.0
    vy: float = 0.0
    radio: float = 10.0

    VELOCIDAD_INICIAL: ClassVar[float] = 380.0
    VELOCIDAD_MAXIMA: ClassVar[float] = 900.0
    ACELERACION: ClassVar[float] = 1.06
    ANGULO_MAXIMO: ClassVar[float] = math.radians(55)

    @property
    def rapidez(self) -> float:
        return math.hypot(self.vx, self.vy)

    def avanzar(self, dt: float) -> None:
        self.x += self.vx * dt
        self.y += self.vy * dt

    def lanzar(self, lado: Lado, angulo: float, rapidez: float) -> None:
        self.vx = lado.value * rapidez * math.cos(angulo)
        self.vy = rapidez * math.sin(angulo)

    def toca(self, paleta: Paleta) -> bool:
        """Compara el círculo con el punto del rectángulo que le queda más cerca."""
        medio_ancho, medio_alto = paleta.ancho / 2, paleta.alto / 2
        cerca_x = max(paleta.x - medio_ancho, min(self.x, paleta.x + medio_ancho))
        cerca_y = max(paleta.y - medio_alto, min(self.y, paleta.y + medio_alto))
        return math.hypot(self.x - cerca_x, self.y - cerca_y) <= self.radio


@dataclass(slots=True)
class Partida:
    azar: random.Random = field(default_factory=random.Random)
    estado: Estado = Estado.INICIO
    pelota: Pelota = field(default_factory=Pelota)
    paletas: dict[Lado, Paleta] = field(
        default_factory=lambda: {lado: Paleta(lado) for lado in Lado}
    )
    puntos: dict[Lado, int] = field(default_factory=lambda: dict.fromkeys(Lado, 0))
    espera: float = 0.0

    @property
    def ganador(self) -> Lado | None:
        for lado, puntos in self.puntos.items():
            if puntos >= PUNTOS_PARA_GANAR:
                return lado
        return None

    def pulsar_espacio(self) -> None:
        """La misma tecla empieza, pausa, continúa o reinicia, según el estado."""
        match self.estado:
            case Estado.JUGANDO:
                self.estado = Estado.PAUSA
            case Estado.PAUSA:
                self.estado = Estado.JUGANDO
            case Estado.INICIO | Estado.FIN:
                self._empezar()

    def actualizar(self, dt: float, direcciones: dict[Lado, float]) -> None:
        """Avanza el juego `dt` segundos."""
        if self.estado is not Estado.JUGANDO:
            return

        for lado, paleta in self.paletas.items():
            paleta.mover(direcciones[lado], dt)

        if self.espera > 0:
            self.espera -= dt
            return

        self.pelota.avanzar(dt)
        self._rebotar_en_bordes()
        self._rebotar_en_paletas()
        self._revisar_punto()

    def _empezar(self) -> None:
        self.puntos = dict.fromkeys(Lado, 0)
        for paleta in self.paletas.values():
            paleta.y = 0.0
        self.estado = Estado.JUGANDO
        self._sacar(self.azar.choice(list(Lado)))

    def _sacar(self, hacia: Lado) -> None:
        self.pelota.x = self.pelota.y = 0.0
        angulo = math.radians(self.azar.uniform(-30, 30))
        self.pelota.lanzar(hacia, angulo, Pelota.VELOCIDAD_INICIAL)
        self.espera = PAUSA_ANTES_DEL_SAQUE

    def _rebotar_en_bordes(self) -> None:
        pelota = self.pelota
        limite = ALTO / 2 - pelota.radio
        if abs(pelota.y) > limite:
            pelota.y = math.copysign(limite, pelota.y)
            # Siempre hacia adentro. Con vy = -vy podría quedarse pegada al borde.
            pelota.vy = -math.copysign(pelota.vy, pelota.y)

    def _rebotar_en_paletas(self) -> None:
        pelota = self.pelota
        for lado, paleta in self.paletas.items():
            se_acerca = pelota.vx * lado.value > 0
            if se_acerca and pelota.toca(paleta):
                # -1: extremo inferior de la paleta. 0: centro. 1: extremo superior.
                golpe = (pelota.y - paleta.y) / (paleta.alto / 2)
                golpe = max(-1.0, min(1.0, golpe))
                rapidez = min(
                    pelota.rapidez * Pelota.ACELERACION, Pelota.VELOCIDAD_MAXIMA
                )
                pelota.lanzar(lado.rival, golpe * Pelota.ANGULO_MAXIMO, rapidez)

    def _revisar_punto(self) -> None:
        if abs(self.pelota.x) <= ANCHO / 2 + self.pelota.radio:
            return
        perdedor = Lado.DERECHA if self.pelota.x > 0 else Lado.IZQUIERDA
        self.puntos[perdedor.rival] += 1
        self._sacar(perdedor)
        if self.ganador:
            self.estado = Estado.FIN
