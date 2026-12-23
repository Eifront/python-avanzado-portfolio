"""Lee la lista de videos y acepta únicamente direcciones de YouTube."""

from collections.abc import Iterator
from pathlib import Path
from urllib.parse import urlsplit

SITIOS_PERMITIDOS = frozenset(
    {"youtube.com", "www.youtube.com", "m.youtube.com", "music.youtube.com", "youtu.be"}
)


class ErrorVideos(Exception):
    """La lista de videos no se pudo usar."""


def es_de_youtube(url: str) -> bool:
    """Compara el servidor completo: 'youtube.com.otro-sitio.com' no pasa."""
    try:
        partes = urlsplit(url)
        return partes.scheme == "https" and partes.hostname in SITIOS_PERMITIDOS
    except ValueError:
        return False


def leer_videos(ruta: Path) -> Iterator[str]:
    """Produce las direcciones. Ignora líneas vacías y las que empiezan con #."""
    try:
        # utf-8-sig también acepta la marca que agrega el Bloc de notas de Windows.
        with ruta.open(encoding="utf-8-sig") as archivo:
            for numero, linea in enumerate(archivo, start=1):
                url = linea.strip()
                if not url or url.startswith("#"):
                    continue
                if not es_de_youtube(url):
                    raise ErrorVideos(
                        f"{ruta.name}, línea {numero}: no es un enlace https de YouTube."
                    )
                yield url
    except (OSError, UnicodeDecodeError) as error:
        raise ErrorVideos(f"No se pudo leer {ruta}: {error}") from error
