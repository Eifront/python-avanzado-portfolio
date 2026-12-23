"""Las reglas de la prueba: tiempo, aciertos y velocidad. No sabe nada de ventanas."""

import unicodedata
from collections.abc import Callable, Iterator
from dataclasses import dataclass, field
from enum import Enum
from itertools import zip_longest
from timeit import default_timer

LETRAS_POR_PALABRA = 5  # Convención usual para comparar textos distintos.


class Marca(Enum):
    PENDIENTE = "pendiente"
    CORRECTA = "correcta"
    ERRONEA = "erronea"


@dataclass(slots=True)
class Sesion:
    frase: str
    reloj: Callable[[], float] = default_timer
    escrito: str = field(default="", init=False)
    _inicio: float | None = field(default=None, init=False)
    _fin: float | None = field(default=None, init=False)
    _tecleadas: int = field(default=0, init=False)
    _acertadas: int = field(default=0, init=False)

    @property
    def terminada(self) -> bool:
        return self._fin is not None

    @property
    def segundos(self) -> float:
        if self._inicio is None:
            return 0.0
        fin = self.reloj() if self._fin is None else self._fin
        return fin - self._inicio

    @property
    def palabras_por_minuto(self) -> float:
        """Solo cuentan las letras que quedaron bien."""
        if self.segundos <= 0:
            return 0.0
        correctas = sum(marca is Marca.CORRECTA for marca in self.marcas())
        return correctas / LETRAS_POR_PALABRA / (self.segundos / 60)

    @property
    def precision(self) -> float:
        """Porcentaje de teclas acertadas. Un error corregido también cuenta."""
        return 100 * self._acertadas / self._tecleadas if self._tecleadas else 100.0

    def marcas(self) -> Iterator[Marca]:
        """Produce una marca por cada letra de la frase."""
        for esperada, escrita in zip_longest(self.frase, self.escrito):
            if escrita is None:
                yield Marca.PENDIENTE
            else:
                yield Marca.CORRECTA if escrita == esperada else Marca.ERRONEA

    def actualizar(self, texto: str) -> None:
        """Recibe todo lo escrito hasta ahora. La primera letra pone a correr el reloj."""
        if self.terminada:
            return
        # "á" se puede guardar como una letra o como dos (a + tilde). NFC la deja en una.
        texto = unicodedata.normalize("NFC", texto)[: len(self.frase)]
        if texto and self._inicio is None:
            self._inicio = self.reloj()

        nuevas = range(len(self.escrito), len(texto))  # Vacío si se borró algo.
        self._tecleadas += len(nuevas)
        self._acertadas += sum(texto[i] == self.frase[i] for i in nuevas)
        self.escrito = texto

        if len(texto) == len(self.frase):
            self._fin = self.reloj()
