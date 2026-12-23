# Escritura veloz

Mide qué tan rápido escribes una frase y con cuánta precisión.

![Prueba de escritura en curso](captura.png)

## Instalación

Necesita Python 3.11 o superior. En Linux puede hacer falta instalar `python3-tk`.

```bash
python3 -m venv .venv
source .venv/bin/activate        # en Windows: .venv\Scripts\activate
pip install -e ".[dev]"
```

## Uso

```bash
escritura-veloz
```

El tiempo empieza con la primera letra y termina con la última. Después, Enter muestra otra frase.

## Cómo funciona

| Módulo | Responsabilidad |
|--------|-----------------|
| `sesion.py` | El tiempo, los aciertos y la velocidad |
| `frases.py` | Las frases y la forma de elegirlas |
| `ventana.py` | Muestra la frase, colorea lo escrito y presenta el resultado |

## Decisiones técnicas

- **El reloj se recibe como parámetro.** Las pruebas usan uno falso, así que simulan medio minuto en un instante.
- **La precisión cuenta las teclas, no el resultado final.** Un error corregido también baja el porcentaje.
- **Las tildes se normalizan.** La "á" puede llegar como una letra o como dos; ambas se aceptan.

## Límites

- La velocidad usa la convención de 5 letras por palabra.
- La mejor marca se olvida al cerrar el programa.

## Pruebas

```bash
pytest
ruff check .
mypy
```
