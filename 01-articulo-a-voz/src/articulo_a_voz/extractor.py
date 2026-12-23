"""Descarga una página web y se queda solo con el artículo."""

from urllib.parse import urlparse

import newspaper

from articulo_a_voz.modelos import Articulo, ErrorExtraccion

CONFIGURACION = newspaper.Config()
CONFIGURACION.request_timeout = 15  # segundos


def extraer_articulo(url: str) -> Articulo:
    partes = urlparse(url)
    if partes.scheme not in {"http", "https"} or not partes.netloc:
        raise ErrorExtraccion(f"La URL no es válida: {url!r}. Debe empezar por https://")

    pagina = newspaper.Article(url, config=CONFIGURACION)
    try:
        pagina.download()
        pagina.parse()
    except newspaper.ArticleException as error:
        raise ErrorExtraccion(f"No se pudo leer {url}: {error}") from error

    if not pagina.text.strip():
        raise ErrorExtraccion("La página se descargó, pero no se encontró un artículo.")

    return Articulo(
        titulo=pagina.title or "",
        texto=pagina.text,
        idioma=pagina.meta_lang or None,
    )
