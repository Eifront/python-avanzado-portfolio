# Detector de idioma

Reconoce en qué idioma está escrito un texto, entre 55 posibles, mientras lo escribes.

![Detección de un texto en portugués](captura.png)

## Instalación

Necesita Python 3.11 o superior. En Linux puede hacer falta instalar `python3-tk`.

```bash
python3 -m venv .venv
source .venv/bin/activate        # en Windows: .venv\Scripts\activate
pip install -e ".[dev]"
```

## Uso

```bash
detector-de-idioma                          # abre la ventana
detector-de-idioma "Le chien court vite"    # responde en la terminal
```

## Cómo funciona

| Módulo | Responsabilidad |
|--------|-----------------|
| `detector.py` | Adapta langdetect: resultados estables, guardados y con nombre |
| `idiomas.py` | Los nombres de los idiomas en español |
| `ventana.py` | Analiza cuando la persona deja de escribir |

## Decisiones técnicas

- **Resultados repetibles.** langdetect usa números al azar; con una semilla fija, el mismo texto siempre da la misma respuesta.
- **Espera a que termines de escribir** (*debounce*), en lugar de analizar en cada tecla.
- **Reconoce cuándo puede equivocarse.** Con pocas letras avisa que el resultado no es confiable.

## Límites

- Con textos muy cortos se equivoca con frecuencia.
- Si el texto mezcla idiomas, suele mostrar solo el predominante.

## Pruebas

```bash
pytest
ruff check .
mypy
```
