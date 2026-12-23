import pytest

from articulo_a_voz.reintentos import reintentar


@pytest.fixture
def pausas(monkeypatch):
    """Reemplaza time.sleep para que las pruebas no esperen de verdad."""
    registro = []
    monkeypatch.setattr("articulo_a_voz.reintentos.time.sleep", registro.append)
    return registro


def test_se_recupera_de_fallos_pasajeros(pausas):
    resultados = iter([ConnectionError(), ConnectionError(), "ok"])

    @reintentar(ConnectionError, intentos=3, espera=1)
    def pedir():
        resultado = next(resultados)
        if isinstance(resultado, Exception):
            raise resultado
        return resultado

    assert pedir() == "ok"
    assert pausas == [1, 2]


def test_se_rinde_despues_del_ultimo_intento(pausas):
    @reintentar(ConnectionError, intentos=2)
    def pedir():
        raise ConnectionError("sin red")

    with pytest.raises(ConnectionError, match="sin red"):
        pedir()
    assert len(pausas) == 1


def test_no_reintenta_otros_errores(pausas):
    @reintentar(ConnectionError)
    def pedir():
        raise KeyError("bug")

    with pytest.raises(KeyError):
        pedir()
    assert pausas == []
