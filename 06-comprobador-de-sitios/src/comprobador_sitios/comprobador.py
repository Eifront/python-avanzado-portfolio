"""Pide una página y explica qué respondió. No sabe nada de ventanas."""

import socket
import ssl
import time
from dataclasses import dataclass
from http import HTTPStatus
from http.client import HTTPException
from urllib.error import HTTPError, URLError
from urllib.parse import quote, urlsplit
from urllib.request import Request, urlopen

TIEMPO_MAXIMO = 10.0  # segundos
SIGNOS_DE_URL = "/%:@!$&'()*+,;=~?"


@dataclass(frozen=True, slots=True)
class Resultado:
    url: str
    codigo: int | None  # None si nadie respondió.
    milisegundos: int
    detalle: str

    @property
    def disponible(self) -> bool:
        return self.codigo is not None and 200 <= self.codigo < 300


def normalizar(direccion: str) -> str:
    """Completa 'python.org' como 'https://python.org' y rechaza lo que no sirva."""
    direccion = direccion.strip()
    if "://" not in direccion:
        direccion = f"https://{direccion}"
    try:
        partes = urlsplit(direccion)
        # Convierte 'español.com' a la forma que entiende la red.
        servidor = (partes.hostname or "").encode("idna").decode()
        puerto = f":{partes.port}" if partes.port else ""
    except ValueError as error:
        raise ValueError("La dirección no es válida.") from error
    if partes.scheme not in {"http", "https"}:
        raise ValueError("Solo se pueden revisar direcciones http o https.")
    if not servidor or any(letra.isspace() for letra in direccion):
        raise ValueError("La dirección no es válida.")
    if ":" in servidor:  # Una dirección IPv6 va entre corchetes.
        servidor = f"[{servidor}]"
    # Las tildes y otras letras especiales se escriben con %: 'ñ' pasa a ser '%C3%B1'.
    ruta = quote(partes.path, safe=SIGNOS_DE_URL)
    consulta = f"?{quote(partes.query, safe=SIGNOS_DE_URL)}" if partes.query else ""
    return f"{partes.scheme}://{servidor}{puerto}{ruta}{consulta}"


def comprobar(url: str, tiempo_maximo: float = TIEMPO_MAXIMO) -> Resultado:
    """Siempre devuelve un resultado: un sitio caído es una respuesta, no un error."""
    # Algunos sitios rechazan las peticiones que no dicen quién las hace.
    peticion = Request(url, headers={"User-Agent": "comprobador-de-sitios/1.0"})
    inicio = time.perf_counter()
    codigo: int | None = None
    try:
        with urlopen(peticion, timeout=tiempo_maximo) as respuesta:
            codigo = respuesta.getcode()
            detalle = _nombre(codigo)
    except HTTPError as error:  # El servidor respondió, pero con un código de error.
        codigo = error.code
        detalle = _nombre(codigo)
        error.close()
    except (OSError, HTTPException, ValueError) as error:
        detalle = _explicar(error)
    milisegundos = round((time.perf_counter() - inicio) * 1000)
    return Resultado(url, codigo, milisegundos, detalle)


def _nombre(codigo: int) -> str:
    try:
        return HTTPStatus(codigo).phrase
    except ValueError:
        return "Código desconocido"


def _explicar(error: Exception) -> str:
    causa = error.reason if isinstance(error, URLError) else error
    match causa:
        case TimeoutError():
            return "Tardó demasiado en responder"
        case socket.gaierror():
            return "No existe o no hay internet"
        case ssl.SSLError():
            return "El certificado de seguridad no es válido"
        case ConnectionRefusedError():
            return "El servidor rechazó la conexión"
        case _:
            return "No se pudo conectar"
