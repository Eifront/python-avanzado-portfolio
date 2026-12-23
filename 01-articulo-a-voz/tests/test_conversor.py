import time

import pytest

from articulo_a_voz.conversor import convertir
from articulo_a_voz.modelos import Articulo, ErrorSintesis


class SintetizadorFalso:
    """No hereda de nada: cumple el Protocol porque tiene el método correcto."""

    def __init__(self):
        self.idiomas = set()

    def sintetizar(self, texto, idioma):
        self.idiomas.add(idioma)
        # El primer fragmento es el más lento, para comprobar que se respeta el orden.
        time.sleep(0.05 if texto.startswith("Titulo") else 0)
        return texto.encode()


def test_une_los_fragmentos_en_orden(tmp_path):
    cuerpo = " ".join(f"Frase numero {n}." for n in range(300))
    destino = convertir(
        Articulo("Titulo", cuerpo), tmp_path / "sub" / "a.mp3", SintetizadorFalso()
    )
    leido = destino.read_text().replace(" ", "")
    assert leido == f"Titulo.{cuerpo}".replace(" ", "")


@pytest.mark.parametrize(
    ("pedido", "detectado", "esperado"),
    [("en", "fr", "en"), (None, "fr", "fr"), (None, None, "es")],
)
def test_prioridad_del_idioma(tmp_path, pedido, detectado, esperado):
    falso = SintetizadorFalso()
    articulo = Articulo("T", "Hola.", detectado)
    convertir(articulo, tmp_path / "a.mp3", falso, idioma=pedido)
    assert falso.idiomas == {esperado}


def test_si_falla_no_deja_archivo(tmp_path):
    class Roto:
        def sintetizar(self, texto, idioma):
            raise ErrorSintesis("fallo")

    destino = tmp_path / "a.mp3"
    with pytest.raises(ErrorSintesis):
        convertir(Articulo("T", "Hola."), destino, Roto())
    assert not destino.exists()
