"""Interfaz de línea de comandos."""

import argparse
import logging
import re
import sys
import unicodedata
from collections.abc import Sequence
from pathlib import Path

from articulo_a_voz.conversor import convertir
from articulo_a_voz.extractor import extraer_articulo
from articulo_a_voz.modelos import ErrorArticuloAVoz
from articulo_a_voz.sintetizador import SintetizadorGoogle


def nombre_de_archivo(titulo: str) -> str:
    """'¿Qué es Python?' -> 'que-es-python.mp3'"""
    sin_tildes = unicodedata.normalize("NFKD", titulo).encode("ascii", "ignore").decode()
    limpio = re.sub(r"[^a-z0-9]+", "-", sin_tildes.lower()).strip("-")
    return f"{limpio[:60].rstrip('-') or 'articulo'}.mp3"


def crear_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="articulo-a-voz",
        description="Convierte un artículo web en un archivo MP3.",
    )
    parser.add_argument("url", help="dirección del artículo")
    parser.add_argument("-o", "--salida", type=Path, help="archivo MP3 de salida")
    parser.add_argument("-i", "--idioma", help="código de idioma: es, en, pt...")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    logging.basicConfig(level=logging.WARNING, format="%(message)s")
    opciones = crear_parser().parse_args(argv)

    try:
        print("Descargando el artículo...")
        articulo = extraer_articulo(opciones.url)
        print(f"Título: {articulo.titulo} ({len(articulo.texto)} caracteres)")
        print("Generando el audio...")
        destino = opciones.salida or Path(nombre_de_archivo(articulo.titulo))
        convertir(articulo, destino, SintetizadorGoogle(), idioma=opciones.idioma)
    except (ErrorArticuloAVoz, OSError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1

    print(f"Listo: {destino}")
    return 0
