import pytest
from gtts.tts import gTTSError

from articulo_a_voz.modelos import ErrorSintesis
from articulo_a_voz.sintetizador import SintetizadorGoogle


def test_idioma_inexistente():
    with pytest.raises(ErrorSintesis, match="Idioma no disponible"):
        SintetizadorGoogle().sintetizar("hola", "xx")


def test_reintenta_y_traduce_el_error(monkeypatch):
    llamadas = []

    def falla(self, archivo):
        llamadas.append(1)
        raise gTTSError("429")

    monkeypatch.setattr("articulo_a_voz.sintetizador.gTTS.write_to_fp", falla)
    monkeypatch.setattr("articulo_a_voz.reintentos.time.sleep", lambda _: None)
    with pytest.raises(ErrorSintesis, match="Google"):
        SintetizadorGoogle().sintetizar("hola", "es")
    assert len(llamadas) == 3
