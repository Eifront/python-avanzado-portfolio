import pytest

from articulo_a_voz.texto import dividir


def test_no_corta_frases():
    assert list(dividir("Hola mundo. Esto es Python. Fin.", maximo=20)) == [
        "Hola mundo.",
        "Esto es Python. Fin.",
    ]


@pytest.mark.parametrize("maximo", [1, 7, 30, 500])
def test_respeta_el_maximo_y_no_pierde_letras(maximo):
    texto = "Una frase larga, con comas.\n\n¿Otra? Sí: otra más… " * 5
    fragmentos = list(dividir(texto, maximo))
    assert all(0 < len(f) <= maximo for f in fragmentos)
    assert "".join("".join(fragmentos).split()) == "".join(texto.split())


def test_texto_vacio():
    assert list(dividir("  \n ")) == []


def test_maximo_invalido():
    with pytest.raises(ValueError):
        list(dividir("hola", maximo=0))
