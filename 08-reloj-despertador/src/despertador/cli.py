"""Interfaz de línea de comandos."""

import argparse
import random
import sys
import webbrowser
from collections.abc import Sequence
from datetime import datetime, timedelta
from pathlib import Path

from despertador.horario import como_texto, cuenta_regresiva, proxima_vez
from despertador.videos import ErrorVideos, leer_videos


def _minutos(texto: str) -> timedelta:
    try:
        duracion = timedelta(minutes=float(texto))
    except (ValueError, OverflowError) as error:
        raise argparse.ArgumentTypeError("debe ser un número de minutos") from error
    if not timedelta(0) < duracion <= timedelta(days=1):
        raise argparse.ArgumentTypeError("debe ser mayor que 0 y de máximo un día")
    return duracion


def _hora(texto: str) -> datetime:
    try:
        return proxima_vez(texto, datetime.now())
    except ValueError as error:
        raise argparse.ArgumentTypeError(str(error)) from error


def crear_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="despertador",
        description="Abre un video de YouTube al azar a la hora indicada.",
    )
    momento = parser.add_mutually_exclusive_group(required=True)
    momento.add_argument(
        "hora", nargs="?", type=_hora, help="hora de la alarma en formato de 24 h: 07:30"
    )
    momento.add_argument(
        "--en", type=_minutos, metavar="MINUTOS", help="suena dentro de tantos minutos"
    )
    parser.add_argument(
        "-v", "--videos", type=Path, default=Path("videos.txt"),
        help="archivo con un enlace por línea (por defecto, videos.txt)",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    opciones = crear_parser().parse_args(argv)
    objetivo: datetime = opciones.hora or datetime.now() + opciones.en

    try:
        # Se revisa ahora: es mejor descubrir un error de noche que quedarse dormido.
        videos = list(leer_videos(opciones.videos))
        if not videos:
            raise ErrorVideos(f"{opciones.videos} no tiene ningún enlace.")
    except ErrorVideos as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1

    print(f"Alarma para el {objetivo:%d/%m a las %H:%M}. Ctrl+C para cancelar.")
    try:
        for falta in cuenta_regresiva(objetivo):
            print(f"\rFaltan {como_texto(falta)} ", end="", flush=True)
    except KeyboardInterrupt:
        print("\nAlarma cancelada.")
        return 130

    video = random.choice(videos)
    print(f"\n¡A despertar! {video}")
    if not webbrowser.open(video):
        print("No se pudo abrir el navegador. Abre tú el enlace.", file=sys.stderr)
        return 1
    return 0
