"""Lee el archivo CSV y lo deja con columnas y valores predecibles."""

from pathlib import Path

import pandas as pd

# Nombre propio -> nombres que puede traer el archivo, ya en minúsculas.
COLUMNAS = {
    "titulo": ("title",),
    "tipo": ("content type", "type"),
    "descripcion": ("description",),
    "director": ("director",),
    "reparto": ("cast",),
    "generos": ("genres", "listed_in"),
    "pais": ("production country", "country"),
    "clasificacion": ("rating",),
    "nota": ("imdb score",),
}
OBLIGATORIAS = ("titulo", "generos")
EJEMPLO = Path(__file__).with_name("ejemplo.csv")


class ErrorCatalogo(Exception):
    """El archivo no sirve como catálogo."""


def cargar(ruta: Path) -> pd.DataFrame:
    try:
        crudo = pd.read_csv(ruta, dtype=str, encoding="utf-8", encoding_errors="replace")
    except (OSError, pd.errors.ParserError, pd.errors.EmptyDataError) as error:
        raise ErrorCatalogo(f"No se pudo leer {ruta}: {error}") from error

    crudo.columns = crudo.columns.str.strip().str.lower()
    tabla = pd.DataFrame(index=crudo.index)
    for nombre, posibles in COLUMNAS.items():
        encontrada = next((p for p in posibles if p in crudo.columns), None)
        if encontrada is None and nombre in OBLIGATORIAS:
            raise ErrorCatalogo(f"A {ruta.name} le falta la columna {posibles[0]!r}.")
        tabla[nombre] = crudo[encontrada] if encontrada else ""

    # Los datos vacíos quedan como texto vacío, para no revisarlos en cada paso.
    tabla = tabla.fillna("").apply(lambda columna: columna.str.strip())
    tabla = tabla[tabla["titulo"] != ""].drop_duplicates(["titulo", "tipo"])
    if tabla.empty:
        raise ErrorCatalogo(f"{ruta.name} no tiene ningún título.")
    return tabla.reset_index(drop=True)
