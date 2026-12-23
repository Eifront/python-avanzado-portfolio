"""Convierte el tiempo real, que es irregular, en pasos de duración fija."""

from collections.abc import Iterator


class RelojDePasoFijo:
    def __init__(self, paso: float = 1 / 120, maximo: float = 0.1) -> None:
        self.paso = paso
        self.maximo = maximo
        self._acumulado = 0.0

    def avanzar(self, transcurrido: float) -> Iterator[float]:
        """Produce un `paso` por cada tramo completo de tiempo y guarda lo que sobra."""
        # Si la ventana se congela un segundo, no intentamos recuperarlo de golpe.
        self._acumulado += min(transcurrido, self.maximo)
        while self._acumulado >= self.paso:
            self._acumulado -= self.paso
            yield self.paso
