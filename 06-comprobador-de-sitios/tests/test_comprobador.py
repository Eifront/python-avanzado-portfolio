import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest

from comprobador_sitios.comprobador import comprobar, normalizar


class Sitio(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/lento":
            time.sleep(0.5)
        if self.path == "/redirige":
            self.send_response(302)
            self.send_header("Location", "/200")
        else:
            codigo = self.path.strip("/")
            self.send_response(int(codigo) if codigo.isdigit() else 200)
        self.send_header("Content-Length", "0")
        self.end_headers()

    def log_message(self, *args):
        pass


@pytest.fixture(scope="module")
def sitio():
    """Un servidor web de verdad, pero local: las pruebas no dependen de internet."""
    servidor = ThreadingHTTPServer(("127.0.0.1", 0), Sitio)
    threading.Thread(target=servidor.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{servidor.server_port}"
    servidor.shutdown()
    servidor.server_close()


@pytest.fixture(autouse=True)
def sin_proxy(monkeypatch):
    monkeypatch.setenv("no_proxy", "*")


@pytest.mark.parametrize(
    ("ruta", "codigo", "disponible"),
    [
        ("/200", 200, True),
        ("/redirige", 200, True),
        ("/404", 404, False),
        ("/503", 503, False),
        ("/599", 599, False),
    ],
)
def test_codigos(sitio, ruta, codigo, disponible):
    resultado = comprobar(sitio + ruta)
    assert (resultado.codigo, resultado.disponible) == (codigo, disponible)


def test_sitio_lento(sitio):
    resultado = comprobar(f"{sitio}/lento", tiempo_maximo=0.1)
    assert resultado.codigo is None
    assert resultado.detalle == "Tardó demasiado en responder"


def test_nadie_escucha_en_ese_puerto():
    resultado = comprobar("http://127.0.0.1:1", tiempo_maximo=5)
    assert not resultado.disponible
    assert resultado.codigo is None


@pytest.mark.parametrize(
    ("escrito", "esperado"),
    [
        (" python.org ", "https://python.org"),
        ("http://a.com:8080/b?c=1", "http://a.com:8080/b?c=1"),
        ("HTTPS://Python.ORG", "https://python.org"),
        ("https://español.com", "https://xn--espaol-zwa.com"),
        ("https://a.com/España?q=ñ", "https://a.com/Espa%C3%B1a?q=%C3%B1"),
        ("https://a.com/ya%20listo", "https://a.com/ya%20listo"),
        ("http://[::1]:80/", "http://[::1]:80/"),
    ],
)
def test_normalizar(escrito, esperado):
    assert normalizar(escrito) == esperado


@pytest.mark.parametrize(
    "escrito",
    ["", "   ", "file:///etc/passwd", "ftp://a.com", "hola mundo", "a.com:hola"],
)
def test_direcciones_invalidas(escrito):
    with pytest.raises(ValueError):
        normalizar(escrito)
