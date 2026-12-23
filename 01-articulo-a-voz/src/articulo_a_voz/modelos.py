"""Datos y errores que comparten todos los módulos."""

from dataclasses import dataclass


class ErrorArticuloAVoz(Exception):
    """Base de todos los errores esperables del programa."""


class ErrorExtraccion(ErrorArticuloAVoz):
    """No se pudo descargar o leer el artículo."""


class ErrorSintesis(ErrorArticuloAVoz):
    """No se pudo convertir el texto en audio."""


@dataclass(frozen=True, slots=True)
class Articulo:
    titulo: str
    texto: str
    idioma: str | None = None

    @property
    def guion(self) -> str:
        """Lo que se va a leer en voz alta: primero el título, luego el cuerpo."""
        titulo = self.titulo.strip()
        if titulo and titulo[-1] not in ".!?…":
            titulo += "."
        return f"{titulo}\n\n{self.texto.strip()}".strip()
