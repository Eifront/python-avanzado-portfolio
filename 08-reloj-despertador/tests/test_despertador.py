from datetime import datetime, timedelta

import pytest

from despertador import cli
from despertador.horario import como_texto, cuenta_regresiva, proxima_vez
from despertador.videos import ErrorVideos, es_de_youtube, leer_videos

AHORA = datetime(2026, 12, 31, 22, 0)
VIDEO = "https://youtu.be/abc"


@pytest.mark.parametrize(
    ("hora", "esperado"),
    [
        ("23:15", datetime(2026, 12, 31, 23, 15)),
        ("07:30", datetime(2027, 1, 1, 7, 30)),
        ("22:00", datetime(2027, 1, 1, 22, 0)),
    ],
)
def test_proxima_vez(hora, esperado):
    assert proxima_vez(hora, AHORA) == esperado


@pytest.mark.parametrize("texto", ["25:00", "7", "siete", ""])
def test_hora_invalida(texto):
    with pytest.raises(ValueError, match="no es una hora"):
        proxima_vez(texto, AHORA)


class TiempoFalso:
    """Dormir solo adelanta este reloj: ocho horas pasan en un instante."""

    def __init__(self):
        self.actual = AHORA
        self.siestas = 0

    def ahora(self):
        return self.actual

    def dormir(self, segundos):
        self.siestas += 1
        self.actual += timedelta(seconds=segundos)


def test_cuenta_regresiva_llega_justo_a_la_hora():
    tiempo = TiempoFalso()
    objetivo = AHORA + timedelta(hours=8, milliseconds=500)
    faltantes = list(cuenta_regresiva(objetivo, tiempo.ahora, tiempo.dormir))
    assert tiempo.actual == objetivo
    assert len(faltantes) == 8 * 3600 + 1


def test_si_el_computador_se_suspende_suena_al_volver():
    tiempo = TiempoFalso()
    cuenta = cuenta_regresiva(AHORA + timedelta(hours=8), tiempo.ahora, tiempo.dormir)
    next(cuenta)
    tiempo.actual += timedelta(hours=9)
    assert list(cuenta) == []


def test_como_texto():
    assert como_texto(timedelta(hours=1, minutes=2, seconds=3)) == "01:02:03"
    assert como_texto(timedelta(seconds=59.9)) == "00:01:00"


@pytest.mark.parametrize(
    ("url", "esperado"),
    [
        ("https://www.youtube.com/watch?v=abc", True),
        (VIDEO, True),
        ("http://www.youtube.com/watch?v=abc", False),
        ("https://youtube.com.malo.com/watch", False),
        ("https://youtube.com@malo.com/watch", False),
        ("file:///C:/Windows", False),
        ("https://[malo", False),
    ],
)
def test_solo_youtube(url, esperado):
    assert es_de_youtube(url) is esperado


def test_leer_videos(tmp_path):
    lista = tmp_path / "videos.txt"
    lista.write_text(f"# música\n\n  {VIDEO}  \n", encoding="utf-8-sig")
    assert list(leer_videos(lista)) == [VIDEO]


def test_el_error_dice_la_linea(tmp_path):
    lista = tmp_path / "videos.txt"
    lista.write_text(f"{VIDEO}\nhttps://malo.com\n")
    with pytest.raises(ErrorVideos, match="línea 2"):
        list(leer_videos(lista))


@pytest.fixture
def abiertos(monkeypatch):
    registro = []
    monkeypatch.setattr(
        cli.webbrowser, "open", lambda url: registro.append(url) or True
    )
    return registro


def test_programa_completo(tmp_path, abiertos):
    lista = tmp_path / "videos.txt"
    lista.write_text(VIDEO)
    assert cli.main(["--en", "0.001", "--videos", str(lista)]) == 0
    assert abiertos == [VIDEO]


def test_sin_lista_avisa_de_inmediato(tmp_path, abiertos, capsys):
    assert cli.main(["--en", "60", "--videos", str(tmp_path / "nada.txt")]) == 1
    assert "No se pudo leer" in capsys.readouterr().err
    assert abiertos == []


@pytest.mark.parametrize(
    "argumentos", [[], ["99:99"], ["--en", "-1"], ["--en", "nan"], ["07:30", "--en", "5"]]
)
def test_argumentos_invalidos(argumentos):
    with pytest.raises(SystemExit):
        cli.main(argumentos)
