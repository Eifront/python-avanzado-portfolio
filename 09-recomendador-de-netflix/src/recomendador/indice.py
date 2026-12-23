"""Mide el parecido entre textos con TF-IDF y similitud del coseno, usando numpy."""

import math
from collections import Counter, defaultdict
from collections.abc import Iterable, Sequence

import numpy as np
from numpy.typing import NDArray

Vector = NDArray[np.float64]


class Indice:
    """Guarda, para cada pieza, en qué títulos aparece y cuánto pesa en cada uno.

    Es un índice invertido, como el del final de un libro. Una tabla completa de títulos
    por palabras sería casi toda ceros y ocuparía muchísima memoria.
    """

    def __init__(self, documentos: Iterable[Sequence[str]]) -> None:
        conteos = [Counter(piezas) for piezas in documentos]
        self.total = len(conteos)
        apariciones = Counter(pieza for conteo in conteos for pieza in conteo)
        # Compartir algo raro (un director) dice más que compartir algo común (un país).
        rareza = {
            pieza: math.log((1 + self.total) / (1 + veces)) + 1
            for pieza, veces in apariciones.items()
        }

        self._pesos: list[dict[str, float]] = []
        posiciones: defaultdict[str, list[int]] = defaultdict(list)
        valores: defaultdict[str, list[float]] = defaultdict(list)
        for fila, conteo in enumerate(conteos):
            pesos = {pieza: veces * rareza[pieza] for pieza, veces in conteo.items()}
            # Se divide por la longitud para que un texto largo no gane solo por serlo.
            longitud = math.sqrt(sum(peso**2 for peso in pesos.values()))
            pesos = {pieza: peso / longitud for pieza, peso in pesos.items()}
            self._pesos.append(pesos)
            for pieza, peso in pesos.items():
                posiciones[pieza].append(fila)
                valores[pieza].append(peso)
        self._entradas = {
            pieza: (np.array(posiciones[pieza]), np.array(valores[pieza]))
            for pieza in posiciones
        }

    def similitudes(self, fila: int) -> Vector:
        """Parecido de un título con todos los demás, de 0 a 1."""
        resultado = np.zeros(self.total)
        for pieza, peso in self._pesos[fila].items():
            filas, pesos = self._entradas[pieza]
            resultado[filas] += peso * pesos  # numpy opera todas las filas a la vez.
        return resultado
