"""Divide un texto largo en fragmentos sin cortar frases."""

import re
from collections.abc import Iterator

# Un espacio que viene justo después de un signo de cierre, o un salto de párrafo.
_FIN_DE_FRASE = re.compile(r"(?<=[.!?…])\s+|\n+")


def _frases(texto: str, maximo: int) -> Iterator[str]:
    """Produce las frases una por una. Si una supera el máximo, la corta por palabras."""
    for frase in _FIN_DE_FRASE.split(texto):
        frase = " ".join(frase.split())
        while len(frase) > maximo:
            corte = frase.rfind(" ", 0, maximo + 1)
            if corte <= 0:
                corte = maximo
            yield frase[:corte]
            frase = frase[corte:].lstrip()
        if frase:
            yield frase


def dividir(texto: str, maximo: int = 1000) -> Iterator[str]:
    """Agrupa frases completas en fragmentos de hasta `maximo` caracteres."""
    if maximo < 1:
        raise ValueError("maximo debe ser mayor que cero")

    actual = ""
    for frase in _frases(texto, maximo):
        candidato = f"{actual} {frase}" if actual else frase
        if len(candidato) <= maximo:
            actual = candidato
        else:
            yield actual
            actual = frase
    if actual:
        yield actual
