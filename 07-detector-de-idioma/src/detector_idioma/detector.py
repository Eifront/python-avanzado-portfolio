"""Una capa delgada sobre langdetect: la vuelve predecible y fácil de usar."""

from functools import lru_cache
from typing import NamedTuple

from langdetect import DetectorFactory, LangDetectException, detect_langs

from detector_idioma.idiomas import NOMBRES

# langdetect usa números al azar. Con una semilla fija, siempre responde lo mismo.
DetectorFactory.seed = 0

LETRAS_PARA_CONFIAR = 20
PROBABILIDAD_PARA_CONFIAR = 0.9


class Deteccion(NamedTuple):
    codigo: str
    probabilidad: float  # De 0 a 1.

    @property
    def idioma(self) -> str:
        return NOMBRES.get(self.codigo, self.codigo)


@lru_cache(maxsize=256)
def detectar(texto: str) -> tuple[Deteccion, ...]:
    """Idiomas posibles, del más al menos probable. Vacío si no hay nada que analizar."""
    try:
        encontrados = detect_langs(texto)
    except LangDetectException:  # Por ejemplo, si solo hay números o signos.
        return ()
    return tuple(Deteccion(uno.lang, uno.prob) for uno in encontrados)


def es_confiable(texto: str, detecciones: tuple[Deteccion, ...]) -> bool:
    """Con pocas letras, langdetect se equivoca aunque diga estar muy seguro."""
    letras = sum(caracter.isalpha() for caracter in texto)
    return (
        bool(detecciones)
        and letras >= LETRAS_PARA_CONFIAR
        and detecciones[0].probabilidad >= PROBABILIDAD_PARA_CONFIAR
    )
