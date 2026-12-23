import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

import pytest

from articulo_a_voz import cli, extractor
from articulo_a_voz.extractor import extraer_articulo
from articulo_a_voz.modelos import ErrorExtraccion

PARRAFO = "Python es un lenguaje claro que usan muchas empresas para crear software. "
HTML = f"""<html lang="es"><head><title>¿Qué es Python?</title></head><body>
<nav>Inicio Contacto</nav><article><h1>¿Qué es Python?</h1>
<p>{PARRAFO * 4}</p><p>{PARRAFO * 4}</p></article></body></html>"""


class Pagina(BaseHTTPRequestHandler):
    def do_GET(self):
        existe = self.path == "/articulo"
        self.send_response(200 if existe else 404)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(HTML.encode() if existe else b"")

    def log_message(self, *args):
        pass


@pytest.fixture
def servidor(monkeypatch):
    """Levanta un sitio web de verdad, pero local."""
    # La librería bloquea direcciones locales por seguridad; aquí sí las necesitamos.
    monkeypatch.setattr(extractor.CONFIGURACION, "allow_private_hosts", True)
    monkeypatch.setenv("NO_PROXY", "127.0.0.1")
    monkeypatch.setenv("no_proxy", "127.0.0.1")
    web = HTTPServer(("127.0.0.1", 0), Pagina)
    threading.Thread(target=web.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{web.server_port}"
    web.shutdown()
    web.server_close()


def test_extrae_solo_el_articulo(servidor):
    articulo = extraer_articulo(f"{servidor}/articulo")
    assert articulo.titulo == "¿Qué es Python?"
    assert "lenguaje claro" in articulo.texto
    assert "Contacto" not in articulo.texto
    assert articulo.idioma == "es"


def test_pagina_inexistente(servidor):
    with pytest.raises(ErrorExtraccion, match="404"):
        extraer_articulo(f"{servidor}/nada")


@pytest.mark.parametrize("url", ["hola", "ftp://sitio.com/a", "https://"])
def test_url_invalida(url):
    with pytest.raises(ErrorExtraccion, match="no es válida"):
        extraer_articulo(url)


def test_cli_completa(servidor, tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(
        cli.SintetizadorGoogle, "sintetizar", lambda self, texto, idioma: b"audio"
    )
    assert cli.main([f"{servidor}/articulo"]) == 0
    assert (tmp_path / "que-es-python.mp3").read_bytes() == b"audio"
    assert "Listo" in capsys.readouterr().out


def test_cli_informa_el_error_sin_traceback(capsys):
    assert cli.main(["hola"]) == 1
    assert "Error:" in capsys.readouterr().err
