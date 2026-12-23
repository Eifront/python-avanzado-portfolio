"""Convierte texto en piezas que se pueden comparar."""

import re
import unicodedata

from nltk.stem.snowball import SnowballStemmer
from nltk.tokenize import RegexpTokenizer

_palabras = RegexpTokenizer(r"[a-z0-9]+")
_raiz = SnowballStemmer("english")  # El catálogo de Netflix está en inglés.

# Palabras tan comunes que no dicen nada sobre la historia.
_VACIAS = frozenset(
    "a about after all an and are as at be been before but by for from has have he her "
    "his in into is it its must of on one or she that the their them they this through "
    "to two when where while who whose will with".split()
)


def simplificar(texto: str) -> str:
    """'  La Casa del RÍO ' -> 'la casa del rio'"""
    sin_tildes = unicodedata.normalize("NFKD", texto)
    limpio = "".join(letra for letra in sin_tildes if not unicodedata.combining(letra))
    return " ".join(limpio.casefold().split())


def separar_lista(texto: str) -> list[str]:
    """'Dramas, Comedies' -> ['dramas', 'comedies']"""
    return [simplificar(parte) for parte in re.split(r",", texto) if parte.strip()]


def raices(texto: str) -> list[str]:
    """Palabras reducidas a su raíz: 'detectives' y 'detective' quedan iguales."""
    palabras = _palabras.tokenize(simplificar(texto))
    return [_raiz.stem(palabra) for palabra in palabras if palabra not in _VACIAS]
