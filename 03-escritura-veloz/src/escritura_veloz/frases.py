"""Las frases de la prueba y la forma de elegirlas."""

import random

FRASES = (
    "La práctica constante vale más que el talento que nunca se usa.",
    "Un buen programa se lee como una historia corta y bien contada.",
    "El café de la mañana sabe mejor cuando no hay prisa por salir.",
    "Las montañas del Cauca amanecen cubiertas por una niebla suave.",
    "Primero haz que funcione, luego haz que se entienda y al final que sea rápido.",
    "Cada error que corriges hoy es una pregunta menos para mañana.",
    "Quien escribe pruebas duerme tranquilo antes de publicar un cambio.",
    "El tren salió a las ocho, pero nadie en la estación miró el reloj.",
)


def elegir_frase(azar: random.Random, anterior: str | None = None) -> str:
    """Elige una frase al azar, distinta de la anterior."""
    return azar.choice([frase for frase in FRASES if frase != anterior])
