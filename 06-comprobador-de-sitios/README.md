# Comprobador de sitios web

Revisa varios sitios a la vez y muestra si funcionan, su código HTTP y cuánto tardaron.

![Lista de sitios revisados, con datos de ejemplo](captura.png)

## Instalación

Necesita Python 3.11 o superior. En Linux puede hacer falta instalar `python3-tk`.

```bash
python3 -m venv .venv
source .venv/bin/activate        # en Windows: .venv\Scripts\activate
pip install -e ".[dev]"
```

## Uso

```bash
comprobador-de-sitios
```

Escribe una dirección, como `python.org`, y presiona Enter.

## Cómo funciona

| Módulo | Responsabilidad |
|--------|-----------------|
| `comprobador.py` | Pide la página e interpreta la respuesta |
| `trabajos.py` | Ejecuta las revisiones en segundo plano |
| `ventana.py` | Muestra la lista de sitios |

## Decisiones técnicas

- **Hilos y una cola.** La ventana nunca se congela: los hilos dejan los resultados en una cola y la ventana los recoge.
- **Un sitio caído no es un error del programa.** `comprobar` siempre devuelve un resultado que explica qué pasó.
- **Solo acepta `http` y `https`.** `urllib` también sabe abrir archivos locales con `file://`, y aquí no debe hacerlo.

## Límites

- Se considera disponible cualquier código entre 200 y 299, después de seguir las redirecciones.
- Algunos sitios bloquean a los programas y responden 403 aunque funcionen en el navegador.

## Pruebas

```bash
pytest
ruff check .
mypy
```
