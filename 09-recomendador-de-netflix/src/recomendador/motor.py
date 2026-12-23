"""El motor: combina varias características para decidir qué recomendar."""

from collections.abc import Callable, Sequence
from dataclasses import dataclass
from difflib import get_close_matches

import numpy as np
import pandas as pd

from recomendador.indice import Indice
from recomendador.texto import raices, separar_lista, simplificar


@dataclass(frozen=True, slots=True)
class Caracteristica:
    columna: str
    peso: float
    extraer: Callable[[str], Sequence[str]]
    motivo: str = ""  # Cómo explicarle a la persona que esto coincide.


CARACTERISTICAS = (
    Caracteristica("generos", 0.35, separar_lista, "géneros"),
    Caracteristica("descripcion", 0.25, raices),
    Caracteristica("reparto", 0.15, separar_lista, "reparto"),
    Caracteristica("director", 0.15, separar_lista, "dirección"),
    Caracteristica("pais", 0.05, separar_lista, "país"),
    Caracteristica("clasificacion", 0.05, separar_lista),
)


@dataclass(frozen=True, slots=True)
class Recomendacion:
    titulo: str
    tipo: str
    nota: str
    similitud: float
    motivos: tuple[str, ...]


class Motor:
    def __init__(
        self,
        catalogo: pd.DataFrame,
        caracteristicas: Sequence[Caracteristica] = CARACTERISTICAS,
    ) -> None:
        self.catalogo = catalogo
        self.caracteristicas = caracteristicas
        self._indices = {
            c.columna: Indice(c.extraer(texto) for texto in catalogo[c.columna])
            for c in caracteristicas
        }
        # Si dos títulos se llaman igual, queda el primero.
        self._filas: dict[str, int] = {}
        for fila, titulo in enumerate(catalogo["titulo"]):
            self._filas.setdefault(simplificar(titulo), fila)

    def buscar(self, consulta: str, maximo: int = 5) -> list[str]:
        """Títulos que podrían ser el que se escribió, del más al menos probable."""
        consulta = simplificar(consulta)
        if not consulta:
            return []
        if consulta in self._filas:
            claves = [consulta]
        else:
            claves = sorted((t for t in self._filas if consulta in t), key=len)
            # Si nada lo contiene, quizás hay un error de escritura.
            claves = claves or get_close_matches(consulta, self._filas, maximo, 0.6)
        titulos = self.catalogo["titulo"]
        return [str(titulos.iloc[self._filas[clave]]) for clave in claves[:maximo]]

    def recomendar(self, titulo: str, cantidad: int = 10) -> list[Recomendacion]:
        """Recibe un título exacto, como los que devuelve `buscar`."""
        fila = self._filas.get(simplificar(titulo))
        if fila is None:
            raise KeyError(titulo)

        puntajes = np.zeros(len(self.catalogo))
        for c in self.caracteristicas:
            puntajes += c.peso * self._indices[c.columna].similitudes(fila)
        puntajes[fila] = -1  # No tiene sentido recomendar el mismo título.

        # El menos ordena de mayor a menor; stable respeta el orden original en empates.
        mejores = np.argsort(-puntajes, kind="stable")[:cantidad]
        return [
            self._describir(fila, int(otra), float(puntajes[otra]))
            for otra in mejores
            if puntajes[otra] > 0
        ]

    def _describir(self, fila: int, otra: int, similitud: float) -> Recomendacion:
        original, parecida = self.catalogo.iloc[fila], self.catalogo.iloc[otra]
        motivos = []
        for c in self.caracteristicas:
            del_original = set(c.extraer(original[c.columna]))
            # Se recorre el texto sin simplificar, para mostrar los nombres con tildes.
            comunes = [
                parte.strip() for parte in parecida[c.columna].split(",")
                if simplificar(parte) in del_original
            ]
            if c.motivo and comunes:
                motivos.append(f"{c.motivo}: {', '.join(comunes)}")
        return Recomendacion(
            titulo=parecida["titulo"],
            tipo=parecida["tipo"],
            nota=parecida["nota"],
            similitud=similitud,
            motivos=tuple(motivos),
        )
