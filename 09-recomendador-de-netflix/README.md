# Recomendador de Netflix

Escribes una película o serie que te gustó y te recomienda otras parecidas, explicando por qué.

![Recomendaciones para un título de ejemplo](captura.png)

## Instalación

Necesita Python 3.11 o superior. En Linux puede hacer falta instalar `python3-tk`.

```bash
python3 -m venv .venv
source .venv/bin/activate        # en Windows: .venv\Scripts\activate
pip install -e ".[dev]"
```

## Uso

```bash
recomendador-netflix                  # abre la ventana
recomendador-netflix "cold orbit"     # responde en la terminal
```

Incluye un catálogo de ejemplo con **títulos inventados**, para probarlo sin descargar nada.

### Usar el catálogo real

1. Descarga el [catálogo de Kaggle](https://www.kaggle.com/datasets/satpreetmakhija/netflix-movies-and-tv-shows-2021) (pide una cuenta gratuita).
2. Descomprímelo y guarda el archivo como `datos/netflixData.csv` en esta carpeta.
3. Ejecuta el programa desde esta misma carpeta. Lo encuentra solo.

La carpeta `datos/` no se publica en el repositorio.

## Cómo funciona

| Módulo | Responsabilidad |
|--------|-----------------|
| `catalogo.py` | Lee el CSV con pandas y unifica las columnas |
| `texto.py` | Limpia el texto y reduce las palabras a su raíz con nltk |
| `indice.py` | Mide el parecido con TF-IDF y similitud del coseno, en numpy |
| `motor.py` | Combina las características y explica cada recomendación |
| `ventana.py` | La interfaz |

## Decisiones técnicas

- **TF-IDF escrito desde cero.** Compartir algo raro, como un director, pesa más que compartir algo común, como un país.
- **Índice invertido en lugar de una tabla completa.** La tabla de títulos por palabras sería casi toda ceros.
- **Recomendaciones explicadas.** Cada una muestra qué tiene en común con el título elegido.

| Característica | Peso |
|----------------|------|
| Géneros | 35 % |
| Descripción | 25 % |
| Reparto | 15 % |
| Dirección | 15 % |
| País | 5 % |
| Clasificación por edad | 5 % |

## Límites

- Compara los datos de los títulos, no los gustos de otras personas.
- Los pesos se eligieron a mano; no se ajustaron con datos de usuarios.
- El catálogo es de 2021.

## Pruebas

```bash
pytest
ruff check .
mypy
```
