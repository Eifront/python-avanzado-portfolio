"""Convierte texto en audio."""

from io import BytesIO
from typing import Protocol

from gtts import gTTS
from gtts.tts import gTTSError

from articulo_a_voz.modelos import ErrorSintesis
from articulo_a_voz.reintentos import reintentar


class Sintetizador(Protocol):
    """Contrato: sirve cualquier objeto que tenga este método."""

    def sintetizar(self, texto: str, idioma: str) -> bytes: ...


class SintetizadorGoogle:
    """Usa la voz de Google Translate. Es gratis, pero necesita internet."""

    def sintetizar(self, texto: str, idioma: str) -> bytes:
        try:
            return self._pedir_audio(texto, idioma)
        except ValueError as error:
            raise ErrorSintesis(f"Idioma no disponible: {idioma!r}") from error
        except gTTSError as error:
            raise ErrorSintesis(f"Google no devolvió el audio: {error}") from error

    @reintentar(gTTSError, intentos=3, espera=1.0)
    def _pedir_audio(self, texto: str, idioma: str) -> bytes:
        memoria = BytesIO()
        gTTS(text=texto, lang=idioma, timeout=20).write_to_fp(memoria)
        return memoria.getvalue()
