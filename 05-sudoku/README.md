# Sudoku

Genera sudokus y los resuelve mostrando cada paso del algoritmo.

![Sudoku resolviéndose paso a paso](captura.png)

## Instalación

Necesita Python 3.11 o superior.

```bash
python3 -m venv .venv
source .venv/bin/activate        # en Windows: .venv\Scripts\activate
pip install -e ".[dev]"
```

## Uso

```bash
sudoku-visual                # un sudoku nuevo
sudoku-visual dificil.txt    # uno que obliga a retroceder miles de veces
```

También se puede jugar: flechas o clic para elegir la casilla, números para escribir y `Supr` para borrar.

## Cómo funciona

| Módulo | Responsabilidad |
|--------|-----------------|
| `tablero.py` | Las casillas y las reglas |
| `resolutor.py` | El algoritmo de retroceso (*backtracking*) |
| `generador.py` | Crea sudokus con una única solución |
| `juego.py` | El estado de la partida |
| `ventana.py` | Dibuja con pygame y atiende teclas y clics |

## Decisiones técnicas

- **El algoritmo es un generador.** Se detiene en cada paso y la ventana decide cuándo seguir. Así se anima sin hilos y sin mezclar el dibujo con la lógica.
- **Empieza por la casilla con menos opciones.** Reduce muchísimo la cantidad de intentos.
- **`pygame-ce` en lugar de `pygame`.** Es la edición de la comunidad y se importa con el mismo nombre.

## Límites

- Solo admite sudokus de 9 × 9.
- No clasifica los sudokus por dificultad.

## Pruebas

```bash
pytest
ruff check .
mypy
```
