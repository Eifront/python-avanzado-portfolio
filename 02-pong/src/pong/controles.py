"""Quién mueve cada paleta: una persona o la computadora.

Un control es cualquier cosa que se pueda llamar con la partida y devuelva una
dirección entre -1 (abajo) y 1 (arriba).
"""

from collections.abc import Callable, Set

from pong.modelo import Lado, Partida

Control = Callable[[Partida], float]


def teclado(presionadas: Set[str], arriba: str, abajo: str) -> Control:
    """Crea un control que mira qué teclas están presionadas en cada momento."""

    def control(partida: Partida) -> float:
        # True vale 1 y False vale 0: si están las dos, se anulan.
        return float((arriba in presionadas) - (abajo in presionadas))

    return control


def computadora(lado: Lado, habilidad: float = 0.75) -> Control:
    """Crea un control que persigue la pelota. `habilidad` va de 0 a 1."""

    def control(partida: Partida) -> float:
        pelota, paleta = partida.pelota, partida.paletas[lado]
        viene_hacia_mi = pelota.vx * lado.value > 0
        distancia = (pelota.y if viene_hacia_mi else 0.0) - paleta.y
        if abs(distancia) < paleta.alto / 5:
            return 0.0  # Ya está bastante cerca; así no tiembla.
        return habilidad if distancia > 0 else -habilidad

    return control
