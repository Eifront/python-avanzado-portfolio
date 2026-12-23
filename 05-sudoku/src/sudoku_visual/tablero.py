"""El tablero y sus reglas. Las 81 casillas van numeradas de 0 a 80, fila por fila."""

from collections.abc import Iterator
from dataclasses import dataclass, field

LADO = 9
CASILLAS = LADO * LADO
VACIA = 0


def grupos_de(casilla: int) -> tuple[int, int, int]:
    """Fila, columna y caja a las que pertenece una casilla."""
    fila, columna = divmod(casilla, LADO)
    return fila, columna, fila // 3 * 3 + columna // 3


def _calcular_vecinas(casilla: int) -> frozenset[int]:
    propios = grupos_de(casilla)
    return frozenset(
        otra for otra in range(CASILLAS)
        if otra != casilla
        and any(a == b for a, b in zip(propios, grupos_de(otra), strict=True))
    )


# Las 20 casillas que no pueden repetir el número de cada una. Se calcula una sola vez.
VECINAS = tuple(_calcular_vecinas(casilla) for casilla in range(CASILLAS))


@dataclass(slots=True)
class Tablero:
    valores: list[int] = field(default_factory=lambda: [VACIA] * CASILLAS)

    @classmethod
    def desde_texto(cls, texto: str) -> "Tablero":
        """Lee 81 casillas. El 0 y el punto son vacías; los espacios se ignoran."""
        limpio = "".join(texto.split()).replace(".", "0")
        if len(limpio) != CASILLAS or not (limpio.isascii() and limpio.isdigit()):
            raise ValueError("Un sudoku necesita 81 casillas con números o puntos.")
        return cls([int(letra) for letra in limpio])

    def __str__(self) -> str:
        filas = range(0, CASILLAS, LADO)
        return "\n".join(
            "".join(str(v or ".") for v in self.valores[i : i + LADO]) for i in filas
        )

    def __getitem__(self, casilla: int) -> int:
        return self.valores[casilla]

    def __setitem__(self, casilla: int, valor: int) -> None:
        self.valores[casilla] = valor

    def copiar(self) -> "Tablero":
        return Tablero(self.valores.copy())

    def conflictos(self) -> Iterator[int]:
        """Produce las casillas cuyo número está repetido en su fila, columna o caja."""
        for casilla, valor in enumerate(self.valores):
            if valor and any(self.valores[otra] == valor for otra in VECINAS[casilla]):
                yield casilla

    @property
    def resuelto(self) -> bool:
        return all(self.valores) and not any(True for _ in self.conflictos())
