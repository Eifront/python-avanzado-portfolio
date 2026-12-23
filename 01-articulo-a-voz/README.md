# Artículo a voz

Le das la URL de un artículo y te devuelve un MP3 para escucharlo.

```bash
articulo-a-voz https://es.wikipedia.org/wiki/Python
```

## Instalación

Necesita Python 3.11 o superior.

```bash
python3 -m venv .venv
source .venv/bin/activate        # en Windows: .venv\Scripts\activate
pip install -e ".[dev]"
```

## Uso

| Opción | Qué hace |
|--------|----------|
| `-o`, `--salida` | Ruta del MP3. Por defecto usa el título del artículo |
| `-i`, `--idioma` | Idioma de la voz (`es`, `en`, `pt`...). Por defecto usa el que declara la página |

## Cómo funciona

```
URL ──> extractor ──> Articulo ──> dividir ──> sintetizador (3 hilos) ──> MP3
```

| Módulo | Responsabilidad |
|--------|-----------------|
| `extractor.py` | Descarga la página y separa el artículo de menús y anuncios |
| `texto.py` | Divide el texto en fragmentos sin cortar frases |
| `sintetizador.py` | Convierte un fragmento en audio |
| `reintentos.py` | Repite una operación ante fallos pasajeros |
| `conversor.py` | Coordina los pasos y escribe el archivo |
| `cli.py` | Lee los argumentos y muestra los mensajes |

## Decisiones técnicas

- **`newspaper4k` en lugar de `newspaper3k`**: es la continuación mantenida del proyecto original.
- **`Protocol` para el sintetizador**: se puede cambiar Google por otro servicio de voz sin tocar `conversor.py`, y las pruebas usan uno falso que no necesita internet.
- **Hilos**: casi todo el tiempo se va en esperar respuestas de red, así que pedir varios fragmentos a la vez acorta la espera.

## Límites

- `gTTS` usa la voz de Google Translate, que no es una API oficial y puede limitar el número de peticiones.
- No funciona con artículos de pago ni con páginas que cargan su texto con JavaScript.

## Pruebas

```bash
pytest
ruff check .
mypy
```
