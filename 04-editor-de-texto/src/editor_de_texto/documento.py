"""Abre y guarda archivos de texto sin dañarlos. No sabe nada de ventanas."""

import os
import shutil
import tempfile
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
from typing import BinaryIO, Self


class ErrorDocumento(Exception):
    """El archivo no se pudo abrir o guardar."""


@dataclass(slots=True)
class Documento:
    """Recuerda dónde está el archivo y cómo estaba escrito, para guardarlo igual."""

    ruta: Path | None = None
    codificacion: str = "utf-8"
    fin_de_linea: str = "\n"

    @property
    def nombre(self) -> str:
        return self.ruta.name if self.ruta else "Sin título"

    @classmethod
    def abrir(cls, ruta: Path) -> tuple[Self, str]:
        """Devuelve el documento y su texto."""
        try:
            datos = ruta.read_bytes()
        except OSError as error:
            raise ErrorDocumento(f"No se pudo abrir {ruta.name}: {error}") from error
        if b"\0" in datos:
            raise ErrorDocumento(f"{ruta.name} no parece un archivo de texto UTF-8.")

        texto, codificacion = _decodificar(datos)
        fin_de_linea = "\r\n" if "\r\n" in texto else "\n"
        texto = texto.replace("\r\n", "\n").replace("\r", "\n")
        return cls(ruta, codificacion, fin_de_linea), texto

    def guardar(self, texto: str, ruta: Path | None = None) -> None:
        """Guarda en `ruta`, o en la ruta actual si no se indica otra."""
        destino = ruta or self.ruta
        if destino is None:
            raise ErrorDocumento("El documento todavía no tiene un archivo.")

        contenido = texto.replace("\n", self.fin_de_linea)
        codificacion = self.codificacion
        try:
            datos = contenido.encode(codificacion)
        except UnicodeEncodeError:
            # Por ejemplo, un emoji en un archivo antiguo de Windows.
            codificacion = "utf-8"
            datos = contenido.encode(codificacion)

        try:
            with escritura_atomica(destino) as archivo:
                archivo.write(datos)
        except OSError as error:
            raise ErrorDocumento(f"No se pudo guardar {destino.name}: {error}") from error
        self.ruta, self.codificacion = destino, codificacion


def _decodificar(datos: bytes) -> tuple[str, str]:
    if datos.startswith(b"\xef\xbb\xbf"):  # Marca que agregan algunos programas.
        return datos.decode("utf-8-sig", errors="replace"), "utf-8-sig"
    for codificacion in ("utf-8", "cp1252"):
        try:
            return datos.decode(codificacion), codificacion
        except UnicodeDecodeError:
            continue
    return datos.decode("latin-1"), "latin-1"  # Acepta cualquier byte.


@contextmanager
def escritura_atomica(destino: Path) -> Iterator[BinaryIO]:
    """Escribe en un archivo temporal y solo al final reemplaza el original.

    Si algo falla a la mitad, el original queda intacto.
    """
    destino = destino.resolve()
    descriptor, nombre = tempfile.mkstemp(dir=destino.parent, prefix=".guardando-")
    temporal = Path(nombre)
    try:
        with os.fdopen(descriptor, "wb") as archivo:
            yield archivo
            archivo.flush()
            os.fsync(archivo.fileno())  # Obliga al sistema a escribirlo en el disco.
        if destino.exists():
            shutil.copymode(destino, temporal)
        os.replace(temporal, destino)
    except BaseException:
        temporal.unlink(missing_ok=True)
        raise
