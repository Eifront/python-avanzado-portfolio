import pytest
from langdetect import detector_factory

from detector_idioma.cli import main
from detector_idioma.detector import detectar, es_confiable
from detector_idioma.idiomas import NOMBRES

ESPANOL = "El perro corre por el parque mientras los niños juegan a la pelota."


@pytest.mark.parametrize(
    ("texto", "idioma"),
    [
        (ESPANOL, "Español"),
        ("The dog runs through the park while the children play.", "Inglés"),
        ("O cachorro corre pelo parque enquanto as crianças não brincam.", "Portugués"),
        ("Le chien court dans le parc pendant que les enfants jouent.", "Francés"),
        ("公園で子供たちが遊んでいる間、犬が走っています。", "Japonés"),
    ],
)
def test_reconoce_idiomas(texto, idioma):
    detecciones = detectar(texto)
    assert detecciones[0].idioma == idioma
    assert es_confiable(texto, detecciones)


@pytest.mark.parametrize("texto", ["", "12345 !!", "   "])
def test_sin_letras_no_hay_idioma(texto):
    assert detectar(texto) == ()
    assert not es_confiable(texto, ())


def test_un_texto_corto_no_es_confiable():
    assert not es_confiable("hola", detectar("hola"))


def test_siempre_responde_lo_mismo():
    primera = detectar("casa table")
    for _ in range(5):
        detectar.cache_clear()
        assert detectar("casa table") == primera


def test_todos_los_idiomas_tienen_nombre():
    detectar(ESPANOL)  # Obliga a langdetect a cargar sus idiomas.
    assert set(detector_factory._factory.langlist) == set(NOMBRES)


def test_en_la_terminal(capsys):
    assert main([ESPANOL]) == 0
    assert "Español (es)" in capsys.readouterr().out
    assert main(["123"]) == 1
