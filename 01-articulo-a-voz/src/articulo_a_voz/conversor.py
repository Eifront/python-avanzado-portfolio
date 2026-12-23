"""Une las piezas: texto -> fragmentos -> audio -> archivo."""

from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from articulo_a_voz.modelos import Articulo, ErrorSintesis
from articulo_a_voz.sintetizador import Sintetizador
from articulo_a_voz.texto import dividir

IDIOMA_POR_DEFECTO = "es"


def convertir(
    articulo: Articulo,
    destino: Path,
    sintetizador: Sintetizador,
    *,
    idioma: str | None = None,
    hilos: int = 3,
) -> Path:
    """Escribe el artículo como MP3 en `destino` y devuelve esa ruta."""
    idioma_final = idioma or articulo.idioma or IDIOMA_POR_DEFECTO
    fragmentos = list(dividir(articulo.guion))
    if not fragmentos:
        raise ErrorSintesis("El artículo no tiene texto para leer.")

    with ThreadPoolExecutor(max_workers=hilos) as grupo:
        # map trabaja en paralelo, pero entrega los resultados en el orden original.
        audios = list(
            grupo.map(lambda f: sintetizador.sintetizar(f, idioma_final), fragmentos)
        )

    # Se escribe al final: si un fragmento falla, no queda un MP3 a medias.
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_bytes(b"".join(audios))
    return destino
